import os
import json
import base64
import requests
from utils.gmail_utils import authenticate_gmail, fetch_recent_emails
from utils.email_parser import preprocess_email, extract_json_array
# from utils.notion_utils import add_to_notion  # We'll enable this later

OLLAMA_OUTPUT_FILE = "ollama_output.txt"


def main():
    # === Step 1: Load config ===
    with open("config.json") as f:
        config = json.load(f)

    # === Step 2: Clear previous Ollama output file ===
    if os.path.exists(OLLAMA_OUTPUT_FILE):
        os.remove(OLLAMA_OUTPUT_FILE)

    # === Step 3: Authenticate Gmail ===
    gmail_service = authenticate_gmail(
        credentials_path=config["gmail_credentials"],
        token_path=config["gmail_token"]
    )

    # === Step 4: Fetch recent emails ===
    emails = fetch_recent_emails(
        gmail_service,
        queries=config["email_search_queries"],
        exclusions=config["base_exclusions"],
        newer_than_days=21
    )

    emails_to_parse = []
    for email in emails:
        # Extract email subject
        headers = email['payload'].get('headers', [])
        subject = next((h['value'] for h in headers if h['name'].lower() == 'subject'), "")

        # Extract email body (only HTML parts)
        body = ""
        for part in email['payload'].get('parts', []):
            if part['mimeType'] == 'text/html':
                body = part['body'].get('data', '')
                break

        if not body:
            continue

        # Decode base64 email body
        decoded_body = base64.urlsafe_b64decode(body).decode('utf-8')
        emails_to_parse.append({"subject": subject, "body": decoded_body})

    if not emails_to_parse:
        print("No emails to parse.")
        return

    print(f"Fetched {len(emails_to_parse)} emails to parse.")

    # with open("fetched_emails.txt", "w", encoding="utf-8") as testfile:
    #     for email in emails_to_parse:
    #         clean_email = preprocess_email(email["subject"], email["body"])
    #         testfile.write(f"{clean_email}\n")

    results = []

    # === Step 5: Process each email individually with Ollama ===
    for email in emails_to_parse:
        clean_email = preprocess_email(email["subject"], email["body"])

        # Load prompt template
        with open("email_parse_prompt.txt") as f:
            prompt_template = f.read()

        # Build full prompt for this email
        full_prompt = f"{prompt_template}\n\nInput email:\n{json.dumps([clean_email], indent=2)}"

        # === Write prompt to a separate file for inspection ===
        with open("last_prompt.txt", "w", encoding="utf-8") as prompt_file:
            prompt_file.write(full_prompt)

        # === Call Ollama API ===
        url = "http://localhost:11434/v1/completions"
        payload = {
            "model": "gemma3:1b",
            "prompt": full_prompt,
            "temperature": 0,
            "max_tokens": 2000
        }

        response = requests.post(url, json=payload)
        response.raise_for_status()
        data = response.json()

        # Extract output text
        output_text = data["choices"][0]["text"]

        # === Log raw output for debugging ===
        with open(OLLAMA_OUTPUT_FILE, "a", encoding="utf-8") as log_file:
            log_file.write("=== EMAIL ===\n")
            log_file.write(json.dumps(clean_email, indent=2))
            log_file.write("\n--- OLLAMA OUTPUT ---\n")
            log_file.write(output_text + "\n\n")

        # === Parse the JSON array from Ollama output ===
        parsed = []
        result = extract_json_array(output_text)
        if result:
            parsed.append(result)


        # Default values for missing fields
        for item in parsed:
            item.setdefault("company", "Unknown")
            item.setdefault("position", "Unknown")
            item.setdefault("link", None)
            results.append(item)

    # === Step 6: Write final results to JSON file ===
    with open("final_parsed_results.json", "w", encoding="utf-8") as out_file:
        json.dump(results, out_file, indent=2, ensure_ascii=False)

    print("Processing complete.")
    print(f"- Raw Ollama output: {OLLAMA_OUTPUT_FILE}")
    print("- Final parsed results: final_parsed_results.json")


if __name__ == "__main__":
    main()
