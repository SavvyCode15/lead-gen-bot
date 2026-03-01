"""
google_maps_finder.py
Finds local businesses using Google Maps API (free tier: 40k requests/month).
Returns a list of businesses with name, website, phone, address.
"""

import googlemaps
from config import GOOGLE_MAPS_API_KEY

gmaps = googlemaps.Client(key=GOOGLE_MAPS_API_KEY)


def find_local_businesses(niche: str, location: str, max_results: int = 20) -> list[dict]:
    """
    Search Google Maps for businesses matching niche + location.
    
    Example:
        find_local_businesses("e-commerce brand", "Mumbai", max_results=20)
    """
    query = f"{niche} in {location}"
    results = []
    next_page_token = None

    print(f"🔍 Searching Google Maps: '{query}'")

    while len(results) < max_results:
        try:
            if next_page_token:
                import time
                time.sleep(2)  # required delay for next page token
                response = gmaps.places(query, page_token=next_page_token)
            else:
                response = gmaps.places(query)

            places = response.get("results", [])

            for place in places:
                if len(results) >= max_results:
                    break

                try:
                    place_id = place.get("place_id")
                    details = gmaps.place(place_id, fields=[
                        "name", "formatted_address", "website",
                        "formatted_phone_number", "url", "rating", "user_ratings_total"
                    ]).get("result", {})

                    business = {
                        "name": details.get("name", ""),
                        "address": details.get("formatted_address", ""),
                        "website": details.get("website", ""),
                        "phone": details.get("formatted_phone_number", ""),
                        "google_maps_url": details.get("url", ""),
                        "rating": details.get("rating", ""),
                        "review_count": details.get("user_ratings_total", ""),
                    }
                    results.append(business)
                    print(f"  ✅ Found: {business['name']} — {business['website'] or 'no website'}")
                except Exception as place_err:
                    print(f"  ⚠️  Error fetching details for place: {place_err}")


            next_page_token = response.get("next_page_token")
            if not next_page_token:
                break

        except Exception as e:
            print(f"  ❌ Error: {e}")
            break

    print(f"\n📋 Total businesses found: {len(results)}")
    return results
