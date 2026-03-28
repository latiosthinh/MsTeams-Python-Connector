import os
import asyncio
from typing import List, Optional

from azure.identity.aio import ClientSecretCredential
from azure.identity import DeviceCodeCredential
from msgraph import GraphServiceClient
from msgraph.generated.models.chat import Chat
from msgraph.generated.models.chat_type import ChatType
from msgraph.generated.models.aad_user_conversation_member import AadUserConversationMember
from msgraph.generated.models.chat_message import ChatMessage
from msgraph.generated.models.item_body import ItemBody
from msgraph.generated.models.body_type import BodyType
from msgraph.generated.models.subscription import Subscription
from msgraph.generated.users.item.chats.item.messages.messages_request_builder import MessagesRequestBuilder
from kiota_abstractions.base_request_configuration import RequestConfiguration

class TeamsChatConnector:
    """
    A Python connector for Microsoft Teams Chat using the Microsoft Graph API.
    """

    def __init__(self, tenant_id: str, client_id: str, client_secret: Optional[str] = None):
        """
        Initialize the GraphServiceClient.
        If client_secret is provided, it uses ClientSecretCredential (Application permissions).
        If client_secret is None, it uses DeviceCodeCredential (Delegated permissions), which
        will prompt the user to log in via a browser link and code.
        """
        if client_secret:
            print("Using ClientSecretCredential (Application Permissions)")
            self.credential = ClientSecretCredential(
                tenant_id=tenant_id,
                client_id=client_id,
                client_secret=client_secret
            )
            scopes = ['https://graph.microsoft.com/.default']
        else:
            print("Using DeviceCodeCredential (Delegated Permissions)")
            self.credential = DeviceCodeCredential(
                tenant_id=tenant_id,
                client_id=client_id
            )
            # Default scopes for chat operations
            scopes = ['Chat.ReadWrite', 'ChatMessage.Send', 'ChatMessage.Read']

        self.client = GraphServiceClient(credentials=self.credential, scopes=scopes)
        
        # Workaround for a bug in msgraph-sdk==1.0.0 where the base_url is initialized with enum names instead of values
        self.client.request_adapter.base_url = "https://graph.microsoft.com/v1.0"

    async def _resolve_user_id(self, user_email: str) -> str:
        """Helper function to find a user's ID by their email (UPN)."""
        result = await self.client.users.by_user_id(user_email).get()
        if result and result.id:
            return result.id
        raise ValueError(f"User ID not found for email: {user_email}")

    async def create_group_chat(self, user_emails: List[str]) -> Chat:
        """
        Create a new group chat with the given list of user emails.
        """
        members = []
        for email in user_emails:
            members.append(
                AadUserConversationMember(
                    odata_type="#microsoft.graph.aadUserConversationMember",
                    roles=["owner"],
                    additional_data={
                        "user@odata.bind": f"https://graph.microsoft.com/v1.0/users('{email}')"
                    }
                )
            )

        chat_body = Chat(
            chat_type=ChatType.Group,
            members=members
        )

        return await self.client.chats.post(chat_body)

    async def send_message(self, chat_id: str, content: str, is_html: bool = False) -> ChatMessage:
        """
        Send a message to a specific chat by ID.
        """
        content_type = BodyType.Html if is_html else BodyType.Text
        message_body = ChatMessage(
            body=ItemBody(
                content=content,
                content_type=content_type,
            )
        )
        return await self.client.chats.by_chat_id(chat_id).messages.post(message_body)

    async def get_chat_messages(self, user_id: str, chat_id: str, top: int = 50) -> List[ChatMessage]:
        """
        Retrieve messages from a specific chat.
        Requires user_id and chat_id.
        Fetches messages strictly ordered by creation datetime descending.
        """
        query_params = MessagesRequestBuilder.MessagesRequestBuilderGetQueryParameters(
            top=top,
            orderby=["createdDateTime desc"]
        )
        request_config = RequestConfiguration(query_parameters=query_params)
        
        response = await self.client.users.by_user_id(user_id).chats.by_chat_id(chat_id).messages.get(
            request_configuration=request_config
        )
        
        return response.value if response and response.value else []

    async def create_subscription(self, notification_url: str, user_id: str, expiration_datetime_str: str) -> Subscription:
        """
        Create a webhook subscription to listen for new chat messages.
        `notification_url` must be public and respond to MS Graph validation requests.
        `expiration_datetime_str` should be an ISO format timestamp within 1 hour for chat changes.
        """
        # Resource path for getting all messages for a specific user.
        resource_path = f"/users/{user_id}/chats/getAllMessages"

        # Assuming client certificate for encrypted notifications isn't provided here for simplicity,
        # but in production, Microsoft Teams messages webhooks require include_resource_data=True
        # and an encryption_certificate (public key) to receive the message context securely.

        subscription_body = Subscription(
            change_type="created,updated",
            notification_url=notification_url,
            resource=resource_path,
            expiration_date_time=expiration_datetime_str,
            client_state="SecretClientStateString",
        )

        return await self.client.subscriptions.post(subscription_body)
