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

## Caveats

- Market caps are as fetched on 2026-12-03, not as of 2026-06-30 — the ranking
  source does not publish a dated 2026-06-30 snapshot. Boundary names: first names
  out were WDAY ($40.45B) and TEAM ($35.13B).
- Anthropic (ANT, #2 in the ranking at $1,609B) has no H1 2026 price history — it
  was not trading then (Nasdaq shows its first trades in Dec 2026). It was replaced
  by Okta (OKTA, next in the ranking at $42.38B).
- Sanity check: MSFT 2026-06-30 close $373.02 matches Finnhub/TwelveData
  (open 371.03 / high 374.15 / low 367.45 / volume 44,945,700).
