
import os
import json
import logging
import traceback

import streamlit as st

from dotenv import load_dotenv
from apify_client import ApifyClient
from data_processor import clean_business_data, filter_businesses

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    force=True
)

logger = logging.getLogger("BusinessScraper")

load_dotenv()

ACTOR_ID = "compass/crawler-google-places"


def debug_log(message, data=None):
    """Print structured debugging information in Streamlit Cloud logs."""

    logger.info("========== %s ==========", message)

    if data is not None:
        if isinstance(data, (dict, list)):
            logger.info(
                "%s",
                json.dumps(data, indent=2, default=str)
            )
        else:
            logger.info("%s", data)


def get_api_token():
    token = os.getenv("APIFY_API_TOKEN")

    if not token:
        try:
            token = st.secrets["APIFY_API_TOKEN"]
        except (KeyError, FileNotFoundError):
            token = None

    return token


def get_apify_client():
    api_token = get_api_token()

    if not api_token:
        raise ValueError("Apify API token is missing.")

    return ApifyClient(api_token)


def search_businesses(
    keyword,
    location,
    max_results=5,
    website_required=False,
    phone_required=False
):

    try:
        debug_log("SEARCH INPUT", {
            "keyword": keyword,
            "location": location,
            "max_results": max_results,
            "website_required": website_required,
            "phone_required": phone_required
        })

        client = get_apify_client()

        # Input sent to Apify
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

        debug_log("APIFY ACTOR INPUT", actor_input)

        # Execute Actor
        debug_log("STARTING APIFY ACTOR")

        run = client.actor(ACTOR_ID).call(
            run_input=actor_input,
            logger=None
        )

        if not run:
            raise RuntimeError("Apify Actor returned no run information.")

        debug_log("ACTOR RESPONSE", {
            "status": run.status,
            "run_id": run.id,
            "dataset_id": run.default_dataset_id
        })

        if run.status != "SUCCEEDED":
            raise RuntimeError(
                f"Apify Actor did not succeed. Status: {run.status}"
            )

        dataset_id = run.default_dataset_id

        if not dataset_id:
            raise RuntimeError("Apify did not return a dataset ID.")

        # Retrieve API output
        debug_log("FETCHING DATASET", dataset_id)

        dataset = client.dataset(dataset_id).list_items()

        results = dataset.items

        debug_log("DATASET RESPONSE SUMMARY", {
            "dataset_id": dataset_id,
            "records_received": len(results)
        })

        # Display a sample of the raw API response
        debug_log(
            "RAW APIFY RESPONSE - FIRST 2 RECORDS",
            results[:2]
        )

        if not results:
            raise RuntimeError(
                "Apify completed successfully, but the dataset is empty."
            )

        # Convert API response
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

        debug_log(
            "CONVERTED BUSINESS DATA - FIRST 2 RECORDS",
            businesses[:2]
        )

        # Clean data
        cleaned_data = clean_business_data(businesses)

        debug_log("CLEANING SUMMARY", {
            "before_cleaning": len(businesses),
            "after_cleaning": len(cleaned_data)
        })

        # Apply filters
        filtered_data = filter_businesses(
            cleaned_data,
            phone_required=phone_required,
            website_required=website_required
        )

        debug_log("FILTER SUMMARY", {
            "before_filtering": len(cleaned_data),
            "after_filtering": len(filtered_data)
        })

        # Apply maximum result limit
        filtered_data = filtered_data.head(max_results)

        final_results = filtered_data.to_dict(orient="records")

        debug_log("FINAL API OUTPUT", {
            "final_count": len(final_results),
            "sample": final_results[:2]
        })

        logger.info("========== SEARCH COMPLETED ==========")

        return final_results

    except Exception as error:

        logger.error("========== SEARCH FAILED ==========")
        logger.error("Error: %s", repr(error))
        logger.error(traceback.format_exc())

        raise
