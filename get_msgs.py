import sys
import asyncio
from config import get_connector

async def main():
    if len(sys.argv) < 3:
        print("Error: Missing arguments.")
        print('Usage: python get_msgs.py "your_user_id" "19:your_chat_id@thread.v2" [top_n]')
        sys.exit(1)
        
    user_id = sys.argv[1]
    chat_id = sys.argv[2]
    top = int(sys.argv[3]) if len(sys.argv) > 3 else 50

    print(f"Fetching up to {top} recent messages from chat {chat_id}...")
    
    try:
        connector = get_connector()
        messages = await connector.get_chat_messages(user_id=user_id, chat_id=chat_id, top=top)
        
        print(f"\n✅ Success! ({len(messages)} messages found)\n")
        
        for msg in messages:
            content = msg.body.content if msg.body else "[No content]"
            sender = msg.from_.user.display_name if msg.from_ and msg.from_.user else "System"
            print(f"[{msg.created_date_time}] {sender}: {content}")
            
    except Exception as e:
        print(f"\n❌ Failed to fetch messages.")
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
