# Weekly Customer Feedback AI

A small portfolio project that turns a weekly CSV of customer comments into topic and sentiment labels, an urgent-review list, and an email-ready summary. It demonstrates a practical business workflow: collect feedback, structure it, spot issues that may need attention, and share a concise report.

## Business problem

Teams can receive customer comments across surveys, email, chat, and web forms. Reading and sorting every comment by hand takes time, and time-sensitive complaints can get buried. This prototype processes a weekly batch and gives a human a consistent first-pass view of themes and urgent items.

## What is included

- `n8n-weekly-feedback-report.json` — importable n8n workflow, set for Monday at 08:00.
- `customer_feedback_sample.csv` — 50 fictional comments with a few deliberately urgent examples.
- `feedback_report.py` — local Python version using only the standard library.
- `classification-prompt.md` — exact system and user prompt templates used by both paths.

## How it works

1. A weekly schedule starts the n8n workflow (or you run the Python script yourself / schedule it with your operating system).
2. The workflow reads a CSV and parses its rows. Expected columns are `feedback_id`, `submitted_at`, `comment`, and `channel`. Python also accepts `id`, `date`, and `feedback` aliases.
3. One AI API request classifies every non-empty comment. Topics are product quality, delivery, billing, support, usability, pricing, and other. Sentiment is positive, neutral, or negative. The model adds an urgent flag and short reason where the comment may signal safety, privacy/security, major outage/access, serious payment, or time-critical customer harm.
4. The workflow formats a summary and classifications as an HTML email. The Python script saves the same kind of HTML report and can send it over SMTP.
5. A person reviews urgent flags and decides what to do. The model does not contact customers or make business decisions.

## Demo status

The Python offline dry-run was run on the 50 fictional comments and produced the sample HTML report. The n8n workflow is an importable template; its local CSV reader path must be changed after import. The live OpenAI and email steps were not run because they require private service credentials. The offline dry-run uses simple keyword rules, not an AI model, so its labels need human review.

## Tools used

- n8n for the scheduled visual workflow.
- OpenAI Chat Completions API (model `gpt-4o-mini` in the example) for classification and summarization. You need an API key and API billing/credits; a ChatGPT subscription is separate from API access.
- CSV for portable sample input; SMTP for email delivery.
- Python 3.10+ for the local alternative; no extra Python packages.

## Run with n8n

### A. Prepare n8n

1. Start an n8n instance. The included file-source workflow is intended for self-hosted n8n because it reads a file from the n8n host. n8n Cloud cannot read a file from your computer by that path. For Cloud, replace the **Read feedback CSV** and **Parse CSV rows** nodes with Google Sheets nodes, connect your Google account, and map the sheet columns to the same four fields. The rest of the workflow can stay the same.
2. If using Docker, mount a local folder containing the CSV into the n8n container. For current n8n versions, a straightforward path is a mount to `/home/node/.n8n-files` and a node path of `/home/node/.n8n-files/customer_feedback_sample.csv`. If you choose another mount such as `/files`, allow that folder in the n8n file-access setting for your version. The path must exist inside the container, not just on your laptop. In a non-Docker install, use the full path that n8n can access.
3. In n8n, open **Workflows → Import from File** and select `n8n-weekly-feedback-report.json`.

### B. Add credentials and settings

1. Open **Classify and summarize with OpenAI**. Replace `REPLACE_WITH_OPENAI_API_KEY` in the Authorization header with your API key (`Bearer ` followed by the key). Keep the key private. If your n8n version offers a credential-based header option, use that and remove the placeholder instead of storing a key directly in the workflow.
2. Open **Email weekly report**. Set sender and recipient email addresses, then create/select an SMTP credential for your mail provider. Many providers require an app password. Do not use your normal account password if the provider says to use an app password.
3. Check the **Every Monday 08:00** trigger and adjust the day/time to your timezone and reporting cycle. n8n uses the workflow/instance timezone setting.
4. Save the workflow. It is imported inactive; turn it on after a successful manual test.

### C. Try the sample

1. Make sure the CSV file path is reachable from n8n.
2. Select **Execute Workflow** once. Check each node's output, especially the parsed row count, OpenAI response, urgent flags, and email node.
3. Confirm the report arrives in the intended inbox. The sample contains 50 comments and intentionally includes urgent-like cases, such as possible account compromise, an allergy concern, private data exposure, and access outages.
4. After the manual run succeeds, activate the schedule.

### Google Sheets source option

For a Google Sheet, create columns matching the CSV headers. Replace the file-read and CSV-parse nodes with a Google Sheets **Get Row(s)** node, authorize the Google account in n8n, select the document and tab, and return all rows for the reporting period. If the sheet grows over time, filter rows by date or a `report_week` column so old comments are not resent in every weekly report. Never share a sheet containing real personal data as a public link.

## Run locally with Python

Python 3.10 or later is needed. For a free first preview, use the new offline dry-run mode; it uses simple word matching, not an AI model, and needs no API key or internet connection:

```powershell
python .\feedback_report.py --input .\customer_feedback_sample.csv --output .\weekly_feedback_report.html --dry-run --no-email
```

To get AI-generated labels instead, set your API key as an environment variable (an API key is a private code that lets the script use the paid AI service). On Windows PowerShell:

```powershell
$env:OPENAI_API_KEY = "your-api-key"
python .\feedback_report.py --input .\customer_feedback_sample.csv --no-email
```

Both commands save an HTML report that you can open in a browser. AI API use is billed separately from a ChatGPT subscription; the amount depends on the provider's current model pricing and how much text is sent. The script does not print the API key.

3. To send email too, configure these environment variables with values from your mail provider: `SMTP_HOST`, `SMTP_PORT` (often 587), `SMTP_USER`, `SMTP_PASSWORD`, `EMAIL_FROM`, and `EMAIL_TO`. Then run the same command without `--no-email`.
4. To automate weekly runs locally, use Windows Task Scheduler, macOS launchd, or Linux cron to run the script at the desired time. Ensure the scheduled task has access to the environment variables and uses the project folder as its working directory.

## Business value

The workflow replaces repetitive first-pass sorting with one weekly batch run and gives staff a short view of common feedback topics plus a queue of comments that may need faster human review. As a portfolio estimate, if a person spends 2 minutes reading and tagging each of 50 comments, the baseline is about 100 minutes per week; a 5-minute human review of the generated report would save roughly 95 minutes (about 1.6 hours) per week. This is an illustrative assumption, not a measured result. Actual time depends on comment length, exception handling, and how carefully staff validate AI output. Urgent flags can shorten time to awareness, but delivery speed and resolution still depend on the team.

## Limitations and responsible use

- AI labels can be wrong, inconsistent, or miss sarcasm and context. Urgency is a triage hint, not a guaranteed emergency detector. Review all urgent flags and sample ordinary ones.
- The model may invent or miscount themes in its short summary. Compare it with the actual rows before sharing.
- Do not send sensitive personal, health, payment-card, authentication, or confidential data to an AI API without organizational approval and appropriate protections. Use synthetic or anonymized data for a portfolio demo.
- API use may incur cost and depends on network access, account limits, and provider availability.
- The sample is fictional. It has no customer names, emails, or phone numbers.
- The n8n file path, node settings, UI labels, and email credentials can vary by n8n version and deployment. The JSON is a starting workflow that needs the configuration above.
- This prototype does not deduplicate repeat comments, persist labels to a database, calculate statistically robust trends, or notify an on-call responder immediately. It is a weekly report, not a live incident system.

## What you should test yourself

- Import the workflow and confirm there are no node warnings in your n8n version.
- Test with the sample CSV and verify that all 50 IDs appear once, each topic and sentiment is valid, and the known urgent-like samples are surfaced. The model can vary between runs, so inspect the reasons rather than requiring exact wording.
- Try empty comments, a missing column, a malformed CSV, quotes/commas inside comments, and a much larger batch.
- Check the AI API key, account access, quota, model availability, and request errors.
- Confirm SMTP login, sender authorization, recipient address, spam-folder delivery, and your provider's sending limits.
- Confirm the weekly schedule timezone, and that the workflow is active and the n8n server is running at the scheduled time.
- If using Google Sheets, test OAuth access, selected tab, date filtering, and permission changes.
- Check data handling, retention, access controls, and approval before using real customer feedback.

## Interview explanation

“I built a weekly feedback triage workflow. It reads structured comments from a CSV or, with a small source-node change, Google Sheets. I use one AI request to label each comment by topic and sentiment, flag potentially urgent issues with a reason, and draft a short summary. n8n formats and emails the report; I also wrote a Python version for local use. I designed the prompt to constrain categories, require machine-readable JSON, and treat comment text as untrusted input. The result is a decision-support aid: a person reviews the flags because AI can miss context or misclassify. My next improvements would be saving labels back to a sheet, tracking trends over time, measuring precision of urgent flags against human review, and adding duplicate detection.”

## Suggested portfolio metrics

For a credible follow-up evaluation, ask a reviewer to label a sample of comments, then measure topic accuracy and urgent-flag precision/recall. Track the time spent preparing each weekly report before and after the workflow. Keep assumptions and sample size visible; do not present the illustrative time estimate above as an observed result.


