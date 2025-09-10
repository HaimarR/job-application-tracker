import subprocess
import json

def parse_email(subject: str, body: str):
    """
    Use Gemma3 1B to parse the email for company, position, and link.
    Returns a dict: {"company": str, "position": str, "link": str or None}
    """

    # Construct the prompt for the model
    prompt = f"""
    You are an email parser. Extract the following fields from the email:

    - company
    - position (job title)
    - link (URL to the application)

    If a field is not present, return "Unknown" for company/position and null for link.

    Email subject:
    {subject}

    Email body:
    {body}

    Return output in strict JSON format:
    {{"company": ..., "position": ..., "link": ...}}
    """

    # Call Ollama Gemma3 via CLI
    result = subprocess.run(
        ["ollama", "eval", "gemma3:1b", "--prompt", prompt, "--json"],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(f"Ollama parsing failed: {result.stderr}")

    # Parse JSON output
    try:
        parsed = json.loads(result.stdout)
    except json.JSONDecodeError:
        raise ValueError(f"Failed to parse JSON from Ollama output: {result.stdout}")

    return {
        "company": parsed.get("company", "Unknown"),
        "position": parsed.get("position", "Unknown"),
        "link": parsed.get("link")
    }
