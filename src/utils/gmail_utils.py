from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
import os

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def authenticate_gmail(credentials_path='credentials.json', token_path='token.json'):
    creds = None

    # Load existing token if it exists
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)

    # If no valid credentials, run OAuth flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(port=8080)
        # Save new token as JSON
        with open(token_path, 'w') as token_file:
            token_file.write(creds.to_json())

    return build('gmail', 'v1', credentials=creds)


def fetch_recent_emails(service, queries, exclusions="", newer_than_days=14):
    """
    Fetch recent emails matching multiple queries, excluding duplicates.
    
    Args:
        service: Gmail API service instance.
        queries: List of query strings.
        exclusions: String of Gmail search exclusions (e.g., -from, -subject, etc.).
        newer_than_days: Number of days to look back.
    
    Returns:
        List of unique Gmail messages.
    """
    all_messages = {}
    for q in queries:
        full_query = f"({q}) {exclusions} newer_than:{newer_than_days}d"
        results = service.users().messages().list(userId='me', q=full_query).execute()
        messages = results.get('messages', [])
        for msg in messages:
            # Use message ID to deduplicate
            all_messages[msg['id']] = msg
    
    # Fetch full messages
    return [service.users().messages().get(userId='me', id=msg_id).execute()
            for msg_id in all_messages]

