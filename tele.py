import asyncio
from telegram import Bot

async def send_test_message(bot_token, chat_id, text):
    bot = Bot(token=bot_token)
    await bot.send_message(chat_id=chat_id, text=text)

def main():
    # Replace these with your actual bot token and chat ID
    # OR better yet, load them from environment variables or a secure config file
    bot_token = "YOUR_TELEGRAM_BOT_TOKEN"
    chat_id = "YOUR_TELEGRAM_CHAT_ID"
    text = "Test message from Wildlife Detection System"

    if bot_token == "YOUR_TELEGRAM_BOT_TOKEN":
        print("Please configure your Telegram bot token in tele.py or via environment variables.")
        return

    asyncio.run(send_test_message(bot_token, chat_id, text))

if __name__ == "__main__":
    main()
