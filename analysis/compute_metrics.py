"""Hotel Revenue Analysis - metrics from the public Hotel Booking Demand dataset.
Source: Antonio, Almeida & Nunes (2019), "Hotel booking demand datasets", Data in Brief 22.
Copy used: github.com/rfordatascience/tidytuesday (2020-02-11, hotels.csv).

Run:  python compute_metrics.py hotels.csv metrics.json
"""
import json, sys, datetime as dt
from collections import defaultdict
import pandas as pd

SRC, OUT = sys.argv[1], sys.argv[2]
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
df = pd.read_csv(SRC)
df = df[(df.adr >= 0) & (df.adr < 1000) & (df.market_segment != 'Undefined')].copy()     # drop 1 negative + 1 extreme ADR, 2 undefined rows
df['arr'] = pd.to_datetime(dict(year=df.arrival_date_year, month=df.arrival_date_month.map(lambda m: MONTHS.index(m) + 1), day=df.arrival_date_day_of_month))
df['nights'] = df.stays_in_weekend_nights + df.stays_in_week_nights
df['rev'] = df.adr * df.nights
df['booked'] = df.arr - pd.to_timedelta(df.lead_time, unit='D')
LY0, TY0, TY1 = pd.Timestamp('2015-07-01'), pd.Timestamp('2016-07-01'), pd.Timestamp('2017-07-01')
LT_BUCKETS = [(0, 7, '0-7 days'), (8, 30, '8-30'), (31, 90, '31-90'), (91, 180, '91-180'), (181, 365, '181-365'), (366, 9999, '365+')]
def lt_bucket(x):
    for a, b, lab in LT_BUCKETS:
        if a <= x <= b: return lab
df['ltb'] = df.lead_time.map(lt_bucket)

# stay-night level table (one row per occupied night) for non-cancelled stays
stay = df[(df.is_canceled == 0) & (df.nights > 0)]
rows = []
for h, arr, n, adr in zip(stay.hotel, stay.arr, stay.nights, stay.adr):
    for k in range(int(n)):
        rows.append((h, arr + dt.timedelta(days=k), adr))
nights = pd.DataFrame(rows, columns=['hotel', 'night', 'adr'])

def scope(sel):
    d = df if sel == 'All' else df[df.hotel == sel]
    n = nights if sel == 'All' else nights[nights.hotel == sel]
    ty_b, ly_b = d[(d.arr >= TY0) & (d.arr < TY1)], d[(d.arr >= LY0) & (d.arr < TY0)]
    ty_n, ly_n = n[(n.night >= TY0) & (n.night < TY1)], n[(n.night >= LY0) & (n.night < TY0)]
    def kpi(b, nn):
        ok = b[b.is_canceled == 0]
        return dict(rev=float(nn.adr.sum()), rn=int(len(nn)), adr=float(nn.adr.mean()), canc=float(b.is_canceled.mean()), bookings=int(len(b)),
                    lead=float(ok.lead_time.mean()), los=float(ok.nights.mean()), lost=float(b[b.is_canceled == 1].rev.sum()),
                    repeat=float(ok.is_repeated_guest.mean()))
    # monthly (Jul..Jun): revenue, room nights, ADR this year vs last year
    mon = []
    for i in range(12):
        m0 = (TY0 + pd.DateOffset(months=i)); l0 = (LY0 + pd.DateOffset(months=i))
        t = ty_n[(ty_n.night >= m0) & (ty_n.night < m0 + pd.DateOffset(months=1))]
        l = ly_n[(ly_n.night >= l0) & (ly_n.night < l0 + pd.DateOffset(months=1))]
        tb = ty_b[(ty_b.arr >= m0) & (ty_b.arr < m0 + pd.DateOffset(months=1))]
        mon.append(dict(m=m0.strftime('%b'), rev=float(t.adr.sum()), revLY=float(l.adr.sum()), rn=int(len(t)), rnLY=int(len(l)),
                        adr=float(t.adr.mean()) if len(t) else 0, adrLY=float(l.adr.mean()) if len(l) else 0, canc=float(tb.is_canceled.mean()) if len(tb) else 0))
    # booking curve: share of final room nights already on the books X days before arrival (this year, kept bookings)
    ok = ty_b[ty_b.is_canceled == 0]
    w = ok.nights.sum()
    curve = [dict(d=x, p=float(ok[ok.lead_time >= x].nights.sum() / w)) for x in (365, 300, 240, 180, 150, 120, 90, 75, 60, 45, 30, 21, 14, 7, 3, 1, 0)]
    # segments & channels (this year)
    def group(col):
        out = []
        for k, g in ty_b.groupby(col):
            okg = g[g.is_canceled == 0]
            rn = int(okg.nights.sum())
            if len(g) < 30: continue
            out.append(dict(k=k, bookings=int(len(g)), rn=rn, rev=float(okg.rev.sum()), adr=float(okg.rev.sum() / rn) if rn else 0,
                            canc=float(g.is_canceled.mean()), lead=float(okg.lead_time.mean()) if len(okg) else 0, los=float(okg.nights.mean()) if len(okg) else 0))
        return sorted(out, key=lambda r: -r['rev'])
    seg, chan, dep = group('market_segment'), group('distribution_channel'), group('deposit_type')
    lt = []
    for _, _, lab in LT_BUCKETS:
        g = ty_b[ty_b.ltb == lab]; okg = g[g.is_canceled == 0]; rn = okg.nights.sum()
        lt.append(dict(k=lab, bookings=int(len(g)), share=float(len(g) / len(ty_b)), canc=float(g.is_canceled.mean()) if len(g) else 0,
                       adr=float(okg.rev.sum() / rn) if rn else 0))
    # cancellation heatmap: segment x lead-time bucket
    heat = []
    for s in [r['k'] for r in seg if r['bookings'] >= 300]:
        for _, _, lab in LT_BUCKETS:
            g = ty_b[(ty_b.market_segment == s) & (ty_b.ltb == lab)]
            heat.append(dict(s=s, b=lab, n=int(len(g)), c=float(g.is_canceled.mean()) if len(g) >= 20 else None))
    # day of week ADR (stay nights, this year)
    dow = []
    for i, name in enumerate(['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']):
        g = ty_n[ty_n.night.dt.day_of_week == i]
        dow.append(dict(m=name, adr=float(g.adr.mean()), rn=int(len(g))))
    # top source markets (room nights, this year)
    okc = ty_b[ty_b.is_canceled == 0]
    ctry = okc.groupby('country').agg(rn=('nights', 'sum'), rev=('rev', 'sum')).sort_values('rn', ascending=False)
    tot = ctry.rn.sum()
    countries = [dict(k=k, rn=int(r.rn), share=float(r.rn / tot), adr=float(r.rev / r.rn)) for k, r in ctry.head(10).iterrows()]
    # like-for-like KPI window: Sep-Jun in both years (City Hotel data for Jul-Aug 2015 is incomplete in the source)
    L = lambda b, nn, y0: (b[b.arr >= y0 + pd.DateOffset(months=2)], nn[nn.night >= y0 + pd.DateOffset(months=2)])
    return dict(ty=kpi(*L(ty_b, ty_n, TY0)), ly=kpi(*L(ly_b, ly_n, LY0)), mon=mon, curve=curve, seg=seg, chan=chan, dep=dep, lt=lt, heat=heat, dow=dow, countries=countries)

data = {s: scope(s) for s in ('All', 'City Hotel', 'Resort Hotel')}
data['meta'] = dict(rows=int(len(df)), ty='Jul 2016 - Jun 2017', ly='Jul 2015 - Jun 2016', lfl='Sep-Jun')
json.dump(data, open(OUT, 'w'), indent=1)
print('ok', len(df), 'bookings')
