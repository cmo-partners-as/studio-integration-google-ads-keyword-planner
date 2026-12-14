"""Keyword ideas with monthly search volumes from the Google Ads Keyword Planner API.

Usage:
  python keyword_ideas.py --keywords "sauna hat" "badstuhatt" --language no --country no
  python keyword_ideas.py --url https://example.com --language en --country us --csv ideas.csv

Everything is configured with environment variables (see .env.example).
No credentials file is needed or read.
"""
import argparse
import csv
import os
import sys

from google.ads.googleads.client import GoogleAdsClient
from google.ads.googleads.errors import GoogleAdsException

# Constant ids from Google's geo targets and language codes lists.
# Check or add more: https://developers.google.com/google-ads/api/data/geotargets
# and https://developers.google.com/google-ads/api/data/codes-formats#languages
LANGUAGES = {"en": 1000, "no": 1014, "uk": 1036, "pl": 1030, "sv": 1015, "da": 1009, "de": 1001}
COUNTRIES = {"no": 2578, "ua": 2804, "us": 2840, "pl": 2616, "se": 2752, "dk": 2208, "gb": 2826, "de": 2276}


def make_client() -> GoogleAdsClient:
    """Build the client from environment variables."""
    needed = [
        "GOOGLE_ADS_DEVELOPER_TOKEN",
        "GOOGLE_ADS_CLIENT_ID",
        "GOOGLE_ADS_CLIENT_SECRET",
        "GOOGLE_ADS_REFRESH_TOKEN",
        "GOOGLE_ADS_CUSTOMER_ID",
    ]
    missing = [n for n in needed if not os.environ.get(n)]
    if missing:
        sys.exit("Missing environment variables: " + ", ".join(missing))
    config = {
        "developer_token": os.environ["GOOGLE_ADS_DEVELOPER_TOKEN"],
        "client_id": os.environ["GOOGLE_ADS_CLIENT_ID"],
        "client_secret": os.environ["GOOGLE_ADS_CLIENT_SECRET"],
        "refresh_token": os.environ["GOOGLE_ADS_REFRESH_TOKEN"],
        "use_proto_plus": True,
    }
    # Only when you reach the account through a manager (MCC) account.
    if os.environ.get("GOOGLE_ADS_LOGIN_CUSTOMER_ID"):
        config["login_customer_id"] = os.environ["GOOGLE_ADS_LOGIN_CUSTOMER_ID"].replace("-", "")
    return GoogleAdsClient.load_from_dict(config)


def get_ideas(client, customer_id, keywords, url, language, country):
    service = client.get_service("KeywordPlanIdeaService")
    request = client.get_type("GenerateKeywordIdeasRequest")
    request.customer_id = customer_id
    request.language = client.get_service("GoogleAdsService").language_constant_path(LANGUAGES[language])
    request.geo_target_constants.append(
        client.get_service("GeoTargetConstantService").geo_target_constant_path(COUNTRIES[country])
    )
    request.keyword_plan_network = client.enums.KeywordPlanNetworkEnum.GOOGLE_SEARCH

    # Seed by keywords, by a page, or by both (the API needs at least one).
    if keywords and url:
        request.keyword_and_url_seed.url = url
        request.keyword_and_url_seed.keywords.extend(keywords)
    elif keywords:
        request.keyword_seed.keywords.extend(keywords)
    elif url:
        request.url_seed.url = url
    else:
        sys.exit("Give --keywords or --url")

    rows = []
    for idea in service.generate_keyword_ideas(request=request):
        m = idea.keyword_idea_metrics
        rows.append(
            {
                "keyword": idea.text,
                "avg_monthly_searches": m.avg_monthly_searches,
                "competition": m.competition.name,
            }
        )
    rows.sort(key=lambda r: r["avg_monthly_searches"], reverse=True)
    return rows


def main():
    p = argparse.ArgumentParser(description="Keyword ideas and volumes (Google Ads Keyword Planner)")
    p.add_argument("--keywords", nargs="*", default=[], help="seed keywords")
    p.add_argument("--url", help="seed page")
    p.add_argument("--language", default="en", choices=sorted(LANGUAGES))
    p.add_argument("--country", default="us", choices=sorted(COUNTRIES))
    p.add_argument("--csv", help="also write the result to this CSV file")
    p.add_argument("--limit", type=int, default=50, help="rows to print")
    args = p.parse_args()

    customer_id = os.environ.get("GOOGLE_ADS_CUSTOMER_ID", "").replace("-", "")
    try:
        rows = get_ideas(make_client(), customer_id, args.keywords, args.url, args.language, args.country)
    except GoogleAdsException as ex:
        for err in ex.failure.errors:
            print(f"Google Ads error: {err.message}", file=sys.stderr)
        sys.exit(1)

    print(f"{'Keyword':<40} {'Searches/month':>15}  Competition")
    print("-" * 70)
    for r in rows[: args.limit]:
        print(f"{r['keyword']:<40} {r['avg_monthly_searches']:>15}  {r['competition']}")

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["keyword", "avg_monthly_searches", "competition"])
            w.writeheader()
            w.writerows(rows)
        print(f"\nWrote {len(rows)} rows to {args.csv}")


if __name__ == "__main__":
    main()
