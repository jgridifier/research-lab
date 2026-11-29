"""Refresh the CFTC Traders in Financial Futures (futures only) series from the public CFTC
historical files (https://www.cftc.gov/files/dea/history/fut_fin_txt_<year>.zip).
Writes the UST 2Y/5Y/10Y core weekly series (positions by trader class) and the leveraged-fund
net short used by the Q1 runs (sum over the three contracts, thousands of contracts)."""
import glob, io, sys, urllib.request, zipfile
import pandas as pd
YEARS = [int(y) for y in sys.argv[1:]] or [2025, 2026]
CORE = ['UST 2Y NOTE - CHICAGO BOARD OF TRADE', 'UST 5Y NOTE - CHICAGO BOARD OF TRADE', 'UST 10Y NOTE - CHICAGO BOARD OF TRADE']
KEEP = ['Open_Interest_All', 'Dealer_Positions_Long_All', 'Dealer_Positions_Short_All', 'Asset_Mgr_Positions_Long_All',
        'Asset_Mgr_Positions_Short_All', 'Lev_Money_Positions_Long_All', 'Lev_Money_Positions_Short_All',
        'Other_Rept_Positions_Long_All', 'Other_Rept_Positions_Short_All', 'NonRept_Positions_Long_All', 'NonRept_Positions_Short_All']
frames = []
for y in YEARS:
    url = f'https://www.cftc.gov/files/dea/history/fut_fin_txt_{y}.zip'
    raw = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})).read()
    z = zipfile.ZipFile(io.BytesIO(raw)); frames.append(pd.read_csv(z.open(z.namelist()[0]), low_memory=False))
d = pd.concat(frames)
d = d[d.Market_and_Exchange_Names.isin(CORE)].rename(columns={'Report_Date_as_YYYY-MM-DD': 'report_date', 'Market_and_Exchange_Names': 'contract'})
core = d[['report_date', 'contract'] + KEEP].sort_values(['report_date', 'contract'])
core.to_csv('tff_ust_core_weekly.csv', index=False)
p = core.assign(net_short=core.Lev_Money_Positions_Short_All - core.Lev_Money_Positions_Long_All).pivot_table(index='report_date', columns='contract', values='net_short', aggfunc='sum')
lev = (p.sum(axis=1, min_count=3) / 1e3).rename('lev_net_short_k')
lev.to_csv('tff_lev_net_short_ust_2y5y10y.csv')
print(core.report_date.min(), core.report_date.max(), core.report_date.nunique(), 'weeks')
