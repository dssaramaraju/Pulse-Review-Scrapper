import requests
from bs4 import BeautifulSoup
from datetime import datetime


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9"
}


def scrape_capterra(company: str, start_date, end_date):
    """
    Scrape reviews from Capterra for a given company within a date range.
    """

    reviews = []
    page = 1

    while True:
        url = f"https://www.capterra.com/p/{company}/reviews/?page={page}"
        print(f"🔍 Fetching Capterra page {page}")

        response = requests.get(url, headers=HEADERS, timeout=15)

        if response.status_code != 200:
            print(f"⚠️ Capterra returned status code {response.status_code}")
            break

        soup = BeautifulSoup(response.text, "lxml")
        review_cards = soup.select("div.review")

        if not review_cards:
            print("ℹ️ No more Capterra reviews found.")
            break

        for card in review_cards:
            try:
                # ---- Date ----
                date_tag = card.select_one("time")
                if not date_tag or not date_tag.get("datetime"):
                    continue

                review_date = datetime.strptime(
                    date_tag["datetime"][:10], "%Y-%m-%d"
                ).date()

                if review_date < start_date:
                    return reviews

                if not (start_date <= review_date <= end_date):
                    continue

                # ---- Title ----
                title_tag = card.select_one("h3")
                title = title_tag.get_text(strip=True) if title_tag else ""

                # ---- Review Text ----
                review_tag = card.select_one("p")
                review_text = review_tag.get_text(strip=True) if review_tag else ""

                # ---- Rating ----
                rating_tag = card.select_one("[aria-label*='out of 5']")
                rating = rating_tag["aria-label"] if rating_tag else None

                # ---- Reviewer ----
                reviewer_tag = card.select_one(".reviewer")
                reviewer = reviewer_tag.get_text(strip=True) if reviewer_tag else "Anonymous"

                reviews.append({
                    "title": title,
                    "review": review_text,
                    "date": str(review_date),
                    "rating": rating,
                    "reviewer": reviewer,
                    "source": "Capterra"
                })

            except Exception as e:
                print(f"⚠️ Skipping review due to error: {e}")
                continue

        page += 1

    return reviews
