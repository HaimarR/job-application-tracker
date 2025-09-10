import re
from bs4 import BeautifulSoup

# Keywords to identify positions
POSITION_KEYWORDS = [
    "Intern", "Internship", "Software Engineer", "Engineering Intern",
    "Co-op", "Developer", "SDE", "Software Development Engineer"
]

# Words that indicate a line might reference the company
APPLICATION_KEYWORDS = [
    "application", "applied", "thanks", "thank you", "received", "submitted", "interest"
]

EXCLUDE_SIGNATURE_WORDS = [
    "The", "Team", "Recruit", "Talent", "Acquisition",
    "HR", "Human", "Resources", "Hiring"
]

def parse_email(email_subject: str, email_body: str):
    """
    Parse an email (subject + body HTML) and extract:
    - position
    - company
    - link (prefer links containing company name)
    """
    # Combine subject + body
    combined_html = f"<div>{email_subject}</div>{email_body}"
    soup = BeautifulSoup(combined_html, "html.parser")

    # --- Step 1: Extract candidate lines ---
    candidate_lines = []
    for elem in soup.find_all(['p', 'div', 'span', 'li']):
        text = elem.get_text(separator=" ").strip()
        if text:
            candidate_lines.append(text)
    # Include text from <a> tags
    for a in soup.find_all('a', href=True):
        link_text = a.get_text(separator=" ").strip()
        if link_text:
            candidate_lines.append(link_text)
    # Include subject if not already present
    if email_subject.strip() and email_subject.strip() not in candidate_lines:
        candidate_lines.insert(0, email_subject.strip())

    combined_text = " ".join(candidate_lines)

    # --- Step 2: Detect position ---
    position = "Unknown"
    for line in candidate_lines:
        for keyword in POSITION_KEYWORDS:
            match = re.search(rf'([A-Z][A-Za-z\s/&\-]*{re.escape(keyword)}[A-Za-z\s/&\-]*)', line)
            if match:
                position = match.group(1).strip()
                break
        if position != "Unknown":
            break

    # --- Step 3: Detect company ---
    company = "Unknown"

    # Helper to extract company from signature line
    def extract_company_from_signature(line):
        # Remove everything before the first ', '
        if ', ' in line:
            line = line.split(', ', 1)[1]
        words = line.split()
        filtered = [w for w in words if w not in EXCLUDE_SIGNATURE_WORDS]
        return " ".join(filtered).strip() if filtered else "Unknown"

    # Step 1: check last 5 lines for a signature
    for l in reversed(candidate_lines[-5:]):
        comp = extract_company_from_signature(l)
        if comp != "Unknown":
            company = comp
            break

    # Step 2: fallback to previous heuristics if no company found in signature
    if company == "Unknown":
        # Lines near position
        for i, line in enumerate(candidate_lines):
            if position != "Unknown" and position in line:
                neighborhood = candidate_lines[max(0, i-1): i+2]
                for l in neighborhood:
                    if any(k.lower() in l.lower() for k in APPLICATION_KEYWORDS):
                        matches = re.findall(r'\b([A-Z][A-Za-z0-9&®]+(?:\s[A-Z0-9&®]+)*)\b', l)
                        filtered = [m for m in matches if not any(w.lower() in m.lower() for w in EXCLUDE_SIGNATURE_WORDS)]
                        if filtered:
                            company = filtered[-1].strip()
                            break
                if company != "Unknown":
                    break

        # Lines containing application keywords
        if company == "Unknown":
            for l in candidate_lines:
                if any(k.lower() in l.lower() for k in APPLICATION_KEYWORDS):
                    matches = re.findall(r'\b([A-Z][A-Za-z0-9&®]+(?:\s[A-Z0-9&®]+)*)\b', l)
                    filtered = [m for m in matches if not any(w.lower() in m.lower() for w in EXCLUDE_SIGNATURE_WORDS)]
                    if filtered:
                        company = filtered[-1].strip()
                        break

    # --- Step 4: Extract link ---
    links = [a.get('href') for a in soup.find_all('a', href=True)]
    link = None
    if company != "Unknown":
        company_lower = company.lower().replace(' ', '')
        for url in links:
            if company_lower in url.lower():
                link = url
                break
    # Fallback: first <a> link
    if not link and links:
        link = links[0]
    # Fallback: plain-text URLs
    if not link:
        urls = re.findall(r'https?://[^\s]+', combined_text)
        if urls:
            link = urls[0]

    return {
        "position": position,
        "company": company,
        "link": link
    }
