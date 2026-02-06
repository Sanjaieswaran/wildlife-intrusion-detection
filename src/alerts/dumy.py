

"""
Alert Manager Module
===================
Handles multiple alert channels including Telegram, Email, SMS, and desktop notifications.
"""

import logging
import smtplib
import requests
import json
import asyncio
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from telegram import Bot
from twilio.rest import Client
from plyer import notification
import time
from pathlib import Path

class AlertManager:
    """Manages multiple alert channels for wildlife detections."""

    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.alert_config = config.get('alerts', {})

        # Initialize alert methods
        self._init_telegram()
        self._init_twilio()

    def _init_telegram(self):
        """Initialize Telegram bot if configured."""
        try:
            telegram_config = self.alert_config.get('telegram', {})
            self.telegram_token = telegram_config.get('bot_token')
            self.telegram_chat_id = telegram_config.get('chat_id')

            if self.telegram_token and self.telegram_chat_id:
                self.telegram_bot = Bot(token=self.telegram_token)
                self.logger.info("Telegram bot initialized successfully")
            else:
                self.telegram_bot = None
                self.logger.warning("Telegram bot not configured")
        except Exception as e:
            self.logger.error(f"Failed to initialize Telegram bot: {e}")
            self.telegram_bot = None

    def _init_twilio(self):
        """Initialize Twilio client if configured."""
        try:
            twilio_config = self.alert_config.get('twilio', {})
            account_sid = twilio_config.get('account_sid')
            auth_token = twilio_config.get('auth_token')

            if account_sid and auth_token:
                self.twilio_client = Client(account_sid, auth_token)
                self.twilio_from = twilio_config.get('from_number')
                self.twilio_to_numbers = twilio_config.get('to_numbers', [])
                self.logger.info("Twilio client initialized successfully")
            else:
                self.twilio_client = None
                self.logger.warning("Twilio not configured")
        except Exception as e:
            self.logger.error(f"Failed to initialize Twilio: {e}")
            self.twilio_client = None

    def send_alert(self, detection_data):
        """
        Send alerts through configured channels.

        Args:
            detection_data: Detection information dictionary
        """
        if not self.alert_config.get('enabled', False):
            return

        methods = self.alert_config.get('methods', [])
        alert_message = self._create_alert_message(detection_data)

        for method in methods:
            try:
                if method == 'telegram':
                    # Correctly call the sync wrapper for async coroutine
                    self._send_telegram_alert_sync(alert_message, detection_data)
                elif method == 'email':
                    self._send_email_alert(alert_message, detection_data)
                elif method == 'sms':
                    self._send_sms_alert(alert_message, detection_data)
                elif method == 'desktop':
                    self._send_desktop_alert(alert_message, detection_data)
                elif method == 'sound':
                    self._play_alert_sound(detection_data)
            except Exception as e:
                self.logger.error(f"Failed to send {method} alert: {e}")

    def _create_alert_message(self, detection_data):
        """Create formatted alert message."""
        species = detection_data.get('species', 'Unknown')
        confidence = detection_data.get('confidence', 0)
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(detection_data.get('timestamp', time.time())))

        # Determine risk level and emoji
        risk_emojis = {
            'HIGH': '🚨',
            'MEDIUM': '⚠️',
            'LOW': '🟡',
            'UNKNOWN': '❓'
        }
        risk_level = self._assess_risk_level(species)
        emoji = risk_emojis.get(risk_level, '❓')
        message = (
            f"{emoji} WILDLIFE DETECTION ALERT {emoji}\n\n"
            f"🐾 Species: {species}\n"
            f"📊 Confidence: {confidence:.2f}\n"
            f"⏰ Time: {timestamp}\n"
            f"🎯 Risk Level: {risk_level}\n"
            f"📍 Location: Monitoring Zone\n\n"
            "Take appropriate action immediately!"
        )
        return message

    def _assess_risk_level(self, species):
        """Assess risk level based on species."""
        species_lower = species.lower()
        high_risk = [s.lower() for s in self.config['wildlife_classes']['high_risk']]
        medium_risk = [s.lower() for s in self.config['wildlife_classes']['medium_risk']]
        low_risk = [s.lower() for s in self.config['wildlife_classes']['low_risk']]

        if species_lower in high_risk:
            return 'HIGH'
        elif species_lower in medium_risk:
            return 'MEDIUM'
        elif species_lower in low_risk:
            return 'LOW'
        return 'UNKNOWN'

    async def _send_telegram_alert(self, message, detection_data):
        """Send alert via Telegram."""
        if not self.telegram_bot:
            self.logger.warning("Telegram bot not initialized; skipping alert")
            return
        try:
            await self.telegram_bot.send_message(
                chat_id=self.telegram_chat_id,
                text=message,
                parse_mode='HTML'
            )
            image_path = detection_data.get('image_path')
            if image_path and Path(image_path).exists():
                with open(image_path, 'rb') as photo:
                    await self.telegram_bot.send_photo(
                        chat_id=self.telegram_chat_id,
                        photo=photo,
                        caption=f"Detection Image - {detection_data.get('species', 'Unknown')}"
                    )
            self.logger.info("Telegram alert sent successfully")
        except Exception as e:
            self.logger.error(f"Failed to send Telegram alert: {e}")

    def _send_email_alert(self, message, detection_data):
        """Send alert via email."""
        try:
            email_config = self.alert_config.get('email', {})
            if not all([email_config.get('sender_email'), 
                        email_config.get('sender_password'),
                        email_config.get('recipient_emails')]):
                self.logger.warning("Email configuration incomplete")
                return

            msg = MIMEMultipart()
            msg['From'] = email_config['sender_email']
            msg['To'] = ', '.join(email_config['recipient_emails'])
            msg['Subject'] = f"Wildlife Alert - {detection_data.get('species', 'Unknown')} Detected"
            msg.attach(MIMEText(message, 'plain'))

            image_path = detection_data.get('image_path')
            if image_path and Path(image_path).exists():
                with open(image_path, 'rb') as img_file:
                    img_data = img_file.read()
                    image = MIMEImage(img_data)
                    image.add_header('Content-Disposition', f'attachment; filename=detection_{int(time.time())}.jpg')
                    msg.attach(image)

            server = smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port'])
            server.starttls()
            server.login(email_config['sender_email'], email_config['sender_password'])
            server.send_message(msg)
            server.quit()
            self.logger.info("Email alert sent successfully")
        except Exception as e:
            self.logger.error(f"Failed to send email alert: {e}")

    def _send_sms_alert(self, message, detection_data):
        """Send alert via SMS using Twilio."""
        if not self.twilio_client:
            return
        try:
            short_message = f"WILDLIFE ALERT: {detection_data.get('species', 'Unknown')} detected at {time.strftime('%H:%M:%S')}. Check dashboard for details."
            for number in self.twilio_to_numbers:
                self.twilio_client.messages.create(
                    body=short_message,
                    from_=self.twilio_from,
                    to=number
                )
            self.logger.info("SMS alerts sent successfully")
        except Exception as e:
            self.logger.error(f"Failed to send SMS alert: {e}")

    def _send_desktop_alert(self, message, detection_data):
        """Send desktop notification."""
        try:
            species = detection_data.get('species', 'Unknown')
            notification.notify(
                title=f"Wildlife Detection - {species}",
                message=f"Confidence: {detection_data.get('confidence', 0):.2f}\nTime: {time.strftime('%H:%M:%S')}",
                app_icon=None,
                timeout=10
            )
            self.logger.info("Desktop notification sent successfully")
        except Exception as e:
            self.logger.error(f"Failed to send desktop notification: {e}")

    def _play_alert_sound(self, detection_data):
        """Play alert sound."""
        try:
            import winsound  # Windows only
            risk_level = self._assess_risk_level(detection_data.get('species', 'Unknown'))
            if risk_level == 'HIGH':
                winsound.Beep(1000, 1000)  # 1000 Hz for 1 second
            elif risk_level == 'MEDIUM':
                winsound.Beep(750, 500)
            else:
                winsound.Beep(500, 300)
            self.logger.info("Alert sound played successfully")
        except Exception as e:
            print("\a")  # Terminal bell
            self.logger.warning(f"Could not play sound: {e}")

# Async wrapper for Telegram to allow sync context (used in send_alert)
def run_async_telegram_alert(alert_manager, message, detection_data):
    """Run async Telegram alert in sync context."""
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(alert_manager._send_telegram_alert(message, detection_data))
    finally:
        loop.close()

AlertManager._send_telegram_alert_sync = lambda self, message, detection_data: run_async_telegram_alert(self, message, detection_data)
