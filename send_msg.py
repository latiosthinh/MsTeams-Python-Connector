import sys
import asyncio
from config import get_connector

async def main():
    if len(sys.argv) < 3:
        print("Error: Missing arguments.")
        print('Usage: python send_msg.py "Message Content" "19:your_chat_id@thread.v2"')
        sys.exit(1)
        
    content = sys.argv[1]
    chat_id = sys.argv[2]

    print(f"Sending message to chat {chat_id}...")
    
    try:
        connector = get_connector()
        sent_message = await connector.send_message(chat_id, content)
        print("\n✅ Success!")
        print("Message ID:", sent_message.id)
    except Exception as e:
        print(f"\n❌ Failed to send message.")
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
