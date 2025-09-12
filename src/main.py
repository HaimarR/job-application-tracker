import os
import json
import base64
import requests
from utils.notion_utils import add_to_notion
from utils.gmail_utils import authenticate_gmail, fetch_recent_emails
from utils.email_parser import preprocess_email, extract_json_array

INPUT_FOLDER = "input/"
OUTPUT_FOLDER = "output/"
CREDENTIALS_FOLDER = "config/"
OLLAMA_OUTPUT_FILE = "ollama_output.txt"

def main():
    print("=== Starting Pipeline ===")

    # === Step 1: Load config ===
    print("[1/8] Loading configuration file...", end="")
    with open(f"{CREDENTIALS_FOLDER}config.json") as c:
        config = json.load(c)
    print(" done!")

    # === Step 2: Clear previous Ollama output file ===
    print("[2/8] Cleaning up old logs...", end="")
    if os.path.exists(OLLAMA_OUTPUT_FILE):
        os.remove(OLLAMA_OUTPUT_FILE)
    print(" done!")

    # === Step 3: Authenticate Gmail ===
    print("[3/8] Authenticating with Gmail...", end="")
    gmail_service = authenticate_gmail(
        credentials_path=config["gmail_credentials"],
        token_path=config["gmail_token"]
    )
    print(" success!")

    # === Step 4: Load query ===
    print("[4/8] Loading configuration file...", end="")
    with open(f"{INPUT_FOLDER}gmail_query.json") as q:
        gmail_query = json.load(q)
    print(" done!")

    # === Step 5: Fetch recent emails ===
    print("[5/8] Fetching recent emails based on search queries...", end="")
    emails = fetch_recent_emails(
        gmail_service,
        queries=gmail_query["email_search_queries"],
        exclusions=gmail_query["base_exclusions"],
        newer_than_days=21
    )

    if not emails:
        print(" no matching emails found! Exiting.")
        return

    print(f" found {len(emails)} emails!")

    # Extract and preprocess raw email data
    print("    Extracting email subjects and bodies...", end="")
    emails_to_parse = []
    for email in emails:
        headers = email['payload'].get('headers', [])
        subject = next((h['value'] for h in headers if h['name'].lower() == 'subject'), "")

        body = ""
        for part in email['payload'].get('parts', []):
            if part['mimeType'] == 'text/html':
                body = part['body'].get('data', '')
                break

        if not body:
            continue

        decoded_body = base64.urlsafe_b64decode(body).decode('utf-8')
        emails_to_parse.append({"subject": subject, "body": decoded_body})

    print(f" extracted {len(emails_to_parse)} valid emails.")

    if not emails_to_parse:
        print("No valid emails to parse. Exiting.")
        return

    results = []

    # === Step 6: Process emails with Ollama ===
    print("[6/8] Processing emails with Ollama...")
    for idx, email in enumerate(emails_to_parse, start=1):
        print(f"\n  → Processing email {idx}/{len(emails_to_parse)}")

        # Preprocess
        print("    - Preprocessing email...", end="")
        clean_email = preprocess_email(email["subject"], email["body"])
        print(" done!")

        # Load prompt template
        print("    - Loading prompt template...", end="")
        with open(f"{INPUT_FOLDER}email_parse_prompt.txt") as f:
            prompt_template = f.read()
        print(" done!")

        # Build final prompt
        full_prompt = f"{prompt_template}\n\nInput email:\n{json.dumps([clean_email], indent=2)}"

        # Prepare payload for Ollama
        url = "http://localhost:11434/v1/completions"
        payload = {
            "model": "gemma3:1b",
            "prompt": full_prompt,
            "temperature": 0,
            "max_tokens": 2000
        }

        print(f"    - Sending to Ollama (model={payload['model']})...", end="")
        response = requests.post(url, json=payload)
        print(" sent!")

        print("    - Validating Ollama response...", end="")
        response.raise_for_status()
        data = response.json()
        print(" valid!")

        # Extract output text
        output_text = data["choices"][0]["text"]

        # Parse JSON
        print("    - Parsing Ollama JSON output...", end="")
        result = extract_json_array(output_text)
        if result:
            results.append({
                "parsed": result[0],
                "email": clean_email
            })
            print(" success!")
        else:
            print(" failed! Skipping this email.")

        # Log prompt & output for debugging
        print(f"    - Logging prompt and output to {OLLAMA_OUTPUT_FILE}...", end="")
        with open(OLLAMA_OUTPUT_FILE, "a", encoding="utf-8") as log_file:
            log_file.write("=== EMAIL ===\n")
            log_file.write(json.dumps(clean_email, indent=2))
            log_file.write("\n--- OLLAMA OUTPUT ---\n")
            log_file.write(output_text + "\n\n")
        print(" done!")

    # === Step 7: Send data to Notion ===
    print("\n[7/8] Sending parsed results to Notion...")
    for idx, result in enumerate(results, start=1):
        print(f"  → Sending record {idx}/{len(results)} to Notion...")

        job_data = result["parsed"]
        clean_email = result["email"]

        # Ensure required fields
        job_data.setdefault("company", "Unknown")
        job_data.setdefault("position", "Unknown")
        job_data.setdefault("link", None)

        if job_data['company'] == "Unknown" and job_data['position'] == "Unknown":
            print("    Skipped: Insufficient data (missing company & position).")
            continue

        # Remove "links" key before sending the email content
        email_filtered = {k: v for k, v in clean_email.items() if k != "links"}

        # Send to Notion
        status, response = add_to_notion(
            token=config["notion_token"],
            database_id=config["notion_database_id"],
            job_data=job_data,
            extra_content=email_filtered
        )

        if status == 200:
            print(f"    Success! Page created. Response: {status}")
        else:
            print(f"    Failed to create page. Response: {status} - {response}")

    # === Step 8: Save final parsed results ===
    print("\n[8/8] Saving parsed results locally...", end="")
    with open(f"{OUTPUT_FOLDER}final_parsed_results.json", "w", encoding="utf-8") as out_file:
        json.dump([r["parsed"] for r in results], out_file, indent=2, ensure_ascii=False)
    print(" done!")

    # Final summary
    print("\n=== Processing Complete ===")
    print(f"- Raw Ollama output logged at: {OLLAMA_OUTPUT_FILE}")
    print("- Final parsed results saved at: final_parsed_results.json")


if __name__ == "__main__":
    main()
