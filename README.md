# CRE Broker Outreach Builder

> Turns a spreadsheet of commercial real estate listings into personalized first-touch emails for every listing broker, grouped by property type and state, in under a minute.

▶ **[60-second demo](LOOM_LINK)** · 🌐 **[Live app](APP_LINK)**

![screenshot](docs/screenshot.png)

## The sales problem
In CRE marketplaces, business development reps prospect brokers who already have listings live. The best opener mentions the broker's own property, but researching each broker's listings and writing a custom email takes 5 to 10 minutes per broker. So reps either send generic templates that get ignored, or they personalize a handful and run out of day.

## What it does
- Upload a CSV of listings (or use the built-in fictional sample of 30 listings from 11 brokers)
- Groups brokers into segments by property type and state, for example "Industrial · TX, 3 brokers", so you can work one territory and asset class at a time
- Writes one short email per broker that names their actual listings, ties a detail (like days on market or size) to a likely pain, and ends with a low-friction ask
- Download the whole segment's emails as a CSV, ready to load into a sequencing tool

## Why I built it
As a Business Development Executive at a commercial real estate marketplace, my job was to win listing brokers. The replies came when I opened with their own property ("your 62,000 sq ft cross-dock near the Port of Houston has been up 41 days...") instead of a pitch. This tool does that research-to-first-draft step for a whole territory at once, so a rep spends their time on calls and follow-ups instead of copy-paste.

## How it works
1. pandas reads the listings and groups them by property type and state
2. For the segment you pick, the app sends each broker's listings (title, city, price, size, days on market) to the Claude API with a cold-email playbook: specific opener, one pain, one-sentence offer, one question, 70 to 120 words
3. Claude returns structured data (one subject and body per broker), which the app shows as email cards and exports to CSV

```
listings.csv → group by type + state → pick a segment → Claude writes 1 email per broker → review → download CSV
```

## Tech
Python · Streamlit · pandas · Claude API (structured outputs)

## Run it yourself
1. Clone the repo
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your Anthropic API key
4. `streamlit run app.py`

To use your own data, upload a CSV with these columns: `broker_name, broker_email, brokerage, property_type, state, city, listing_title, asking_price_usd, size_sqft, days_on_market`.

All data in this repo is fictional. Broker names, firms, emails and listings are made up.

## What I learned
- Personalization at scale only works if the input data is specific. Days on market and size gave better hooks than price alone.
- Segmenting by asset class and state first makes the emails sound like they come from someone who knows that market, not a mass blast.
- Asking the model for structured output (one object per broker) made the results reliable enough to export straight into a CSV.

## Next steps
- v2: push each broker and email into HubSpot as a contact plus a draft email or task
- v3: a 3-touch follow-up sequence per broker, and A/B subject lines
