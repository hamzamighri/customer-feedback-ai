# Two-minute interview explanation

I built a small customer feedback analysis project to help a business review weekly comments more quickly. When a team receives many comments, it can be difficult to spot repeated problems or urgent cases. My prototype reads a CSV file, labels each comment by topic and sentiment, and highlights comments for a person to review.

I made two versions: a Python script and a visual workflow in n8n. Both use Google's Gemini API for AI classification, and the project also has a simple keyword-based version as a baseline. I kept the API key in a local environment variable and did not put it in the repository.

In the Python live run, Gemini classified 50 fictional comments and marked 6 urgent. The n8n workflow also processed 50 comments and formatted a report with 9 urgent flags. Those are separate runs, and the difference shows that AI results can vary. I left the workflow inactive and did not run its email step.

I compared Gemini and the keyword rules on the first 30 comments using an assistant-generated reference set. Across topic, sentiment, and urgency, Gemini matched 81 of 90 labels, or 90 percent. The keyword rules matched 64 of 90, or 71.1 percent. This is a small comparison against reference labels, not an independent human study.

The examples show why review matters. A keyword rule treated “feels” as a billing issue because it contains the letters “fee.” Gemini missed an urgent time deadline in a comment about account access before an invoice was due. So I would use the system to organize feedback and suggest items to inspect, not to make final decisions.

The sample comments are fictional, and the reference set is small. Before using a tool like this with real customers, I would collect approved human labels, test on more examples, protect the data, and verify the email destination and workflow settings.