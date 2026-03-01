"""
output_writer.py
Saves enriched leads to a CSV file. Clean, importable into any CRM or Google Sheets.
"""

import csv
import os
from datetime import datetime


FIELDS = [
    "company_name",
    "what_they_do",
    "industry",
    "estimated_size",
    "decision_maker_name",
    "decision_maker_title",
    "email",
    "email_confidence",
    "phone",
    "website",
    "location",
    "linkedin",
    "instagram",
    "twitter",
    "pain_points",
    "why_good_lead",
    "personalized_icebreaker",
    "google_maps_url",
    "rating",
    "review_count",
    "scraped_emails",
]


def save_to_csv(leads: list[dict], output_dir: str = "output") -> str:
    """
    Saves a list of enriched lead dicts to a timestamped CSV file.
    Returns the file path.
    """
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(output_dir, f"leads_{timestamp}.csv")

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        for lead in leads:
            writer.writerow(lead)

    print(f"\n✅ Saved {len(leads)} leads to: {filepath}")
    return filepath
