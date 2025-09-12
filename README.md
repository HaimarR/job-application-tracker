# Job Application Tracker

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

A Python-based automation tool that **fetches job application emails**, **extracts key information using LLMs**, and **logs them directly into a Notion database** for streamlined tracking.

This project integrates **Gmail API**, **Ollama (LLM)**, and **Notion API** to create a fully automated pipeline that removes the manual effort of sorting through application emails and tracking them.

------------------------------------------------------------------------

## Table of Contents

- [Why This Project Exists](#why-this-project-exists)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
  - [1. Clone the Repository](#1-clone-the-repository)
  - [2. Set Up a Python Environment](#2-set-up-a-python-environment)
  - [3. Install Dependencies](#3-install-dependencies)
  - [4. Install Ollama](#4-install-ollama)
  - [5. Configure Gmail OAuth](#5-configure-gmail-oauth)
  - [6. Configure Notion Integration](#6-configure-notion-integration)
  - [7. Set Up `config.json`](#7-set-up-configjson)
  - [8. Inspect inputs in `input/`](#8-inspect-inputs-in-input)
  - [9. Run the Project](#9-run-the-project)
- [Project Flowchart](#project-flowchart)
- [Future Plans / TODO](#future-plans--todo)
- [License](#license)

------------------------------------------------------------------------

## Why This Project Exists {#why-this-project-exists}

As a **software engineering student and aspiring SQA engineer**, I wanted to solve a problem I face personally:\
keeping track of dozens of job applications and related emails.

Manually parsing job application emails and logging them into Notion or spreadsheets is **time-consuming and error-prone**.\
This project automates that process, allowing me to:

- Focus on the actual **job search process**
- Show off my ability to **integrate multiple APIs** and build **production-ready automation**
- Experiment with **LLM-powered parsing**, demonstrating practical AI applications

------------------------------------------------------------------------

## Features {#features}

- **Automated email fetching**\
    Uses Gmail API to fetch recent job application emails.
- **LLM-powered email parsing**\
    Uses an Ollama local model to extract:
  - Company name
  - Position
  - Application link
- **Automatic Notion logging**\
    Creates and updates a Notion database for tracking.
- **JSON logging for debugging**\
    Logs raw LLM output for full transparency and review.
- **Configurable search queries**\
    Flexible filtering through `config.json`.

------------------------------------------------------------------------

## Tech Stack {#tech-stack}

| Component       | Technology                                                   |
|-----------------------------------------|-------------------------------|
| **Language**    | Python 3.9+                                                 |
| **AI/LLM**      | [Ollama](https://ollama.com/) (local LLM, `gemma3:1b` model) |
| **Email**       | Gmail API                                                    |
| **Database**    | Notion API                                                   |
| **Data Format** | JSON                                                         |
| **Deployment**  | Local machine (CLI-based)                                    |

------------------------------------------------------------------------

## Getting Started {#getting-started}

Follow these steps to set up and run the project on your machine.

------------------------------------------------------------------------

### 1. Clone the Repository

``` bash
git clone https://github.com/your-username/job-application-tracker.git
cd job-application-tracker
```

------------------------------------------------------------------------

### 2. Set Up a Python Environment

Using `venv`:

``` bash
python -m venv venv
source venv/bin/activate   # Mac/Linux
venv\Scripts\activate      # Windows
```

------------------------------------------------------------------------

### 3. Install Dependencies

Install all required Python libraries:

``` bash
pip install -r requirements.txt
```

**Example `requirements.txt`:**

```txt
requests
google-api-python-client
google-auth-httplib2
google-auth-oauthlib
```

------------------------------------------------------------------------

### 4. Install Ollama

Ollama is used to run the local LLM that parses email content.

1. **Install Ollama**

    - [Download Ollama](https://ollama.com/download) for your OS.
    - Follow installation instructions for your platform.

2. **Pull the model**:

    ``` bash
    ollama pull gemma3:1b
    ```

3. **Verify installation**:

    ``` bash
    ollama run gemma3:1b
    ```

    If you see a prompt to interact with, Ollama is working.

------------------------------------------------------------------------

### 5. Configure Gmail OAuth

This project uses Gmail's OAuth 2.0 to access your inbox securely.

1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a **new project** or select an existing one.
3. Navigate to **APIs & Services → Credentials**.
4. Create **OAuth 2.0 Client ID**:
    - Application Type: `Desktop`
    - Download the `credentials.json` file.
5. Save the file in your config folder (default: `config/`), e.g., `credentials.json`.

The first time you run the project, it will generate a `token.json` file automatically after authentication.

------------------------------------------------------------------------

### 6. Configure Notion Integration

1. Go to [Notion Integrations](https://www.notion.so/my-integrations).
2. Create a new integration.
3. Copy the **Internal Integration Token**.
4. In Notion, share your job application database with the integration:
    - Open the database page.
    - Click **Share** → Select your integration → **Invite**.

------------------------------------------------------------------------

### 7. Set Up `config.json`

Create a `config.json` file in your config folder (default: `config/`):

``` json
{
  "gmail_credentials": "credentials.json",
  "gmail_token": "token.json",
  "notion_token": "YOUR_NOTION_TOKEN",
  "notion_database_id": "YOUR_NOTION_DATABASE_ID"
}
```

------------------------------------------------------------------------

### 8. Inspect inputs in `input/`

The query used to fetch emails is in `input/gmail_query.json`:

- **`email_search_queries`**: Keywords used to filter job-related emails.
- **`base_exclusions`**: Words to ignore, such as newsletters or spam.

You can configure this query as you wish. See [the Google API Docs](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/list?apix_params=%7B%22userId%22%3A%22me%22%2C%22q%22%3A%22application%20newer_than%3A7d%22%7D).

The prompt passed to the Ollama model is in `input/email_parse_prompt.txt`.
The cleaned email is then appended to the prompt before being sent to the model.

------------------------------------------------------------------------

### 9. Run the Project

Once everything is configured:

``` bash
python src/main.py
```

------------------------------------------------------------------------

## Project Flowchart {#project-flowchart}

Here's what happens under the hood:

``` mermaid
flowchart TD
    A[Start] --> B[Load config.json]
    B -->|Success| C[Clear previous Ollama output file]
    C --> D[Authenticate with Gmail]
    D -->|Success| E[Fetch recent emails using queries]
    E -->|No emails found| F[Print 'No emails to parse' and Exit]
    E -->|Emails found| G[Extract email data: Subject + HTML Body]
    G --> H[Preprocess email content]

    H --> I[Load prompt template from email_parse_prompt.txt]
    I --> J[Build full prompt with email data]
    J --> K[Send prompt to Ollama API]
    K --> L[Receive response from Ollama]

    L --> M[Check if response is valid JSON]
    M -->|Valid JSON| N[Extract parsed job data]
    M -->|Invalid JSON| O[Log issue and skip email]

    N --> P[Log raw email and Ollama output to ollama_output.txt]
    O --> P

    P --> Q[Check required fields: company, position, link]
    Q -->|Missing both company & position| R[Skip email]
    Q -->|At least one present| S[Prepare email data for Notion]

    S --> T[Send parsed data to Notion]
    T --> U[Save final parsed results to final_parsed_results.json]

    U --> V[Print completion summary]
    V --> W[End]

    %% Styling
    style A fill:#4caf50,stroke:#333,stroke-width:2,color:white
    style W fill:#4caf50,stroke:#333,stroke-width:2,color:white
    style F fill:#ffcccc,stroke:#333,stroke-width:2,color:#333
    style O fill:#ffcccc,stroke:#333,stroke-width:2,color:#333
```

------------------------------------------------------------------------

## Future Plans / TODO

Here’s what’s next for this project:

- **Code Polish & Optimization**

  - Improve structure and readability.
  - Make the pipeline more efficient.

- **Config Improvements**

  - Extract search queries into a separate configuration file.
  - Allow dynamic query loading.

- **Command-Line Interface (CLI)**

  - Make it easier to run with custom options.

  - Example:

    ``` bash
    job-tracker --days 30 --query "internship"
    ```

- **Enhanced Logging**
  - Add colored logs and better error messages.
- **Dockerization**
  - Package the app into a container for easier deployment.

------------------------------------------------------------------------

## License {#license}

This project is licensed under the [MIT License](LICENSE).

You are free to:

- Use
- Modify
- Distribute

------------------------------------------------------------------------

## Final Notes

This project reflects my **real-world problem solving skills**, combining:

- API integrations
- AI-powered parsing
- Automation
- Clean data management.

This project represents how I **take initiative to solve practical problems** using modern tools and technologies.
