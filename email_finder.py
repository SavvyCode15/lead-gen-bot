"""
email_finder.py
Finds professional emails using Hunter.io free tier (25 searches/month).
Also tries common email patterns as a fallback.
"""

import requests
from config import HUNTER_API_KEY


def find_email_hunter(domain: str, first_name: str = None, last_name: str = None) -> dict:
    """
    Uses Hunter.io to find email for a domain + optional name.
    Returns: {"email": ..., "confidence": ..., "source": "hunter"}
    """
    if not domain:
        return {"email": None, "confidence": 0, "source": None}

    # clean the domain
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]

    # if we have a name, use Email Finder endpoint
    if first_name and last_name:
        url = "https://api.hunter.io/v2/email-finder"
        params = {
            "domain": domain,
            "first_name": first_name,
            "last_name": last_name,
            "api_key": HUNTER_API_KEY,
        }
    else:
        # otherwise use Domain Search to get any email from the domain
        url = "https://api.hunter.io/v2/domain-search"
        params = {
            "domain": domain,
            "api_key": HUNTER_API_KEY,
            "limit": 5,
        }

    try:
        resp = requests.get(url, params=params, timeout=8)
        
        if resp.status_code in (401, 403, 429):
            return {"email": None, "confidence": 0, "source": "hunter", "error": "Hunter Limit Reached"}
            
        data = resp.json().get("data", {})

        if first_name and last_name:
            email = data.get("email")
            confidence = data.get("score", 0)
        else:
            emails = data.get("emails", [])
            # prefer emails with decision maker titles
            priority_titles = ["ceo", "founder", "owner", "director", "head", "manager"]
            email = None
            confidence = 0
            for e in emails:
                title = (e.get("position") or "").lower()
                if any(t in title for t in priority_titles):
                    email = e.get("value")
                    confidence = e.get("confidence", 0)
                    break
            # fallback to first email if no decision maker found
            if not email and emails:
                email = emails[0].get("value")
                confidence = emails[0].get("confidence", 0)

        return {"email": email, "confidence": confidence, "source": "hunter"}

    except Exception as e:
        return {"email": None, "confidence": 0, "source": None, "error": str(e)}


def guess_email_patterns(domain: str, first_name: str, last_name: str) -> list[str]:
    """
    Generates common email pattern guesses when Hunter.io quota is exhausted.
    You can verify these with a free tool like Zerobounce or NeverBounce later.
    """
    if not domain or not first_name or not last_name:
        return []

    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    f = first_name.lower()
    l = last_name.lower()

    return [
        f"{f}@{domain}",
        f"{f}.{l}@{domain}",
        f"{f}{l}@{domain}",
        f"{f[0]}{l}@{domain}",
        f"hello@{domain}",
        f"info@{domain}",
        f"contact@{domain}",
    ]
