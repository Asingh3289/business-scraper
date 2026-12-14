import os
import streamlit as st

from dotenv import load_dotenv
from apify_client import ApifyClient

# Load local environment variables
load_dotenv()

# Read API token from local environment or Streamlit Cloud
def get_api_token():
    token = os.getenv("APIFY_API_TOKEN")

    if not token:
        try:
            token = st.secrets.get("APIFY_API_TOKEN")
        except Exception:
            token = None

    return token

ACTOR_ID = "compass/crawler-google-places"


def get_apify_client():
    """Initialize the Apify client."""

    if not APIFY_API_TOKEN:
        raise ValueError("Apify API token is missing.")

    return ApifyClient(APIFY_API_TOKEN)


def search_businesses(
    keyword,
    location,
    max_results=5,
    website_required=False,
    phone_required=False
):
    """
    Search for businesses using the Apify Google Maps Scraper.

    Returns a list of cleaned business dictionaries.
    """

    try:
        client = get_apify_client()

        actor_input = {
            "searchStringsArray": [keyword],
            "locationQuery": location,
            "maxCrawledPlacesPerSearch": max_results,
            "language": "en",
            "website": "withWebsite" if website_required else "allPlaces",
            "scrapePlaceDetailPage": False,
            "maxReviews": 0,
            "maxImages": 0
        }

        print("\nStarting Apify search...")
        print("Keyword:", keyword)
        print("Location:", location)
        print("Maximum results:", max_results)

        # Execute Google Maps Scraper
        run = client.actor(ACTOR_ID).call(
            run_input=actor_input,
            logger=None
        )

        if not run:
            print("Actor execution failed.")
            return []

        print("Actor status:", run.get("status"))

        dataset_id = run.get("defaultDatasetId")

        if not dataset_id:
            print("No dataset returned.")
            return []

        # Retrieve business records
        results = client.dataset(dataset_id).list_items().items

        # Convert Apify results into application format
        businesses = []

        for item in results:
            business = {
                "Business Name": item.get("title"),
                "Category": item.get("categoryName"),
                "Address": item.get("address"),
                "Phone Number": (
                    item.get("phoneUnformatted")
                    or item.get("phone")
                ),
                "Website": item.get("website"),
                "Rating": item.get("totalScore"),
                "Reviews": item.get("reviewsCount"),
                "Google Maps URL": item.get("url")
            }

            businesses.append(business)

        print("Raw businesses retrieved:", len(businesses))

        # Clean and validate business records
        cleaned_data = clean_business_data(businesses)

        # Apply user-selected filters
        filtered_data = filter_businesses(
            cleaned_data,
            phone_required=phone_required,
            website_required=website_required
        )

        # Limit the final results
        filtered_data = filtered_data.head(max_results)

        print("Cleaned businesses:", len(cleaned_data))
        print("Final businesses:", len(filtered_data))

        return filtered_data.to_dict(orient="records")

    except Exception as error:
        print("Business search error:", error)
        return []
