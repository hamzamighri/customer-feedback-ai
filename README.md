# Weekly Customer Feedback AI

A small portfolio project that turns a weekly CSV of customer comments into topic and sentiment labels, an urgent-review list, and an email-ready summary. It uses Google's Gemini API for live classification and includes a simple offline keyword baseline for comparison.

## Business problem

Teams receive feedback in several places. Sorting every comment manually takes time, and urgent complaints can be missed. This prototype processes a weekly batch and gives a person a first-pass view of themes and items to review faster. It does not contact customers or make decisions for staff.

## Project files

- `customer_feedback_sample.csv` - 50 fictional comments.
- `manual_labels_30_template.csv` - a blank 30-comment annotation sheet for your own labels.
- `feedback_report.py` - standard-library Python script for keyword dry-run or live Gemini classification.
- `compare_manual_labels.py` - compares predictions with your completed manual labels.
- `n8n-weekly-feedback-report.json` - local n8n workflow configured for Gemini.
- `classification-prompt.md` - classification prompt and safety rules.
- `weekly_feedback_report_dry_run.html` - saved offline demo report.

## How it works

1. Read a weekly CSV and parse its comments.
2. Ask Gemini to classify each comment into a topic (product quality, delivery, billing, support, usability, pricing, or other), sentiment (positive, neutral, or negative), and an urgent-review flag with a short reason.
3. Save a JSON file with the model output and an HTML report. The n8n workflow can format an email report; email credentials are not included or configured here.
4. A person reviews urgent flags and checks labels before acting.

## Tools and free-tier note

- Python 3.10+ with built-in libraries only.
- n8n self-hosted for the visual weekly workflow.
- Gemini API model `gemini-3.5-flash-lite`. Google currently lists a free tier for this model, but eligibility, quotas, and availability can vary by account and may change. Free-tier terms can allow Google to use submitted content to improve its products, so this demo uses fictional comments only. See [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing).
- Create a key in [Google AI Studio](https://aistudio.google.com/apikey). Keep it on your computer as `GEMINI_API_KEY`; never commit it, add it to the workflow JSON, or share a screenshot showing it.

## Run with Python

In PowerShell, set the environment variable for the current terminal session, then run the live request. Replace the placeholder locally; do not paste the key into GitHub or a chat:

```powershell
$env:GEMINI_API_KEY = "paste-your-key-here"
python .\feedback_report.py --input .\customer_feedback_sample.csv --output .\ai_weekly_feedback_report.html --json-output .\ai_classifications.json --no-email
```

For a no-key offline keyword baseline:

```powershell
python .\feedback_report.py --input .\customer_feedback_sample.csv --output .\weekly_feedback_report_dry_run.html --json-output .\keyword_classifications.json --dry-run --no-email
```

The key is only needed in the local process environment for live calls. The script does not print it. Close that PowerShell window when finished to remove the session variable. Email sending is optional and not set up in this demo.

## Run with n8n

Import `n8n-weekly-feedback-report.json` into your self-hosted n8n. Set the **Read feedback CSV** node to a CSV path available on the computer running n8n. The Gemini HTTP Request node reads `$env.GEMINI_API_KEY` and sends it as the `x-goog-api-key` header; the workflow JSON contains no key. If n8n blocks environment access, configure `N8N_BLOCK_ENV_ACCESS_IN_NODE=false` for the n8n process and restart it. Test by executing nodes through **Format email report**. The email node still needs a private SMTP credential and is not required to save the report. Keep the workflow inactive until you have checked its settings and email destination.

## Current evidence and results

The offline keyword-rule run was completed against all 50 fictional comments. It printed: "Analyzed 50 comments with dry run (offline keyword rules); urgent flags: 9." The generated preview showed 18 comments labeled negative and `other` as the most common topic. These are keyword-rule outputs, not AI results or ground truth. The n8n file reader and **Prepare AI request** node were also executed successfully in the local workflow; a full Gemini request has not yet been run.

A 30-row manual-label template is provided, but it is intentionally blank so the reference labels can come from the project owner. After filling `manual_topic`, `manual_sentiment`, and `manual_urgent` (yes/no), use this command after both predictions are saved:

```powershell
python .\compare_manual_labels.py
```

The comparison reports per-field accuracy for keyword rules and Gemini, combined field accuracy, and up to five disagreement examples per method. Fill labels only after reviewing each comment. Valid topics: `product_quality`, `delivery`, `billing`, `support`, `usability`, `pricing`, `other`; valid sentiments: `positive`, `neutral`, `negative`; urgent: `yes` or `no`.

## Limits

- The sample comments are fictional. Do not send real personal, payment, health, authentication, or confidential information without appropriate approval and protections.
- Gemini output can be wrong, inconsistent, or miss context. Urgency is a review hint, not an emergency detector. Check urgent and ordinary examples.
- Keyword rules are intentionally simple and can miss meaning, sarcasm, and words outside their lists.
- A 30-comment hand-labeled sample is small and subjective. Accuracy describes only those reviewed examples and is not proof of performance on future customers.
- API quota, model access, n8n version, file permissions, and workflow environment settings can vary. Email delivery is not tested or configured.
- This prototype does not deduplicate records, persist historical trends, or alert an on-call team in real time.

## Interview explanation

Write this after the live run and manual comparison so the numbers and examples reflect actual results rather than only the offline demo.
