"""
gemini_enricher.py
Uses Gemini Flash (free) to extract structured lead data from scraped website text.
"""

import google.generativeai as genai
import json
import re
from config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")  # free tier


EXTRACTION_PROMPT = """
You are a lead generation assistant. Analyze the following website content and extract structured information.

Website content:
{website_text}

Business context provided by user:
- Business name: {business_name}
- Location: {location}

Extract and return ONLY a valid JSON object with these fields (no markdown, no explanation):
{{
  "company_name": "...",
  "what_they_do": "one sentence description of their core service",
  "industry": "...",
  "estimated_size": "solo / small (2-10) / medium (10-50) / large (50+)",
  "decision_maker_name": "name if found on site, else null",
  "decision_maker_title": "title if found, else null",
  "location": "...",
  "pain_points": "1-2 likely pain points this business has that an agency could solve",
  "why_good_lead": "1 sentence on why an agency should reach out to them",
  "personalized_icebreaker": "A genuine, specific opening line for a cold email based on something real about their business. Max 2 sentences. Do NOT use generic lines like 'I came across your website'."
}}

If you cannot confidently determine a field, use null. Be specific and honest.
"""


def enrich_lead(business_name: str, location: str, website_text: str) -> dict:
    """
    Sends scraped website text to Gemini and returns structured lead data.
    """
    prompt = EXTRACTION_PROMPT.format(
        website_text=website_text[:6000],
        business_name=business_name,
        location=location,
    )

    try:
        response = model.generate_content(prompt)
        raw = response.text.strip()

        # extract json from markdown
        match = re.search(r'\{.*\}', raw, re.DOTALL)
        if match:
            raw = match.group(0)

        data = json.loads(raw)
        return data

    except json.JSONDecodeError:
        return {"error": "Gemini returned non-JSON", "raw": response.text[:500]}
    except Exception as e:
        return {"error": str(e)}
