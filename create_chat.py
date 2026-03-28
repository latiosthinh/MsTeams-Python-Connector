import sys
import asyncio
from config import get_connector

async def main():
    if len(sys.argv) < 2:
        print("Error: Missing user emails.")
        print('Usage: python create_chat.py "email1@domain.com, email2@domain.com"')
        sys.exit(1)
        
    emails_str = sys.argv[1]
    user_emails = [e.strip() for e in emails_str.split(",") if e.strip()]

    print(f"Creating chat with {user_emails}...")
    
    try:
        connector = get_connector()
        new_chat = await connector.create_group_chat(user_emails)
        print("\n✅ Success!")
        print("Created chat ID:", new_chat.id)
    except Exception as e:
        print(f"\n❌ Failed to create chat.")
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
