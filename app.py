"""
CRE Broker Outreach Builder (v1)

Upload a CSV of commercial real estate listings. The app groups the listing
brokers by property type and state, then uses Claude to write one short,
personalized outreach email per broker that references their actual listings.

All sample data in this repo is fictional.
"""

from pathlib import Path

import anthropic
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

load_dotenv()  # reads ANTHROPIC_API_KEY from the .env file

MODEL = "claude-opus-5-5"
SAMPLE_FILE = Path(__file__).parent / "sample_data" / "sample_listings.csv"
REQUIRED_COLUMNS = [
    "broker_name",
    "broker_email",
    "brokerage",
    "property_type",
    "state",
    "city",
    "listing_title",
    "asking_price_usd",
    "size_sqft",
    "days_on_market",
]

DEFAULT_OFFER = (
    "ListingLift is a commercial real estate marketplace that puts a broker's "
    "listings in front of thousands of active, pre-qualified investors and "
    "sends them buyer leads for free, with a paid upgrade for featured placement."
)

SYSTEM_PROMPT = """You are an expert SDR who writes cold emails to commercial real estate brokers.

Write one email per broker. Rules:
- Open with something specific about the broker's own listings: name a property, its city, \
or a detail such as size, price or days on market. Never open with "I hope this email finds you well".
- Connect one listing detail to a pain the broker likely has (for example: a listing that has sat \
for 90+ days needs more buyer exposure; a large warehouse needs institutional buyers).
- Explain the sender's offer in one sentence, in plain words.
- End with one low-friction question that invites a reply (for example, a 15-minute call this week).
- 70 to 120 words in the body. Friendly, direct, no hype, no exclamation marks, no emojis.
- Subject line under 8 words, lowercase is fine, and it must mention a listing or city.
- Sign off with the sender's name and company only.
- Only use facts that appear in the listing data. Do not invent numbers or tenants."""


class BrokerEmail(BaseModel):
    broker_email: str = Field(description="The broker's email address, copied exactly from the data")
    subject: str
    body: str = Field(description="The full email body, including greeting and sign-off")


class EmailBatch(BaseModel):
    emails: list[BrokerEmail]


# ---------------------------------------------------------------------------
# Data helpers
# ---------------------------------------------------------------------------


def load_listings(uploaded_file) -> pd.DataFrame:
    """Read the uploaded CSV (or the sample file) and check the columns."""
    source = uploaded_file if uploaded_file is not None else SAMPLE_FILE
    df = pd.read_csv(source)
    df.columns = [c.strip().lower() for c in df.columns]
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Your CSV is missing these columns: {', '.join(missing)}")
    df["property_type"] = df["property_type"].astype(str).str.strip().str.title()
    df["state"] = df["state"].astype(str).str.strip().str.upper()
    return df


def build_groups(df: pd.DataFrame) -> pd.DataFrame:
    """One row per (property type, state) with broker and listing counts."""
    groups = (
        df.groupby(["property_type", "state"])
        .agg(brokers=("broker_email", "nunique"), listings=("listing_title", "count"))
        .reset_index()
        .sort_values(["brokers", "listings"], ascending=False)
    )
    groups["label"] = (
        groups["property_type"] + " · " + groups["state"]
        + " (" + groups["brokers"].astype(str) + " brokers, "
        + groups["listings"].astype(str) + " listings)"
    )
    return groups


def describe_brokers(group_df: pd.DataFrame) -> str:
    """Turn the listings of one group into plain text that Claude can read."""
    lines = []
    for (name, email, firm), rows in group_df.groupby(["broker_name", "broker_email", "brokerage"]):
        lines.append(f"Broker: {name} <{email}>, {firm}")
        for _, r in rows.iterrows():
            lines.append(
                f"  - {r['listing_title']} in {r['city']}, {r['state']}: "
                f"${int(r['asking_price_usd']):,}, {int(r['size_sqft']):,} sq ft, "
                f"{int(r['days_on_market'])} days on market"
            )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Claude
# ---------------------------------------------------------------------------


def write_emails(group_df: pd.DataFrame, sender_name: str, sender_company: str, offer: str) -> list[BrokerEmail]:
    """Ask Claude for one personalized email per broker in this group."""
    client = anthropic.Anthropic()  # uses ANTHROPIC_API_KEY from the environment
    property_type = group_df["property_type"].iloc[0]
    state = group_df["state"].iloc[0]

    user_message = (
        f"Sender: {sender_name}, {sender_company}\n"
        f"What the sender offers: {offer}\n\n"
        f"Segment: {property_type} brokers in {state}\n\n"
        f"Brokers and their listings:\n{describe_brokers(group_df)}\n\n"
        "Write one email for each broker above."
    )

    response = client.beta.messages.parse(
        model=MODEL,
        max_tokens=8000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
        output_format=EmailBatch,
        output_config={"effort": "low"},  # short writing task: keep it fast and cheap
        # If Claude declines a request for safety reasons, retry on a fallback model.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )

    if response.stop_reason == "refusal" or response.parsed_output is None:
        raise RuntimeError(f"Claude did not return emails (stop reason: {response.stop_reason}).")
    return response.parsed_output.emails


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------

st.set_page_config(page_title="CRE Broker Outreach Builder", page_icon="🏢", layout="wide")
st.title("🏢 CRE Broker Outreach Builder")
st.caption("Upload listings, pick a segment, and get a personalized first-touch email for every broker in it.")

with st.sidebar:
    st.header("1. Your details")
    sender_name = st.text_input("Your name", value="Mauricio Pardo")
    sender_company = st.text_input("Your company", value="ListingLift")
    offer = st.text_area("What you offer (one or two sentences)", value=DEFAULT_OFFER, height=150)
    st.divider()
    st.caption("All sample data is fictional. Emails are drafts: review before sending.")

st.subheader("2. Listings")
uploaded = st.file_uploader("Upload a listings CSV, or leave empty to use the built-in sample", type="csv")

try:
    listings = load_listings(uploaded)
except ValueError as e:
    st.error(str(e))
    st.info(f"Required columns: {', '.join(REQUIRED_COLUMNS)}")
    st.stop()

source_label = uploaded.name if uploaded is not None else "built-in sample (fictional)"
c1, c2, c3 = st.columns(3)
c1.metric("Listings", len(listings))
c2.metric("Brokers", listings["broker_email"].nunique())
c3.metric("Segments", listings.groupby(["property_type", "state"]).ngroups)
st.caption(f"Source: {source_label}")

with st.expander("See all listings"):
    st.dataframe(listings, width="stretch", hide_index=True)

st.subheader("3. Pick a segment")
groups = build_groups(listings)
choice = st.selectbox("Property type · State", groups["label"].tolist())
selected = groups[groups["label"] == choice].iloc[0]
group_df = listings[
    (listings["property_type"] == selected["property_type"]) & (listings["state"] == selected["state"])
]
st.dataframe(
    group_df[["broker_name", "brokerage", "city", "listing_title", "asking_price_usd", "days_on_market"]],
    width="stretch",
    hide_index=True,
)

st.subheader("4. Write the emails")
segment_key = f"{selected['property_type']}|{selected['state']}"
if "emails" not in st.session_state:
    st.session_state.emails = {}

if st.button(f"✍️ Write {int(selected['brokers'])} emails", type="primary"):
    with st.spinner("Claude is reading the listings and writing..."):
        try:
            st.session_state.emails[segment_key] = write_emails(group_df, sender_name, sender_company, offer)
        except anthropic.AuthenticationError:
            st.error("Your API key was rejected. Check ANTHROPIC_API_KEY in your .env file.")
        except anthropic.RateLimitError:
            st.error("Too many requests right now. Wait a minute and try again.")
        except anthropic.APIConnectionError:
            st.error("Could not reach the Claude API. Check your internet connection.")
        except anthropic.APIStatusError as e:
            st.error(f"Claude API error ({e.status_code}): {e.message}")
        except RuntimeError as e:
            st.error(str(e))

emails = st.session_state.emails.get(segment_key)
if emails:
    brokers = group_df.drop_duplicates("broker_email").set_index("broker_email")
    rows = []
    for email in emails:
        broker = brokers.loc[email.broker_email] if email.broker_email in brokers.index else None
        name = broker["broker_name"] if broker is not None else email.broker_email
        firm = broker["brokerage"] if broker is not None else ""
        with st.container(border=True):
            st.markdown(f"**To:** {name} · {firm} · `{email.broker_email}`")
            st.markdown(f"**Subject:** {email.subject}")
            st.text(email.body)
        rows.append({
            "segment": f"{selected['property_type']} · {selected['state']}",
            "broker_name": name,
            "brokerage": firm,
            "broker_email": email.broker_email,
            "subject": email.subject,
            "body": email.body,
        })

    csv_bytes = pd.DataFrame(rows).to_csv(index=False).encode("utf-8")
    file_name = f"emails_{selected['property_type']}_{selected['state']}.csv".lower().replace(" ", "_")
    st.download_button("⬇️ Download these emails as CSV", csv_bytes, file_name=file_name, mime="text/csv")
