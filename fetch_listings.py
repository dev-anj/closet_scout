"""
Pull secondhand listings from eBay's Browse API and save them to a CSV.
Usage: python fetch_listings.py
"""

import base64
import csv
import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("EBAY_APP_ID")
CLIENT_SECRET = os.getenv("EBAY_CERT_ID")

TOKEN_URL = "https://api.ebay.com/identity/v1/oauth2/token"
SEARCH_URL = "https://api.ebay.com/buy/browse/v1/item_summary/search"
SCOPE = "https://api.ebay.com/oauth/api_scope"

SEARCH_QUERY = "women's jeans"
NUM_RESULTS = 100          # Browse API max per request is 200
OUTPUT_FILE = "listings.csv"


def get_access_token():
    """Get an application access token (client credentials flow)."""
    if not CLIENT_ID or not CLIENT_SECRET:
        sys.exit("Missing EBAY_CLIENT_ID or EBAY_CLIENT_SECRET in .env")

    credentials = f"{CLIENT_ID}:{CLIENT_SECRET}"
    encoded = base64.b64encode(credentials.encode()).decode()

    response = requests.post(
        TOKEN_URL,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Authorization": f"Basic {encoded}",
        },
        data={"grant_type": "client_credentials", "scope": SCOPE},
        timeout=30,
    )

    if response.status_code != 200:
        sys.exit(f"Token request failed ({response.status_code}): {response.text}")

    return response.json()["access_token"]


def search_listings(token, query, limit):
    """Search used/pre-owned listings and return a list of simple dicts."""
    response = requests.get(
        SEARCH_URL,
        headers={
            "Authorization": f"Bearer {token}",
            "X-EBAY-C-MARKETPLACE-ID": "EBAY_US",
        },
        params={
            "q": query,
            "limit": limit,
            "filter": "conditions:{USED}",   # secondhand only
        },
        timeout=30,
    )

    if response.status_code != 200:
        sys.exit(f"Search failed ({response.status_code}): {response.text}")

    items = response.json().get("itemSummaries", [])
    listings = []
    for item in items:
        price = item.get("price", {})
        image_url = item.get("image", {}).get("imageUrl")
        if image_url:
            image_url = image_url.replace("s-l225", "s-l500")
        listings.append({
            "item_id": item.get("itemId"),
            "title": item.get("title"),
            "price": price.get("value"),
            "currency": price.get("currency"),
            "condition": item.get("condition"),
            "image_url": image_url,
            "item_url": item.get("itemWebUrl"),
        })
    return listings


def save_to_csv(listings, path):
    if not listings:
        print("No listings to save.")
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=listings[0].keys())
        writer.writeheader()
        writer.writerows(listings)
    print(f"Saved {len(listings)} listings to {path}")


def main():
    token = get_access_token()
    print("Got access token.")

    listings = search_listings(token, SEARCH_QUERY, NUM_RESULTS)
    print(f"Found {len(listings)} listings for '{SEARCH_QUERY}'\n")

    for i, item in enumerate(listings[:10], start=1):
        print(f"{i}. {item['title']}")
        print(f"   ${item['price']} {item['currency']} | {item['condition']}")
        print(f"   Image: {item['image_url']}\n")

    save_to_csv(listings, OUTPUT_FILE)

    missing_images = sum(1 for item in listings if not item["image_url"])
    print(f"Listings missing an image: {missing_images}")


if __name__ == "__main__":
    main()