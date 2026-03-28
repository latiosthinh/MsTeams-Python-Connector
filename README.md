# Microsoft Teams Python Connector

This project provides a Python connector to send and receive chat messages in Microsoft Teams using the Microsoft Graph API.

## Setup Instructions

### 1. Prerequisites

Make sure you have Python 3.8+ installed.

Install the required Python dependencies:
```bash
pip install -r requirements.txt
```

### 1.5. (Important) Get a Developer Sandbox/Tenant

If you do not have a commercial Office 365 subscription or a Microsoft Teams license attached to your current Azure Active Directory (Microsoft Entra ID), you will encounter a `403 Forbidden` error when trying to create/send messages.

> [!WARNING]
> **Recent Microsoft Policy Change:** Microsoft recently restricted the free Microsoft 365 Developer sandbox environment. You can no longer generate a free E5 sandbox using just a personal outlook.com account. 

To acquire a tenant that can run Microsoft Teams APIs, you have three options:
1. **Visual Studio Subscription (Free Sandbox)**: If you possess a **Visual Studio Professional or Enterprise** subscription, you automatically qualify for the free developer sandbox. Go to [Visual Studio Benefits](https://my.visualstudio.com/benefits) to activate your M365 Developer E5 tenant.
2. **ISV Success Program (Free Sandbox)**: If your company is part of the Microsoft AI Cloud Partner Program (MAICPP) or ISV Success Program, you can [request a sandbox](https://developer.microsoft.com/en-us/microsoft-365/dev-program).
3. **Paid License (Fallback)**: If you don't qualify for the above, your only option for testing the MS Graph API is to create a new Azure tenant and purchase a single basic tier commercial license (like *Microsoft 365 Business Basic*) for around ~$6/month.

Log into the Azure Portal using this valid tenant's admin account to create your App Registration before continuing.

### 2. Configure Environment Variables

Create your environment file:
1. Copy the `.env.example` file and name the new file `.env`.
   ```bash
   cp .env.example .env
   ```
2. You need to obtain credentials from your Azure Portal to fill in the `.env` file.

#### How to get values for your `.env` file:

**TEAMS_TENANT_ID & TEAMS_CLIENT_ID:**
1. Go to the [Azure Portal](https://portal.azure.com/).
2. Search for and navigate to **Microsoft Entra ID** (formerly Azure Active Directory).
3. In the left-hand menu, click on **App registrations**.
4. Click **New registration**.
   - Name your application (e.g., "Teams Chat Connector").
   - Under Supported account types, choose "Accounts in this organizational directory only" (Single tenant).
   - Click **Register**.
5. You will be taken to the Overview page of your newly created App.
   - Copy the **Application (client) ID** and paste it into `.env` as `TEAMS_CLIENT_ID`.
   - Copy the **Directory (tenant) ID** and paste it into `.env` as `TEAMS_TENANT_ID`.

**TEAMS_CLIENT_SECRET:**
*Note: This is only required if you intend to authenticate automatically in the background (Application Permissions) without logging into a browser each time.*
1. On your App registration page, click on **Certificates & secrets** in the left menu.
2. Under Client secrets, click **New client secret**.
3. Add a description, choose an expiry, and click **Add**.
4. **Important**: Copy the **Value** of the client secret immediately (it will be hidden later). Paste this into `.env` as `TEAMS_CLIENT_SECRET`.

### 3. Configure API Permissions

Your Azure application needs permission to interact with Teams.
1. On your App registration page, click on **API permissions**.
2. Click **Add a permission** -> **Microsoft Graph**.
3. Choose the type of permission based on how you authenticate:
   - If using `TEAMS_CLIENT_SECRET` (Application permissions): Choose **Application permissions**, search for `Chat.ReadWrite.All` and `ChatMessage.ReadWrite.All`, and add them. *You will likely need an admin to grant admin consent.*
   - If logging in interactively via browser (Delegated permissions): Choose **Delegated permissions**, search for `Chat.ReadWrite` and `ChatMessage.Send`, and add them.

## Usage

Once your `.env` is configured, you can run the provided scripts from your terminal. If you did not provide a `TEAMS_CLIENT_SECRET`, your terminal will prompt you to open a browser window and enter a code to authenticate on behalf of your user account.

### 1. Create a Chat
Creates a group chat across a comma-separated list of user emails.
```bash
python create_chat.py "user1@yourdomain.com, user2@yourdomain.com"
```

### 2. Send a Message
Sends a message by passing the message content and the exact Chat ID (e.g. `19:xxxx@thread.v2`).
```bash
python send_msg.py "Hello from Python Connector" "19:your_chat_id@thread.v2"
```

### 3. Fetch Recent Messages
Fetches up to `N` messages chronologically for a specific user.
```bash
# Usage: python get_msgs.py [user_id] [chat_id] [amount]
python get_msgs.py "your_internal_user_id" "19:your_chat_id@thread.v2" 20
```

### 4. Create a Webhook Subscription
Tells Microsoft Graph to POST new messages to your webhook URL. This expires automatically after 30-60 minutes.
```bash
# Usage: python create_sub.py [webhook_url] [user_id]
python create_sub.py "https://your.webhook.com" "your_internal_user_id"
```
