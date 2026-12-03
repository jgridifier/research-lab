# Top 25 US software companies — daily OHLCV, H1 2026

## Files

- `daily_ohlcv.csv` — 3,075 rows: 25 tickers × 123 US trading days, 2026-01-02 to 2026-06-30.
- Columns: `date,ticker,company,open,high,low,close,adj_close,volume` (prices USD; `close` is split-adjusted, `adj_close` is split- and dividend-adjusted).

## Universe

Top 25 US-listed software companies by market cap, from the companiesmarketcap.com
software ranking (fetched 2026-12-03): MSFT, PLTR, PANW, ORCL, CRWD, IBM, SAP, SHOP,
CRM, NET, APP, FTNT, ADP, SNOW, NOW, CDNS, ADBE, SNPS, DDOG, INTU, KEYS, ZS, ADSK,
VEEV, OKTA. Excluded: hardware (AAPL), interactive media (GOOGL/META), non-US listings
(e.g. CSU.TO, SU.PA). SAP and Shopify are NYSE-listed ADRs and counted as US-listed.

## Source

Yahoo Finance via yfinance (pulled 2026-12-03). Stooq was the first choice but is
bot-walled from this machine (JS verification page on every request), so no Stooq
data is in this file.

## Fundamentals

- `fundamentals.csv` — one row per ticker (25 rows). Columns:
  `ticker,company,price_2026_06_30,shares_outstanding,total_debt,total_cash,net_debt,ntm_revenue_usd,ntm_ebitda_usd,ntm_eps_usd,as_of_date,notes`.
- `price_2026_06_30` is the close from `daily_ohlcv.csv`. Shares, debt and cash are
  from Yahoo Finance (balance sheet, latest annual filing; `as_of_date` is that filing's
  balance-sheet date, which varies by fiscal year-end). `net_debt = total_debt - total_cash`
  (negative = net cash).
- NTM revenue and EPS are the next-fiscal-year (+1y) analyst consensus averages from
  Yahoo Finance, fetched 2026-12-03 — i.e. current consensus, not the consensus as of
  2026-06-30, and fiscal-year rather than a strict Jul-2026–Jun-2027 window (exact for
  June-FYE names like MSFT, approximate for Dec-FYE names). Present for all 25 tickers.
- **NTM EBITDA could not be obtained free**: Yahoo Finance exposes no EBITDA consensus,
  stockanalysis.com is Cloudflare-blocked from this machine, and the Nasdaq analyst API
  returns EPS only. Column is blank for all 25.
- Per-ticker notes in the file: SAP debt/cash are EUR (filing currency); CRM shares
  outstanding 823M (Yahoo info) vs 929M ordinary shares on its balance sheet; CRWD and
  NOW share counts reflect ~4:1 splits in late 2025.

## Caveats

- Market caps are as fetched on 2026-12-03, not as of 2026-06-30 — the ranking
  source does not publish a dated 2026-06-30 snapshot. Boundary names: first names
  out were WDAY ($40.45B) and TEAM ($35.13B).
- Anthropic (ANT, #2 in the ranking at $1,609B) has no H1 2026 price history — it
  was not trading then (Nasdaq shows its first trades in Dec 2026). It was replaced
  by Okta (OKTA, next in the ranking at $42.38B).
- Sanity check: MSFT 2026-06-30 close $373.02 matches Finnhub/TwelveData
  (open 371.03 / high 374.15 / low 367.45 / volume 44,945,700).
