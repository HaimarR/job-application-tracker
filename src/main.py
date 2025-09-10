import json
import base64
from src.utils.gmail_utils import authenticate_gmail, fetch_recent_emails
from src.utils.email_parser import parse_email
from src.utils.notion_utils import add_to_notion

def main():
    # Load configuration
    with open("config.json") as f:
        config = json.load(f)

    # Authenticate with Gmail API
    gmail_service = authenticate_gmail(
        credentials_path=config["gmail_credentials"],
        token_path=config["gmail_token"]
    )

    # Fetch recent job-related emails
    emails = fetch_recent_emails(gmail_service, config["email_search_query"])

    print(f"Found {len(emails)} emails to process...")

    for email in emails:
        # Extract subject
        subject = email.get('payload', {}).get('headers', [])
        subject_text = next((h['value'] for h in subject if h['name'] == 'Subject'), "No Subject")

        # Extract body safely
        body = ""
        payload = email.get('payload', {})
        if 'parts' in payload and len(payload['parts']) > 0:
            body = payload['parts'][0]['body'].get('data', '')
        elif 'body' in payload:
            body = payload['body'].get('data', '')

        if not body:
            print("No body found, skipping email.")
            continue

        decoded_body = base64.urlsafe_b64decode(body).decode('utf-8')

        # Parse job data from email
        job_data = parse_email(subject_text, decoded_body)
        print(f"\nParsed Job Data: {job_data}")

        # Skip if company or position is missing
        if job_data['company'] == "Unknown" and job_data['position'] == "Unknown":
            print("Insufficient data, skipping this email.")
            continue

        # Push to Notion database
        status, response = add_to_notion(
            token=config["notion_token"],
            database_id=config["notion_database_id"],
            job_data=job_data
        )
        print(f"Notion Response: {status} - {response}")

if __name__ == "__main__":
    main()
