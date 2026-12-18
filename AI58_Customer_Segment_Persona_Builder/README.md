# AI-58 Customer Segment Persona Builder

A Streamlit mini-project that uses RFM-style customer segmentation and AI-generated campaign personas.

## Features
- Upload and validate customer purchase CSV data.
- Calculate Recency, Frequency and Monetary scores with Pandas.
- Assign customers to Champions, Loyal, At Risk and Lost segments.
- Display segment counts and revenue charts.
- Generate a persona, exactly two campaign offers and an SMS under 160 characters for each segment using Groq.

## Required CSV columns
`customer_id`, `city_tier`, `last_purchase_date`, `orders_12m`, `spend_12m`, `top_category`

## RFM rules
- Recency: 5 = 0–30 days; 4 = 31–60; 3 = 61–90; 2 = 91–180; 1 = over 180.
- Frequency: 1 = 0 orders; 2 = 1–2; 3 = 3–5; 4 = 6–9; 5 = 10+.
- Monetary: 1 = ₹0–1,000; 2 = ₹1,001–3,000; 3 = ₹3,001–7,000; 4 = ₹7,001–15,000; 5 = over ₹15,000.
- Champions: R>=4 and F>=4.
- Loyal: R>=3 and F>=3, excluding Champions.
- At Risk: R<=2 and F>=2.
- Lost: remaining customers.

## Privacy and responsible AI
Pandas performs all calculations locally. Only aggregate metrics grouped by segment are included in the Groq prompt. Customer rows, customer IDs and raw CSV data are not sent to Groq. Never commit API keys or `.env` files.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
Set `GROQ_API_KEY` as an environment variable, or configure it in Streamlit Secrets.

## Streamlit deployment
Deploy `app.py` from this repository and add `GROQ_API_KEY` in the app's Secrets settings.

## Testing
Run:
```bash
pytest -q
```
Record actual test results in `test-log.md`. Do not mark a test as passed until it has been run.
