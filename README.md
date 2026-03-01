# 🚀 Lead Gen Agent

A configurable AI-powered lead generation agent. You give it a niche + location, it returns enriched leads with decision maker contact info and personalized icebreakers — ready to hand off to agency clients.

---

## What It Does

1. **Finds businesses** matching a niche + location via Google Maps
2. **Scrapes their website** for contact info, social links, emails
3. **Enriches with Gemini AI** — extracts decision maker info, pain points, and writes a personalized icebreaker for cold outreach
4. **Finds professional emails** via Hunter.io (with pattern-guess fallback)
5. **Outputs a clean CSV** ready to import into any CRM or Google Sheet

---

## Setup (15 minutes)

### 1. Install dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Get your free API keys

| Service | Where to get it | Free limit |
|---|---|---|
| Gemini | https://aistudio.google.com | Very generous, ~1500 req/day |
| Google Maps | https://console.cloud.google.com | $200 free credit/month |
| Hunter.io | https://hunter.io | 25 searches/month |

### 3. Add keys to config.py
```python
GEMINI_API_KEY = "your_key"
HUNTER_API_KEY = "your_key"
GOOGLE_MAPS_API_KEY = "your_key"
```

### 4. Run it
```bash
# Example: Find 20 e-commerce brands in Mumbai
python main.py --niche "e-commerce brand" --location "Mumbai" --leads 20
```

Run `python main.py -h` to see all available command-line options.

---

## Output

A CSV file in the `/output` folder with these columns:

- Company name, website, phone, location, Google Maps link
- What they do, industry, estimated size
- Decision maker name + title
- Email + confidence score
- LinkedIn, Instagram, Twitter links
- Pain points (what an agency could help them with)
- Why they're a good lead
- **Personalized icebreaker** (AI-written, specific to their business)

---

## How to Use This as a Business

**For each agency client:**
1. Ask them: who is your ideal customer? What niche + location?
2. Run the agent using the CLI: `python main.py --niche "NICHE" --location "LOCATION" --leads 50`
4. QA the output (remove leads with no email, fix obvious errors)
5. Deliver the CSV to your client

**Charge:** ₹3,000–8,000/month per client for weekly lead batches.

---

## Roadmap

- [x] Phase 1 (now): Google Maps + Gemini enrichment ✅
- [ ] Phase 2: Google Search scraper for B2B leads without physical location
- [ ] Phase 3: LinkedIn scraping (via search results, not direct)
- [ ] Phase 4: Instagram leads via `instaloader`
- [ ] Phase 5: Simple CLI Menu & Duplicate Detection
- [ ] Phase 6: Google Sheets Auto-Upload & Notification Webhooks

---

## AI Prompt Context
This project was initially generated with an AI using the following prompt context. It serves as an architectural blueprint for future AI engineers reading the codebase:

> "You are an expert Python developer helping me build and improve a **lead generation agent** — a system that automatically finds business leads for agency clients. The agent takes a **niche** (type of business) and **location** as input, then automatically:
> 1. Finds matching businesses via Google Maps API
> 2. Scrapes each business's website for contact info, emails, social links
> 3. Sends the scraped content to **Gemini 1.5 Flash** (free LLM) for AI enrichment
> 4. Extracts: decision maker name/title, what the company does, pain points, why they're a good lead, and a **personalized cold email icebreaker**
> 5. Finds professional emails via Hunter.io API (with pattern-guess fallback)
> 6. Outputs a clean CSV with all fields"
