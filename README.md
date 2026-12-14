# Google Ads Keyword Planner: ideas and search volumes

A small Python script that asks the Google Ads API (`KeywordPlanIdeaService`) for keyword ideas and average monthly searches, for a country and language. Use it to choose words for a page, an ad or a content plan, with real numbers.

## When to use it

- Before writing SEO page titles: which phrase do people actually search?
- Comparing markets (for example Norway vs Ukraine) for the same idea.
- Finding related phrases from a seed word or from your own page.

## What you need

- A Google Ads account (it does not need to spend money).
- A developer token (Google Ads > Tools > API Center).
- An OAuth client and a refresh token.

### Get a refresh token (once)

1. In Google Cloud Console create a project, enable the **Google Ads API**.
2. Create an **OAuth client ID** of type Desktop app. Note the client id and secret.
3. Set the OAuth consent screen to **In production**. In Testing status the refresh token dies after 7 days.
4. Run Google's example `authenticate_in_desktop_application` from https://github.com/googleads/google-ads-python (folder `examples/authentication`) with your client id and secret. Sign in with the Google account that can open the Ads account. It prints the refresh token.
5. Put the values into `.env` as shown in `.env.example`.

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # fill it in
export $(grep -v '^#' .env | xargs)

python keyword_ideas.py --keywords "sauna hat" "wool sauna hat" --language en --country us
python keyword_ideas.py --url https://example.com --language no --country no --csv ideas.csv
```

Output is sorted by monthly searches:

```
Keyword                                  Searches/month  Competition
sauna hat                                          2400  MEDIUM
```

Languages: en, no, uk, pl, sv, da, de. Countries: no, ua, us, pl, se, dk, gb, de. Add more in the two tables at the top of `keyword_ideas.py` using Google's constant ids.

## Notes on the numbers

- Volumes are monthly averages. Accounts with little or no ad spend get wide ranges (for example 1K to 10K) instead of exact numbers in the Keyword Planner screen. Through the API the same accounts may also see rounded values.
- Competition is about advertisers, not about how hard it is to rank in search.
- Small markets have small numbers. Compare phrases with each other, not with other markets' absolute counts.

## Deploy on CMO Studio

This is a script, not a web app, so there is nothing to deploy. Run it locally or as a scheduled job in your own project. Templates: https://studio.cmopartners.co/templates/

## For AI agents

- File to adapt: `keyword_ideas.py` (the `LANGUAGES` and `COUNTRIES` tables and the output).
- Env vars: `GOOGLE_ADS_DEVELOPER_TOKEN`, `GOOGLE_ADS_CLIENT_ID`, `GOOGLE_ADS_CLIENT_SECRET`, `GOOGLE_ADS_REFRESH_TOKEN`, `GOOGLE_ADS_CUSTOMER_ID`, optional `GOOGLE_ADS_LOGIN_CUSTOMER_ID`. In CMO Studio set them with `request_env_values` (the person pastes them; never ask in chat).
- Pitfalls:
  - Never create or copy a `google-ads.yaml` into the repository. The script reads only the environment.
  - Customer id: digits only (dashes are removed).
  - A refresh token from a consent screen in Testing status expires in 7 days.
  - A developer token without approval gets `DEVELOPER_TOKEN_NOT_APPROVED` on real accounts.
  - Do not print or log tokens.

## License

MIT, CMO Partners AS.

## Credit

Built by CMO Partners. **Used in:** [CMO Studio](https://studio.cmopartners.co/).
