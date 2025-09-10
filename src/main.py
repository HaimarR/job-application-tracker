import json
import base64
from utils.gmail_utils import authenticate_gmail, fetch_recent_emails
from utils.email_parser import parse_email
from utils.notion_utils import add_to_notion

def main():
    # Load config
    with open("config.json") as f:
        config = json.load(f)

    # Authenticate Gmail
    gmail_service = authenticate_gmail(
        credentials_path=config["gmail_credentials"],
        token_path=config["gmail_token"]
    )

    # Fetch recent emails
    emails = fetch_recent_emails(gmail_service, config["email_search_query"])

    for email in emails:
        # Extract email subject
        subject = email['payload']['headers'][0]['value'] if 'headers' in email['payload'] else ""

        # Extract email body
        body = ""
        if 'parts' in email['payload']:
            for part in email['payload']['parts']:
                if part['mimeType'] == 'text/html':
                    body = part['body'].get('data', '')
                    break

        if not body:
            continue

        # Decode base64 email body
        decoded_body = base64.urlsafe_b64decode(body).decode('utf-8')

        # Parse email using Gemma3
        try:
            job_data = parse_email(subject, decoded_body)
        except Exception as e:
            print(f"Failed to parse email: {e}")
            continue

        print(f"Parsed Job Data: {job_data}")

        # Add to Notion
        status, response = add_to_notion(
            config["notion_token"],
            config["notion_database_id"],
            job_data
        )
        print(f"Notion Response: {status} - {response}")


if __name__ == "__main__":
    main()
