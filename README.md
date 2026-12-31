# Vibe Search

AI shopping agent that turns a Pinterest image and your style notes into matching secondhand finds on eBay.

> **Status:** In progress (started December 2026). Listing ingestion works; vibe search, style notes, and the user study are being built. See the [roadmap](#roadmap).

---

## The problem

Secondhand fashion is huge, but searching it is painful. Keyword search can't capture a *vibe*: "relaxed 90s wide-leg, faded wash, not too cropped" doesn't fit in a search bar. People save inspiration on Pinterest and then scroll for hours on resale sites trying to find something close.

## What it does

1. **Vibe search:** upload an inspiration image (e.g. from Pinterest) and get the closest secondhand listings by visual style, not keywords.
2. **Style notes:** save items with notes like *"love the color, too cropped."* An LLM turns notes into structured preferences (fit, length, color, budget, dislikes) that re-rank future results.
3. **Why it matched:** each result gets a one-line explanation, e.g. *"Same wide-leg silhouette, under your $60 budget."*

## How it works

```
Inspiration image ──► CLIP image embedding ──┐
                                             ├──► pgvector similarity search ──► re-rank with style preferences ──► top 10 matches
eBay listings ──► listing image embeddings ──┘                                        ▲
                                                                                      │
Saved items + notes ──► LLM ──► structured preferences (fit, color, budget, dislikes) ┘
```

| Part | Tool |
| --- | --- |
| Listings | eBay Browse API (official, read-only) |
| Image understanding | CLIP-style embedding model |
| Storage + search | PostgreSQL + pgvector |
| Notes → preferences | LLM API |
| App | Streamlit |

## Evaluation (planned)

A 15-person user study comparing three versions on the same inspiration images:

- **Keyword search** (baseline)
- **Image-only** matching
- **Image + style notes**

Each result is rated "fits my vibe" or not. Metrics: precision@10 and how often each version produced the person's favorite result. Results will be posted here.

## Getting started

**Requirements:** Python 3.10+, an [eBay Developer](https://developer.ebay.com/) account with Production keys (OAuth enabled).

```bash
git clone https://github.com/dev-anj/vibe-search.git
cd vibe-search
python3 -m venv venv
source venv/bin/activate
python -m pip install requests python-dotenv
```

Create a `.env` file in the project folder (never commit it):

```
EBAY_APP_ID=your_production_app_id
EBAY_CERT_ID=your_production_cert_id
```

Pull listings:

```bash
python fetch_listings.py
```

This saves secondhand listings (title, price, condition, image, link) to `listings.csv`.

## Project structure

```
vibe-search/
├── fetch_listings.py   # Pulls secondhand listings from the eBay Browse API
├── .env                # Your API keys (git-ignored)
├── .gitignore
└── README.md
```

## Roadmap

- [x] eBay API access and listing ingestion
- [ ] Embed inspiration images and listing images; sanity-check matches
- [ ] PostgreSQL + pgvector listings database (~5,000 listings) with daily refresh
- [ ] Vibe search: image in → top 10 matches, with size and price filters
- [ ] Saved items + LLM-parsed style notes that re-rank results
- [ ] "Why it matched" explanations
- [ ] 15-user study vs. keyword baseline
- [ ] Deployed demo + demo video
- [ ] v2: browser extension to save items while browsing

## Data and terms

Listings come only from the official eBay Browse API and are used in line with eBay's API terms. This project does not scrape other marketplaces or store eBay users' personal data.

## Author

**Anjali Dev**: UC Santa Barbara, B.S. Computer Science, minor in Statistical Science (2027) · [LinkedIn](https://www.linkedin.com/in/anjalidev/)