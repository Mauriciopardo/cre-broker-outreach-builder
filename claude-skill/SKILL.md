---
name: crexi-broker-outreach
description: Use when Mauricio is on a brokerage website's listings page in Chrome and asks for Crexi outreach: read the listing grid, write one Dennehy-style email per broker, save as drafts with no recipients.
---

# Crexi broker outreach from a brokerage website

Mauricio works in business development at Crexi. He opens a real brokerage's listings page (a portfolio grid) in Chrome and asks Claude in the side panel to draft outreach. The output is one email draft per listing broker, built only from facts shown on the page, saved as drafts with no recipients in his Crexi work mailbox. He adds the recipients and sends them himself.

This is the live version of his portfolio repo `cre-broker-outreach-builder`. It runs in the side panel, so it uses no API credits. Use the same structure: group by property type and state, then write one email per broker.

## Hard rules

- **Page facts only.** Use only what the page shows. Never invent or estimate a price, size, days on market, status or anything about the listing. If a fact is missing, leave it out of the email.
- **Read only.** Don't log in to the brokerage site, submit forms, click contact or inquiry buttons, solve CAPTCHAs, or get around a block. If the grid needs a login or is blocked, stop and tell him.
- **Stay on the page he points to.** Read the open page plus its own pagination or "load more" for the same results. Don't crawl the rest of the site. Open individual listing pages only when a card lacks the broker name or key facts, up to about 15; ask before opening more. If there are more than about 50 listings, ask which property type or state to do first.
- **No recipients, no sending.** Never put an address in To, Cc or Bcc, even when the broker's email is on the page. Never send. Drafts only.
- **Right mailbox.** Drafts go in his Crexi work mailbox, never a personal account.
- **Real data stays out of GitHub.** Never commit real broker or listing data to the public repo. If he wants a CSV of what was extracted, give it to him as a file in the chat.
- **No made-up Crexi claims.** Don't state Crexi pricing, user numbers, traffic or results unless Mauricio gave them in the conversation.

## Steps

1. **Read the grid.** Use the page-reading tools on the tab he's on (page text plus the accessibility tree), scrolling or clicking "load more" until all cards in the current results are loaded.
2. **Extract per listing:** broker name(s), brokerage, broker email and phone if shown, listing title or address, city, state, property type, sale or lease, price (or "unpriced" / "call for pricing"), size (SF, acres or units), days on market or date listed, and the listing URL.
3. **Group by broker.** One draft per broker, covering all their listings in the batch. For co-listed properties, draft to the first-named broker and note the co-broker in the summary. Segment brokers by property type and state.
4. **Show a short table:** broker · brokerage · listings · the listing used as the hook · email shown on page (yes/no). If there are more than 15 brokers, ask once before drafting. Otherwise go straight to drafting.
5. **Write one email per broker** following the rules below.
6. **Save the drafts in his Crexi work mailbox.** Never in a personal account.
   - Open the work mailbox's web app in a new tab (Gmail or Outlook on the web), so the brokerage page stays open. Before writing anything, check that the account shown is his Crexi work address. If it isn't signed in on this Chrome, stop and ask him to sign in himself. Never type a password.
   - For each email: click Compose or New mail, leave To, Cc and Bcc empty, fill in the subject and body, then close the compose window so it saves to Drafts. At the end, open Drafts once and check the count.
   - If an email connector is linked to the work account, its create-draft tool (subject and plain-text body only, no recipients) is the faster route.
7. **Report back:** how many drafts were created and where, the table from step 4 with any broker emails shown on the page (so he can copy them into To), and any listings skipped and why.

## Email rules (built on Dennehy's principles)

- **Subject:** 2 to 5 words, lowercase, about their property, for example `1200 commerce st` or `your plano flex building`. No "quick question", no exclamation marks.
- **Length:** 60 to 110 words, not counting the signature. Plain text, no links, no attachments, no brochure.
- **Opening line:** the specific facts of their listing from the page. No compliments, no "hope this finds you well".
- **One problem,** framed as something brokers with that kind of listing often run into, not a verdict on their listing. Example for a long time on market: the right buyers haven't seen it yet, or they have and price is the gap. Never say their listing is struggling.
- **One line on who he is:** that he's with Crexi, the commercial real estate marketplace. No feature list.
- **Push away and give an easy no:** say plainly when he probably isn't useful to them, and end with something like "If not, just reply no and I won't follow up."
- **Close with one short question** that's easy to answer. Never "would you be interested".
- **Banned phrases:** "hope this finds you well", "just reaching out", "touching base", "following up", "I'd love to", "would you be interested", "quick question".
- **Vary the wording** between brokers. The structure can repeat, but don't paste the same sentences into 20 drafts.
- **Signature:** if the compose window adds his work signature automatically, keep it and don't type another. Otherwise end with his name, Crexi, and his work phone and email. U.S. commercial email (CAN-SPAM) should include a physical postal address; if the signature has none, mention it once in the step 7 report.
- English for U.S. brokers.

### Example (made-up listing, for shape only)

Subject: 1200 commerce st

Hi Dana,

Saw 1200 Commerce St on your site: 18,400 SF of flex in Plano, listed at $3.1M and up since August.

When a flex building sits past 90 days, brokers usually tell me one of two things: the right buyers haven't seen it, or they have and price is the gap. You'd know which better than I would.

I'm with Crexi. If it's the first, that's the problem we work on. If it's the second, I'm probably not much use to you, so just reply no and I won't follow up.

Which is it?

David Pardo
Crexi

## Before saving the drafts

- Every fact in each email appears on the page.
- No recipients in any draft.
- Drafts are in the Crexi work mailbox, not a personal account.
- Each email leads with their listing and a problem, not a pitch.
- Each email gives an easy no and ends with one question.
- None of the banned phrases appear.
