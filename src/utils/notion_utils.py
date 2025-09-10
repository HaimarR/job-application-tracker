import requests
import datetime

def add_to_notion(token, database_id, job_data):
    """
    Add a new job application entry to the Notion database.

    Args:
        token (str): Notion integration token.
        database_id (str): ID of the Notion database.
        job_data (dict): Dictionary with keys:
                         - position
                         - company
                         - link
    """
    url = "https://api.notion.com/v1/pages"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    # Match your Notion database schema
    data = {
        "parent": {"database_id": database_id},
        "properties": {
            "Company": {
                "title": [
                    {"text": {"content": job_data["company"]}}
                ]
            },
            "Position": {
                "rich_text": [
                    {"text": {"content": job_data["position"]}}
                ]
            },
            "Link": {
                "url": job_data["link"]
            },
            "Stage": {
                "status": {
                    "name": "Applied"  # Default starting stage
                }
            }
        }
    }

    response = requests.post(url, headers=headers, json=data)
    return response.status_code, response.json()
