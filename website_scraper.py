"""
website_scraper.py
Scrapes a business website for contact info and text to feed into Gemini.
"""

import requests
from bs4 import BeautifulSoup
import time


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def scrape_website(url: str, timeout: int = 8) -> dict:
    """
    Scrapes homepage + /contact page of a website.
    Returns a dict with raw_text, emails_found, phone_numbers, social_links.
    """
    result = {
        "url": url,
        "raw_text": "",
        "emails_found": [],
        "phone_numbers": [],
        "social_links": {},
        "scrape_status": "",
        "error": None,
    }

    if not url.startswith("http"):
        url = "https://" + url

    pages_to_try = [url, url.rstrip("/") + "/contact", url.rstrip("/") + "/about"]

    combined_text = ""
    combined_soup = None

    for page_url in pages_to_try:
        try:
            resp = requests.get(page_url, headers=HEADERS, timeout=timeout)
            if resp.status_code != 200:
                continue
            soup = BeautifulSoup(resp.text, "html.parser")

            # grab visible text (skip scripts/styles)
            for tag in soup(["script", "style", "noscript"]):
                tag.decompose()
            page_text = soup.get_text(separator=" ", strip=True)
            combined_text += f"\n\n--- PAGE: {page_url} ---\n{page_text[:3000]}"

            if combined_soup is None:
                combined_soup = soup

            time.sleep(1)  # be polite, avoid getting blocked

        except Exception as e:
            continue

    if not combined_text:
        result["scrape_status"] = "blocked"
    else:
        result["scrape_status"] = "success"

    result["raw_text"] = combined_text[:8000]  # cap at 8k chars for Gemini

    # extract emails from raw text using simple pattern
    import re
    emails = re.findall(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", combined_text)
    # filter out common junk
    result["emails_found"] = list(set([
        e for e in emails
        if not any(skip in e.lower() for skip in ["example", "sentry", "wix", "wordpress", "png", "jpg"])
    ]))

    # extract social links
    if combined_soup:
        for a in combined_soup.find_all("a", href=True):
            href = a["href"]
            if "linkedin.com" in href:
                result["social_links"]["linkedin"] = href
            elif "instagram.com" in href:
                result["social_links"]["instagram"] = href
            elif "twitter.com" in href or "x.com" in href:
                result["social_links"]["twitter"] = href
            elif "facebook.com" in href:
                result["social_links"]["facebook"] = href

    return result
