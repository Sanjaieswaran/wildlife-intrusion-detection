"""
Alert Manager Module
===================
Handles multiple alert channels including Telegram, SMS, desktop notifications,
and Cell Broadcast (CAP) generation.
"""

import logging
import requests
import asyncio
from telegram import Bot
from twilio.rest import Client
from plyer import notification
from pathlib import Path
from datetime import datetime, timezone
import uuid
import xml.etree.ElementTree as ET

class AlertManager:
    """Manages multiple alert channels for wildlife detections."""

    def __init__(self, config, socketio=None):
        self.config = config
        self.socketio = socketio
        self.logger = logging.getLogger(__name__)
        self.alert_config = config.get('alerts', {})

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
        except Exception as e:
            self.logger.error(f"Failed to initialize Twilio: {e}")
            self.twilio_client = None

    def send_alert(self, detection_data):
        """Send alerts through all configured channels."""
        if not self.alert_config.get('enabled', False):
            return

        methods = self.alert_config.get('methods', [])
        risk_level = self._assess_risk_level(detection_data.get('species', 'Unknown'))
        detection_data['risk_level'] = risk_level
        alert_message = self._create_alert_message(detection_data)

        for method in methods:
            try:
                if method == 'telegram':
                    self._send_telegram_alert_sync(alert_message, detection_data)
                elif method == 'sms':
                    self._send_sms_alert(detection_data)
                elif method == 'cell_broadcast' and risk_level == 'HIGH':
                    self._send_cell_broadcast_alert(detection_data)
                elif method == 'desktop':
                    self._send_desktop_alert(detection_data)
                elif method == 'mobile_app':
                    self._send_mobile_app_alert(detection_data)
            except Exception as e:
                self.logger.error(f"Failed to send {method} alert: {e}")

    def _create_alert_message(self, detection_data):
        """Create a formatted text message for standard alerts."""
        species = detection_data.get('species', 'Unknown')
        confidence = detection_data.get('confidence', 0)
        timestamp_obj = detection_data.get('created_at', datetime.now())
        timestamp_str = timestamp_obj.strftime('%Y-%m-%d %H:%M:%S')
        risk_level = detection_data.get('risk_level', 'Unknown')
        emoji = {'HIGH': '🚨', 'MEDIUM': '⚠️', 'LOW': '🟡'}.get(risk_level, '❓')
        
        return (
            f"{emoji} WILDLIFE DETECTION ALERT {emoji}\n\n"
            f"🐾 Species: {species}\n"
            f"📊 Confidence: {confidence*100:.1f}%\n"
            f"⏰ Time: {timestamp_str}\n"
            f"🎯 Risk Level: {risk_level}\n"
            f"📍 Location: {self.config.get('site_name', 'Monitoring Zone')}"
        )

    def _assess_risk_level(self, species):
        """Assess risk level based on species defined in config."""
        species_lower = species.lower()
        high_risk = [s.lower() for s in self.config['wildlife_classes']['high_risk']]
        medium_risk = [s.lower() for s in self.config['wildlife_classes']['medium_risk']]
        if species_lower in high_risk: return 'HIGH'
        if species_lower in medium_risk: return 'MEDIUM'
        return 'LOW'

    def _generate_cap_alert(self, detection_data):
        """Generates an XML payload in the Common Alerting Protocol (CAP) v1.2 format."""
        cb_config = self.alert_config.get('cell_broadcast', {})
        alert_id = str(uuid.uuid4())
        sender = cb_config.get('sender_id', 'UNKNOWN_SENDER')
        sent_time = datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')
        species = detection_data.get('species', 'animal')
        risk_level = detection_data.get('risk_level', 'Unknown')
        
        urgency, severity, certainty = "Immediate", "Severe" if risk_level == 'HIGH' else "Moderate", "Observed"

        alert = ET.Element('alert', xmlns="urn:oasis:names:tc:emergency:cap:1.2")
        ET.SubElement(alert, "identifier").text = alert_id
        ET.SubElement(alert, "sender").text = sender
        ET.SubElement(alert, "sent").text = sent_time
        ET.SubElement(alert, "status").text = "Actual"
        ET.SubElement(alert, "msgType").text = "Alert"
        ET.SubElement(alert, "scope").text = "Public"
        info = ET.SubElement(alert, "info")
        ET.SubElement(info, "category").text = "Security"
        ET.SubElement(info, "event").text = "Wildlife Intrusion"
        ET.SubElement(info, "urgency").text = urgency
        ET.SubElement(info, "severity").text = severity
        ET.SubElement(info, "certainty").text = certainty
        ET.SubElement(info, "headline").text = f"WILDLIFE ALERT: {species.upper()} SIGHTING"
        ET.SubElement(info, "description").text = f"A high-risk {species} has been detected in your vicinity. Please stay indoors and avoid travel until further notice."
        area = ET.SubElement(info, "area")
        ET.SubElement(area, "areaDesc").text = f"Area around {self.config.get('site_name', 'the monitoring zone')}"
        ET.SubElement(area, "circle").text = f"{cb_config.get('monitoring_zone_gps')} {cb_config.get('broadcast_radius_km')}"
        
        ET.indent(alert, space="\t", level=0)
        return ET.tostring(alert, encoding='unicode')

    def _send_cell_broadcast_alert(self, detection_data):
        """Generates and 'sends' a CAP alert to a mock government gateway."""
        self.logger.info("High-risk detection. Preparing Cell Broadcast (CAP) alert...")
        cap_xml = self._generate_cap_alert(detection_data)
        gateway_url = self.alert_config.get('cell_broadcast', {}).get('gateway_url')
        if not gateway_url:
            self.logger.warning("Cell broadcast gateway URL not configured. Cannot send alert.")
            return

        self.logger.debug(f"Generated CAP XML:\n{cap_xml}")
        try:
            headers = {'Content-Type': 'application/cap+xml'}
            response = requests.post(gateway_url, data=cap_xml.encode('utf-8'), headers=headers)
            self.logger.info(f"Successfully submitted CAP alert to gateway: {gateway_url} (Status: Mocked)")
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Failed to submit CAP alert to gateway: {e}")

    async def _send_telegram_alert_async(self, message, detection_data):
        """Coroutine to send alert via Telegram."""
        if not self.telegram_bot: return
        try:
            await self.telegram_bot.send_message(chat_id=self.telegram_chat_id, text=message)
            image_path = f"src/dashboard/static/{detection_data.get('image_path')}" # f"static/{detection_data.get('image_path')}"
            if image_path and Path(image_path).exists():
                with open(image_path, 'rb') as photo:
                    await self.telegram_bot.send_photo(chat_id=self.telegram_chat_id, photo=photo)
            self.logger.info("Telegram alert sent successfully")
        except Exception as e:
            self.logger.error(f"Failed to send Telegram alert: {e}")

    def _send_telegram_alert_sync(self, message, detection_data):
        """Wrapper to run the async telegram function in a sync context."""
        try:
            asyncio.run(self._send_telegram_alert_async(message, detection_data))
        except RuntimeError: # Handles case where an event loop is already running
            loop = asyncio.get_event_loop()
            loop.create_task(self._send_telegram_alert_async(message, detection_data))

    def _send_sms_alert(self, detection_data):
        """Send alert via SMS using Twilio."""
        if not self.twilio_client: return
        try:
            short_message = f"WILDLIFE ALERT: {detection_data.get('species', 'Unknown')} detected at {detection_data.get('created_at').strftime('%H:%M:%S')}. Risk: {detection_data.get('risk_level')}."
            for number in self.twilio_to_numbers:
                self.twilio_client.messages.create(body=short_message, from_=self.twilio_from, to=number)
            self.logger.info("SMS alerts sent successfully")
        except Exception as e:
            self.logger.error(f"Failed to send SMS alert: {e}")
    
    def _send_mobile_app_alert(self, detection_data):
        """Send REAL Push Notification via Expo."""
        
        # 1. THE TARGET: Your verified phone token
        # (Spaces inside brackets removed to prevent errors)
        TARGET_TOKEN = "ExponentPushToken[xrfZWqIOHir-gCYkfubU-E]" 

        if not TARGET_TOKEN.startswith("ExponentPushToken"):
            self.logger.warning("No valid Push Token set. Check alert_manager.py")
            return

        # 2. THE PAYLOAD
        try:
            # Format the time nicely
            time_str = datetime.now().strftime("%H:%M:%S")
            species = detection_data.get('species', 'Unknown')
            risk = detection_data.get('risk_level', 'HIGH')

            message = {
                "to": TARGET_TOKEN,
                "sound": "default",
                "title": "⚠️ WILDLIFE ALERT!",
                "body": f"CRITICAL: {species} detected at {time_str}. Risk: {risk}",
                "data": {
                    "species": species,
                    "risk_level": risk,
                    # NOTE: For local testing, this static image is fine.
                    # For production, you would upload the 'detection_data' image to a server (S3/Cloudinary) 
                    # and put that URL here so the user sees the REAL photo.
                    "image": "https://cdn-icons-png.flaticon.com/512/3756/3756623.png" 
                }
            }
            
            # 3. SEND TO EXPO
            response = requests.post(
                "https://exp.host/--/api/v2/push/send",
                json=message,
                headers={
                    "host": "exp.host", 
                    "accept": "application/json", 
                    "accept-encoding": "gzip, deflate", 
                    "content-type": "application/json"
                }
            )
            
            # Log the result
            if response.status_code == 200:
                self.logger.info(f"✅ Push Notification SENT to {TARGET_TOKEN}")
            else:
                self.logger.error(f"❌ Push Notification Failed: {response.text}")
            
        except Exception as e:
            self.logger.error(f"Failed to send Push Notification: {e}")

    '''def _send_mobile_app_alert(self, detection_data):
        """Send REAL Push Notification via Expo."""
        
        # 1. THE TARGET: Put the token you see on your phone screen here
        # In a real app, you would store these in a database.
        # Example: "ExponentPushToken[xxxxxxxxxxxxxxxxxxxxxx]"
        TARGET_TOKEN = "ExponentPushToken[ xrfZWqIOHir-gCYkfubU-E ]" 

        if not TARGET_TOKEN.startswith("ExponentPushToken"):
            self.logger.warning("No valid Push Token set. Check alert_manager.py")
            return

        # 2. THE PAYLOAD
        try:
            message = {
                "to": TARGET_TOKEN,
                "sound": "default",
                "title": "⚠️ WILDLIFE ALERT!",
                "body": f"A {detection_data.get('species')} has been detected nearby!",
                "data": {
                    "species": detection_data.get('species'),
                    "risk_level": detection_data.get('risk_level'),
                    # Use Ngrok URL here later for public images
                    "image": "https://cdn-icons-png.flaticon.com/512/3756/3756623.png" 
                }
            }
            
            # 3. SEND TO EXPO
            response = requests.post(
                "https://exp.host/--/api/v2/push/send",
                json=message,
                headers={"host": "exp.host", "accept": "application/json", "accept-encoding": "gzip, deflate", "content-type": "application/json"}
            )
            
            self.logger.info(f"Push Notification Sent! Status: {response.status_code}")
            
        except Exception as e:
            self.logger.error(f"Failed to send Push Notification: {e}")'''

    '''def _send_mobile_app_alert(self, detection_data):
        """Send alert to the mobile app via Socket.IO."""
        if self.socketio:
            try:
                # Ensure datetime is JSON serializable
                if 'created_at' in detection_data and isinstance(detection_data['created_at'], datetime):
                    detection_data['created_at'] = detection_data['created_at'].isoformat()
                
                self.socketio.emit('new_alert', detection_data)
                self.logger.info("Mobile app alert sent successfully via Socket.IO")
            except Exception as e:
                self.logger.error(f"Failed to send mobile app alert via Socket.IO: {e}")
        else:
            self.logger.warning("Socket.IO not configured, cannot send mobile app alert.")'''


    def _send_desktop_alert(self, detection_data):
        """Send desktop notification."""
        try:
            notification.notify(
                title=f"Wildlife Alert: {detection_data.get('species', 'Unknown')}",
                message=f"Risk Level: {detection_data.get('risk_level')}\nConfidence: {detection_data.get('confidence', 0)*100:.1f}%",
                timeout=10
            )
            self.logger.info("Desktop notification sent")
        except Exception as e:
            self.logger.error(f"Failed to send desktop notification: {e}")




            '''' 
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
        except Exception as e:
            self.logger.error(f"Failed to initialize Twilio: {e}")
            self.twilio_client = None

               
    def _generate_cap_alert(self, detection_data):
        """Generates an XML payload in the Common Alerting Protocol (CAP) v1.2 format."""
        cb_config = self.alert_config.get('cell_broadcast', {})
        alert_id = str(uuid.uuid4())
        sender = cb_config.get('sender_id', 'UNKNOWN_SENDER')
        sent_time = datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')
        species = detection_data.get('species', 'animal')
        risk_level = detection_data.get('risk_level', 'Unknown')
        
        urgency, severity, certainty = "Immediate", "Severe" if risk_level == 'HIGH' else "Moderate", "Observed"

        alert = ET.Element('alert', xmlns="urn:oasis:names:tc:emergency:cap:1.2")
        ET.SubElement(alert, "identifier").text = alert_id
        ET.SubElement(alert, "sender").text = sender
        ET.SubElement(alert, "sent").text = sent_time
        ET.SubElement(alert, "status").text = "Actual"
        ET.SubElement(alert, "msgType").text = "Alert"
        ET.SubElement(alert, "scope").text = "Public"
        info = ET.SubElement(alert, "info")
        ET.SubElement(info, "category").text = "Security"
        ET.SubElement(info, "event").text = "Wildlife Intrusion"
        ET.SubElement(info, "urgency").text = urgency
        ET.SubElement(info, "severity").text = severity
        ET.SubElement(info, "certainty").text = certainty
        ET.SubElement(info, "headline").text = f"WILDLIFE ALERT: {species.upper()} SIGHTING"
        ET.SubElement(info, "description").text = f"A high-risk {species} has been detected in your vicinity. Please stay indoors and avoid travel until further notice."
        area = ET.SubElement(info, "area")
        ET.SubElement(area, "areaDesc").text = f"Area around {self.config.get('site_name', 'the monitoring zone')}"
        ET.SubElement(area, "circle").text = f"{cb_config.get('monitoring_zone_gps')} {cb_config.get('broadcast_radius_km')}"
        
        ET.indent(alert, space="\t", level=0)
        return ET.tostring(alert, encoding='unicode')


                  
                        def _send_cell_broadcast_alert(self, detection_data):
        """Generates and 'sends' a CAP alert to a mock government gateway."""
        self.logger.info("High-risk detection. Preparing Cell Broadcast (CAP) alert...")
        cap_xml = self._generate_cap_alert(detection_data)
        gateway_url = self.alert_config.get('cell_broadcast', {}).get('gateway_url')
        if not gateway_url:
            self.logger.warning("Cell broadcast gateway URL not configured. Cannot send alert.")
            return

        self.logger.debug(f"Generated CAP XML:\n{cap_xml}")
        try:
            headers = {'Content-Type': 'application/cap+xml'}
            response = requests.post(gateway_url, data=cap_xml.encode('utf-8'), headers=headers)
            self.logger.info(f"Successfully submitted CAP alert to gateway: {gateway_url} (Status: Mocked)")
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Failed to submit CAP alert to gateway: {e}")
'''