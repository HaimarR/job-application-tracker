import requests

def add_to_notion(token, database_id, job_data, extra_content=None):
    """
    Add a new job application entry to the Notion database.

    Args:
        token (str): Notion integration token.
        database_id (str): ID of the Notion database.
        job_data (dict): Contains keys:
                         - position
                         - company
                         - link
        extra_content (dict, optional): Additional email data like subject and body.
    """
    url = "https://api.notion.com/v1/pages"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    # === Properties for database fields ===
    data = {
        "parent": {"database_id": database_id},
        "properties": {
            "Company": {
                "title": [{"text": {"content": job_data["company"]}}]
            },
            "Position": {
                "rich_text": [{"text": {"content": job_data["position"]}}]
            },
            "Link": {
                "url": job_data["link"]
            },
            "Stage": {
                "status": {"name": "Applied"}
            }
        }
    }

    # === Add email content as blocks ===
    if extra_content:
        blocks = []
        for key, value in extra_content.items():
            if not value:
                continue
            blocks.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {"type": "text", "text": {"content": f"{key}: {value}"}}
                    ]
                }
            })
        if blocks:
            data["children"] = blocks

    # === Send request to Notion ===
    response = requests.post(url, headers=headers, json=data)
    return response.status_code, response.json()
