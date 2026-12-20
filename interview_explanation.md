# Two-minute interview explanation

I built a small customer feedback analysis project to help a business sort weekly comments faster. When a team receives many comments, it can be hard to notice repeated problems or urgent cases quickly. My prototype reads a CSV file, labels each comment by topic and sentiment, and marks comments that may need faster human review.

I used Python for the local version, Gemini Flash-Lite for AI classification, and n8n for the visual workflow. I tested the live Python version on 50 fictional comments. Gemini returned 50 classifications and marked 6 as urgent. I also ran a simple keyword-based version, which marked 9 urgent. Both versions save results that can be reviewed in a report.

To compare the methods, I created an independent reference set for 30 comments. Against those reference labels, Gemini got 90 percent of the topic, sentiment, and urgency decisions right. The keyword rules got 71.1 percent. Gemini was better at sentiment in this sample: 93.3 percent, compared with 53.3 percent for the rules. Both methods matched the reference urgency label on 29 of 30 comments.

There were still mistakes. The keyword rules treated the word "feels" as a billing issue because it contains the letters "fee." Gemini missed an urgent time deadline in a comment about being locked out of an account before needing an invoice. This showed me why a person should review the output.

The comments are fictional and the reference set is small, so these results do not prove how the system would perform with real customers. I would next test more reviewed examples and check the n8n workflow with the live API before using it in a business process.
