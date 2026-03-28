import sys
import asyncio
import datetime
from config import get_connector

async def main():
    if len(sys.argv) < 3:
        print("Error: Missing arguments.")
        print('Usage: python create_sub.py "https://your.webhook.com" "your_user_id"')
        sys.exit(1)
        
    webhook_url = sys.argv[1]
    user_id = sys.argv[2]
    
    # Subscriptions for chat expire in 60 mins. Making it 30 mins for safety.
    expiration = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=30)).isoformat()

    print(f"Creating subscription to {webhook_url} for user {user_id}...")
    
    try:
        connector = get_connector()
        new_sub = await connector.create_subscription(
            notification_url=webhook_url, 
            user_id=user_id, 
            expiration_datetime_str=expiration
        )
        print("\n✅ Success!")
        print("Subscription ID:", new_sub.id)
        
    except Exception as e:
        print(f"\n❌ Failed to create subscription.")
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
