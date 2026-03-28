import os
from dotenv import load_dotenv
from teams_connector import TeamsChatConnector

def get_connector() -> TeamsChatConnector:
    """Loads environment variables and returns a configured TeamsChatConnector."""
    load_dotenv()
    
    TENANT_ID = os.environ.get("TEAMS_TENANT_ID")
    CLIENT_ID = os.environ.get("TEAMS_CLIENT_ID")
    
    # Optional: Set this if using Application Permissions. If left as None, 
    # it defaults to DeviceCodeCredential (interactive login).
    CLIENT_SECRET = os.environ.get("TEAMS_CLIENT_SECRET", None)

    if not TENANT_ID or not CLIENT_ID:
        raise ValueError("TEAMS_TENANT_ID and TEAMS_CLIENT_ID must be set in your .env file")

    return TeamsChatConnector(
        tenant_id=TENANT_ID,
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET
    )
