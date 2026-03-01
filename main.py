"""
main.py — Lead Gen Agent Orchestrator

Usage:
    python main.py

This is your core agent. It:
1. Takes a niche + location as input
2. Finds businesses via Google Maps
3. Scrapes each website
4. Enriches with Gemini AI
5. Finds emails via Hunter.io
6. Saves everything to CSV

To run: python main.py
"""

import time
from google_maps_finder import find_local_businesses
from website_scraper import scrape_website
from gemini_enricher import enrich_lead
from email_finder import find_email_hunter, guess_email_patterns
from output_writer import save_to_csv
import argparse


def run_agent(niche: str, location: str, max_leads: int = 20):
    """
    Main agent pipeline.
    
    Args:
        niche: what type of businesses to find (e.g. "e-commerce clothing brand")
        location: city or region (e.g. "Mumbai" or "London UK")
        max_leads: how many leads to generate
    
    Example:
        run_agent("e-commerce clothing brand", "Mumbai", max_leads=15)
        run_agent("fitness studio", "Bangalore", max_leads=20)
        run_agent("SaaS startup", "Delhi", max_leads=10)
    """

    print(f"\n{'='*60}")
    print(f"🚀 LEAD GEN AGENT STARTING")
    print(f"   Niche: {niche}")
    print(f"   Location: {location}")
    print(f"   Target leads: {max_leads}")
    print(f"{'='*60}\n")

    # ── STEP 1: Find businesses ──────────────────────────────────
    businesses = find_local_businesses(niche, location, max_results=max_leads)

    if not businesses:
        print("❌ No businesses found. Try a different niche or location.")
        return

    enriched_leads = []

    for i, biz in enumerate(businesses, 1):
        print(f"\n[{i}/{len(businesses)}] Processing: {biz['name']}")

        lead = {
            # base info from Google Maps
            "company_name": biz["name"],
            "phone": biz["phone"],
            "website": biz["website"],
            "location": biz["address"],
            "google_maps_url": biz["google_maps_url"],
            "rating": biz["rating"],
            "review_count": biz["review_count"],
        }

        # ── STEP 2: Scrape website ──────────────────────────────
        if biz["website"]:
            print(f"   🌐 Scraping website...")
            scraped = scrape_website(biz["website"])
            lead["scraped_emails"] = ", ".join(scraped["emails_found"])
            lead["linkedin"] = scraped["social_links"].get("linkedin", "")
            lead["instagram"] = scraped["social_links"].get("instagram", "")
            lead["twitter"] = scraped["social_links"].get("twitter", "")

            # ── STEP 3: Enrich with Gemini ──────────────────────
            print(f"   🤖 Enriching with Gemini...")
            enrichment = enrich_lead(
                business_name=biz["name"],
                location=biz["address"],
                website_text=scraped["raw_text"]
            )

            if "error" not in enrichment:
                lead.update({
                    "what_they_do": enrichment.get("what_they_do"),
                    "industry": enrichment.get("industry"),
                    "estimated_size": enrichment.get("estimated_size"),
                    "decision_maker_name": enrichment.get("decision_maker_name"),
                    "decision_maker_title": enrichment.get("decision_maker_title"),
                    "pain_points": enrichment.get("pain_points"),
                    "why_good_lead": enrichment.get("why_good_lead"),
                    "personalized_icebreaker": enrichment.get("personalized_icebreaker"),
                })

            # ── STEP 4: Find email ──────────────────────────────
            print(f"   📧 Finding email...")
            dm_name = enrichment.get("decision_maker_name") if "error" not in enrichment else None
            first, last = None, None
            if dm_name and len(dm_name.split()) >= 2:
                parts = dm_name.split()
                first, last = parts[0], parts[-1]

            domain = biz["website"].replace("https://", "").replace("http://", "").split("/")[0]
            email_result = find_email_hunter(domain, first, last)

            if email_result.get("error") == "Hunter Limit Reached":
                print(f"   ⚠️  Hunter.io limit reached. Falling back to pattern guesses.")

            if email_result.get("email"):
                lead["email"] = email_result["email"]
                lead["email_confidence"] = email_result["confidence"]
                print(f"   ✅ Email found: {lead['email']} (confidence: {lead['email_confidence']}%)")
            else:
                # fallback to scraped emails or pattern guesses
                if scraped["emails_found"]:
                    lead["email"] = scraped["emails_found"][0]
                    lead["email_confidence"] = "scraped"
                elif first and last:
                    guesses = guess_email_patterns(domain, first, last)
                    lead["email"] = " | ".join(guesses[:3])  # top 3 guesses
                    lead["email_confidence"] = "pattern_guess"
                    print(f"   ⚠️  Email guessed (needs verification): {guesses[0]}")

        else:
            print(f"   ⚠️  No website found, skipping enrichment")
            lead["email"] = ""

        enriched_leads.append(lead)
        print(f"   ✅ Done: {lead.get('company_name')} — {lead.get('email', 'no email')}")

        # rate limiting: be kind to APIs
        time.sleep(2)

    # ── STEP 5: Save to CSV ──────────────────────────────────────
    save_to_csv(enriched_leads)

    # quick summary
    with_email = sum(1 for l in enriched_leads if l.get("email"))
    print(f"\n{'='*60}")
    print(f"📊 SUMMARY")
    print(f"   Total leads: {len(enriched_leads)}")
    print(f"   With email: {with_email}")
    print(f"   Without email: {len(enriched_leads) - with_email}")
    print(f"{'='*60}\n")

    return enriched_leads


# ── RUN ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lead Gen Agent")
    parser.add_argument("--niche", type=str, required=True, help="Target niche (e.g., 'digital marketing agency')")
    parser.add_argument("--location", type=str, required=True, help="Target location (e.g., 'Mumbai')")
    parser.add_argument("--leads", type=int, default=15, help="Number of leads to generate")
    
    args = parser.parse_args()

    run_agent(
        niche=args.niche,
        location=args.location,
        max_leads=args.leads,
    )

