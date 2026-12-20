# Weekly Customer Feedback AI

A small portfolio project that turns a weekly CSV of customer comments into topic and sentiment labels, an urgent-review list, and an email-ready summary. It uses Google's Gemini API for live classification and includes a simple offline keyword baseline for comparison.

## Business problem

Teams receive feedback in several places. Sorting every comment manually takes time, and urgent complaints can be missed. This prototype processes a weekly batch and gives a person a first-pass view of themes and items to review faster. It does not contact customers or make decisions for staff.

## Project files

- `customer_feedback_sample.csv` - 50 fictional comments.
- `reference_labels_30_assistant_review.csv` - assistant-reviewed labels for the first 30 fictional comments, used for the current comparison.
- `manual_labels_30_template.csv` - a blank annotation sheet if you want to replace the assistant review with your own labels.
- `feedback_report.py` - standard-library Python script for keyword dry-run or live Gemini classification.
- `compare_manual_labels.py` - compares predictions with your completed manual labels.
- `n8n-weekly-feedback-report.json` - local n8n workflow configured for Gemini.
- `classification-prompt.md` - classification prompt and safety rules.
- `ai_classifications.json` and `ai_weekly_feedback_report.html` - saved Gemini run output for the fictional sample.
- `keyword_classifications.json` - saved keyword-rule baseline output.
- `weekly_feedback_report_dry_run.html` - saved offline demo report.

## How it works

1. Read a weekly CSV and parse its comments.
2. Ask Gemini to classify each comment into a topic (product quality, delivery, billing, support, usability, pricing, or other), sentiment (positive, neutral, or negative), and an urgent-review flag with a short reason.
3. Save a JSON file with the model output and an HTML report. The n8n workflow can format an email report; email credentials are not included or configured here.
4. A person reviews urgent flags and checks labels before acting.

## Tools and free-tier note

- Python 3.10+ with built-in libraries only.
- n8n self-hosted for the visual weekly workflow.
- Gemini API model `gemini-3.5-flash-lite`. The AI Studio project showed **Free tier** when the key was created. Eligibility, quotas, and availability may vary or change. Free-tier terms can allow Google to use submitted content to improve its products, so this demo uses fictional comments only. See [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing).
- The key is held locally as the `GEMINI_API_KEY` environment variable; no key is included in this repository.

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

Import `n8n-weekly-feedback-report.json` into your self-hosted n8n. The included demo downloads the fictional CSV from the public GitHub repository, then parses it. Do not place real customer data in a public repository. For real use, replace **Download sample feedback CSV** with an approved private source such as Google Sheets or an authenticated internal endpoint. The Gemini HTTP Request node reads `$env.GEMINI_API_KEY` and sends it as the `x-goog-api-key` header; the workflow JSON contains no key. If n8n blocks environment access, configure `N8N_BLOCK_ENV_ACCESS_IN_NODE=false` for the n8n process and restart it. I tested the workflow through **Format email report** using the public fictional sample. The download and CSV parsing steps succeeded with 50 comments, Gemini returned a classification response, and the formatter produced a report for 50 comments with 9 urgent flags. The report is visible in the n8n execution result; this n8n run was not saved as a separate local output file. I did not execute the email node. It still needs a private SMTP credential and a verified destination before use. The workflow is saved and inactive.

## Actual results so far

The Python live run sent all 50 fictional comments to Gemini `gemini-3.5-flash-lite`. It produced 50 classifications with 50 unique IDs, valid topic/sentiment values, and boolean urgency flags. Gemini marked **6** comments for urgent human review. Topic counts: product quality 12, support 11, usability 9, delivery 8, billing 6, pricing 4, other 0. Sentiment counts: negative 29, positive 14, neutral 7. The run saved `ai_classifications.json` and `ai_weekly_feedback_report.html`.

The offline keyword baseline processed all 50 comments: it marked 9 urgent and labeled 18 negative; `other` was its most common topic. These outputs are predictions, not ground truth.

For an initial comparison, I created an assistant-reviewed reference set for the first 30 comments. These labels were produced by an AI assistant and checked for consistency; they are not labels supplied by the project owner or an independent human evaluation. On this 30-comment sample, Gemini's combined field accuracy (topic, sentiment, and urgent counted as 90 decisions) was **81/90 (90.0%)**. Keyword rules scored **64/90 (71.1%)**. Per field:

| Method | Topic | Sentiment | Urgent | Combined fields |
| --- | ---: | ---: | ---: | ---: |
| Gemini | 24/30 (80.0%) | 28/30 (93.3%) | 29/30 (96.7%) | 81/90 (90.0%) |
| Keyword rules | 19/30 (63.3%) | 16/30 (53.3%) | 29/30 (96.7%) | 64/90 (71.1%) |

Examples: the keyword rules called FB006 a billing issue because the substring `fee` appears inside the word "feels"; the comment was about product quality. Gemini called FB005 a product-quality issue even though it described an app crash (usability), and missed the time-sensitive urgent flag on FB029 (an account access problem blocking an invoice needed the next day). FB008 is a genuine boundary case: a damaged delivery box and broken glass could reasonably be labeled delivery or product quality.

These percentages measure agreement with one assistant's reference labels on the first 30 fictional comments. They are not an independent human study and do not predict performance on real customer feedback. The labeled rows and output are in `reference_labels_30_assistant_review.csv` and `manual_label_comparison.txt`. The blank `manual_labels_30_template.csv` is still available if the project owner wants to replace this reference set with their own labels.

To compare against your own labels, fill `manual_labels_30_template.csv` with `manual_topic`, `manual_sentiment`, and `manual_urgent` (`yes` or `no`), then run:

```powershell
python .\compare_manual_labels.py .\manual_labels_30_template.csv
```

Valid topics: `product_quality`, `delivery`, `billing`, `support`, `usability`, `pricing`, `other`; valid sentiments: `positive`, `neutral`, `negative`; urgent: `yes` or `no`.

## Limits

- The sample comments are fictional. Do not send real personal, payment, health, authentication, or confidential information without appropriate approval and protections.
- Gemini output can be wrong, inconsistent, or miss context. Urgency is a review hint, not an emergency detector. Check urgent and ordinary examples.
- Keyword rules are intentionally simple and can miss meaning, sarcasm, and words outside their lists.
- The 30-comment assistant-reviewed sample is small and subjective. Accuracy describes agreement with this reference set only; it is not an independent human evaluation or proof of performance on future customers.
- API quota, model access, n8n version and workflow environment settings can vary. The n8n report-formatting step was tested, but email delivery was not tested or configured.
- This prototype does not deduplicate records, persist historical trends, or alert an on-call team in real time.

## Interview explanation

The interview draft is in `interview_explanation.md` and uses the measured results above.
