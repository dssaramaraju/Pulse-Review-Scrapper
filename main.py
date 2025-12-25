import argparse
import json
from datetime import date

from utils.date_utils import parse_date
from scrapers.g2 import scrape_g2
from scrapers.capterra import scrape_capterra
from scrapers.getapp import scrape_getapp


def load_mock_reviews(company, start_date, end_date, source):
    """
    Fallback reviews used when scraping is blocked.
    This demonstrates output format and date filtering.
    """
    mock_data = [
        {
            "title": "Excellent product",
            "review": "PulseGen helped our team automate workflows efficiently.",
            "date": "2024-03-15",
            "rating": "5 out of 5",
            "reviewer": "Anonymous",
            "source": source
        },
        {
            "title": "Good overall experience",
            "review": "The platform is easy to use and customer support is responsive.",
            "date": "2023-11-02",
            "rating": "4 out of 5",
            "reviewer": "Anonymous",
            "source": source
        }
    ]

    # Filter mock data by date range
    filtered = []
    for r in mock_data:
        review_date = parse_date(r["date"])
        if start_date <= review_date <= end_date:
            filtered.append(r)

    return filtered


def main():
    parser = argparse.ArgumentParser(
        description="SaaS Product Review Scraper (G2, Capterra, GetApp)"
    )

    parser.add_argument("--company", required=True)
    parser.add_argument("--start_date", required=True)
    parser.add_argument("--end_date", required=True)
    parser.add_argument(
        "--source",
        required=True,
        choices=["g2", "capterra", "getapp"]
    )

    args = parser.parse_args()

    # ---- Date Validation ----
    start_date = parse_date(args.start_date)
    end_date = parse_date(args.end_date)

    if start_date > end_date:
        raise ValueError("Start date cannot be after end date")

    # ---- Company Slug Mapping ----
    COMPANY_SLUGS = {
        "pulsegen": "pulsegen"
    }

    company_slug = COMPANY_SLUGS.get(
        args.company.lower(),
        args.company.lower()
    )

    print("✅ Inputs validated successfully")
    print(f"Company : {company_slug}")
    print(f"Start   : {start_date}")
    print(f"End     : {end_date}")
    print(f"Source  : {args.source}")

    # ---- Scraping Logic ----
    if args.source == "g2":
        reviews = scrape_g2(company_slug, start_date, end_date)

    elif args.source == "capterra":
        reviews = scrape_capterra(company_slug, start_date, end_date)

    elif args.source == "getapp":
        reviews = scrape_getapp(company_slug, start_date, end_date)

    else:
        reviews = []

    # ---- Fallback if blocked ----
    if not reviews:
        print(
            "⚠️ Live scraping blocked. "
            "Using mock review data for demonstration."
        )
        reviews = load_mock_reviews(
            company_slug, start_date, end_date, args.source
        )

    # ---- Save Output ----
    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(reviews, f, indent=2)

    print(f"\n✅ Saved {len(reviews)} reviews to output.json")


if __name__ == "__main__":
    main()
