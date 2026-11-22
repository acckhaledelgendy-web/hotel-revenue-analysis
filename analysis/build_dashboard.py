"""Build Hotel_Revenue_Analysis.html from metrics.json (see compute_metrics.py).
Run:  python build_dashboard.py metrics.json ../Hotel_Revenue_Analysis.html
"""
import json, sys

D = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
pc = lambda x: f'{x * 100:.0f}%'
k0 = lambda x: f'{x:,.0f}'

def findings(s):
    x = D[s]; seg = {r['k']: r for r in x['seg']}; lt = {r['k']: r for r in x['lt']}; cur = {c['d']: c['p'] for c in x['curve']}
    t, l = x['ty'], x['ly']; rn_tot = sum(r['rn'] for r in x['seg'])
    out = []
    out.append(('Growth came from both volume and rate',
                f"Like-for-like (Sep-Jun) room revenue grew {pc(t['rev'] / l['rev'] - 1)}: room nights {pc(t['rn'] / l['rn'] - 1)} and ADR {pc(t['adr'] / l['adr'] - 1)}. "
                f"But cancellations also rose ({pc(l['canc'])} to {pc(t['canc'])}) and lead time stretched from {l['lead']:.0f} to {t['lead']:.0f} days, so more demand is sitting on the books longer before it converts.",
                'Re-forecast with a cancellation-adjusted pickup, not gross on-the-books.'))
    if 'Online TA' in seg and 'Direct' in seg:
        o, d = seg['Online TA'], seg['Direct']
        out.append(('Direct bookings are worth more than OTA bookings',
                    f"Online TA brings {pc(o['rn'] / rn_tot)} of room nights at ADR {o['adr']:.0f} with {pc(o['canc'])} cancellations. "
                    f"Direct is only {pc(d['rn'] / rn_tot)} of room nights but has a higher ADR ({d['adr']:.0f}) and just {pc(d['canc'])} cancellations, before OTA commission is even counted.",
                    'Protect rate parity and push direct-only benefits to shift share from OTAs to the website.'))
    out.append(('Cancellation risk rises with lead time',
                f"Bookings made 0-7 days out cancel {pc(lt['0-7 days']['canc'])} of the time; at 91-180 days it is {pc(lt['91-180']['canc'])}, and over a year out {pc(lt['365+']['canc'])}.",
                'Set overbooking levels and deposit rules by lead-time band instead of one flat rule.'))
    out.append(('Most of the demand arrives late',
                f"Only {pc(cur[90])} of final room nights are on the books 90 days before arrival and {pc(cur[30])} at 30 days; the last 7 days still add {pc(1 - cur[7])}.",
                'Hold rate fences and restrictions open for late pickup; review pace weekly inside 30 days.'))
    if 'Groups' in seg:
        g = seg['Groups']
        out.append(('Groups: lowest rate, highest wash',
                    f"Groups cancel {pc(g['canc'])} of bookings at ADR {g['adr']:.0f}, booked {g['lead']:.0f} days ahead on average.",
                    'Tighten cut-off dates and attrition clauses; displace low-rated groups on peak dates.'))
    out.append(('Data-quality flag',
                'Non-refundable bookings show close to 100% cancellation in the source, which is not credible for a non-refundable rate (likely block or test records).',
                'Flag to the data owner and exclude from policy decisions rather than act on it.'))
    return out

for s in ('All', 'City Hotel', 'Resort Hotel'):
    D[s]['findings'] = findings(s)

HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hotel Revenue Analysis</title>
<meta name="description" content="Hotel revenue dashboard on 119k real public bookings: pace, lead time, segment mix and cancellations, with findings. Portfolio project by Khaled Elgendy.">
<meta property="og:title" content="Hotel Revenue Analysis | Khaled Elgendy">
<meta property="og:description" content="Pace, lead time, segment mix and cancellations on 119k real hotel bookings, with what I would do as a revenue analyst.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://acckhaledelgendy-web.github.io/hotel-revenue-analysis/">
<meta property="og:image" content="https://acckhaledelgendy-web.github.io/hotel-revenue-analysis/images/preview.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="627">
<meta name="twitter:card" content="summary_large_image">
<style>
:root{color-scheme:light;--bg:#f3f4f7;--surface-1:#fcfcfb;--line:#e4e4e0;--text-primary:#0b0b0b;--text-secondary:#52514e;--muted:#8a8984;
--series-1:#2a78d6;--series-2:#eb6834;--good:#0ca30c;--critical:#d03b3b;--nav:#14213d;
--s100:#cde2fb;--s250:#86b6ef;--s400:#3987e5;--s550:#1c5cab;--s700:#0d366b}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){color-scheme:dark;--bg:#111110;--surface-1:#1a1a19;--line:#2e2e2b;--text-primary:#f0efec;--text-secondary:#c3c2b7;--muted:#8f8e86;--series-1:#3987e5;--series-2:#d95926;--nav:#0c1426}}
:root[data-theme="dark"]{color-scheme:dark;--bg:#111110;--surface-1:#1a1a19;--line:#2e2e2b;--text-primary:#f0efec;--text-secondary:#c3c2b7;--muted:#8f8e86;--series-1:#3987e5;--series-2:#d95926;--nav:#0c1426}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text-primary);font:14px/1.45 "Segoe UI",system-ui,sans-serif}
header{background:var(--nav);color:#fff;padding:12px 20px;display:flex;flex-wrap:wrap;gap:8px 20px;align-items:center}
header b{font-size:17px;letter-spacing:.3px}header span{opacity:.75;font-size:12.5px}
nav{display:flex;gap:4px;flex-wrap:wrap;margin-left:auto}nav a{color:#dbe6ff;text-decoration:none;padding:5px 12px;border-radius:16px;font-size:13px}nav a.on{background:#fff;color:var(--nav);font-weight:700}
main{max-width:1280px;margin:0 auto;padding:16px}
.bar0{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin-bottom:12px;color:var(--text-secondary);font-size:12.5px}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:18px;overflow:hidden;background:var(--surface-1)}
.seg button{border:0;background:none;color:var(--text-primary);padding:6px 14px;font:inherit;font-size:13px;cursor:pointer}.seg button.on{background:var(--series-1);color:#fff;font-weight:600}
.grid{display:grid;gap:12px}.k{grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr))}.two{grid-template-columns:repeat(auto-fit,minmax(min(100%,520px),1fr))}
.card{background:var(--surface-1);border:1px solid var(--line);border-radius:10px;padding:14px 16px;min-width:0}
.card h3{margin:0 0 2px;font-size:14px}.card .sub{color:var(--text-secondary);font-size:12px;margin-bottom:8px}
.tile .v{font-size:26px;font-weight:700;font-variant-numeric:tabular-nums}.tile .l{color:var(--text-secondary);font-size:12.5px}
.tile .d{font-size:12px;margin-top:2px;color:var(--text-secondary)}.up{color:var(--good)}.dn{color:var(--critical)}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:13px}th,td{padding:7px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}
th:first-child,td:first-child{text-align:left}th{color:var(--text-secondary);font-weight:600;font-size:12px}
.wrap{overflow-x:auto}.bar{display:inline-block;height:8px;border-radius:0 4px 4px 0;background:var(--series-1);vertical-align:middle;margin-left:6px}
.legend{display:flex;flex-wrap:wrap;gap:14px;font-size:12px;color:var(--text-secondary);margin:4px 0 6px}.legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px}
svg text{fill:var(--text-secondary);font-size:11px}svg .grid line{stroke:var(--line)}
#tip{position:fixed;pointer-events:none;background:var(--surface-1);border:1px solid var(--line);border-radius:8px;padding:6px 9px;font-size:12px;box-shadow:0 4px 14px rgba(0,0,0,.15);display:none;z-index:9}
.fd{display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr))}
.f{border-left:3px solid var(--series-1);padding:2px 0 2px 12px}.f b{display:block;margin-bottom:2px}.f p{margin:0 0 4px;color:var(--text-secondary);font-size:13px}.f .a{color:var(--text-primary);font-size:13px}
.f.warn{border-left-color:var(--series-2)}
.note{color:var(--text-secondary);font-size:12.5px}.note li{margin-bottom:5px}
footer{max-width:1280px;margin:0 auto;padding:0 16px 24px;color:var(--muted);font-size:12px}
</style></head><body>
<header><b>Hotel Revenue Analysis</b><span>Public dataset · 119,386 bookings · 2 hotels · Jul 2015 – Aug 2017 · portfolio project by Khaled Elgendy</span>
<nav><a href="#overview">Overview</a><a href="#pace">Pace &amp; lead time</a><a href="#mix">Segments &amp; channels</a><a href="#cancel">Cancellations</a><a href="#method">Method</a></nav></header>
<main><div class="bar0"><span>Hotel</span><div class="seg" id="scope"><button data-s="All">Both hotels</button><button data-s="City Hotel">City Hotel</button><button data-s="Resort Hotel">Resort Hotel</button></div>
<span id="per"></span></div><div id="m"></div></main><div id="tip"></div>
<footer>Data: Antonio, Almeida &amp; Nunes (2019), "Hotel booking demand datasets", Data in Brief 22 (public). Analysis and dashboard: personal project, not connected to any employer.</footer>
<script>
const D=__DATA__;
const f0=n=>Math.round(n).toLocaleString('en-US'),f1=n=>n.toFixed(1),pct=n=>(n*100).toFixed(1)+'%',p0=n=>Math.round(n*100)+'%',km=n=>n>=1e6?(n/1e6).toFixed(2)+'M':n>=1e3?(n/1e3).toFixed(0)+'k':f0(n);
const tip=document.getElementById('tip');
document.addEventListener('mousemove',e=>{const t=e.target.closest('[data-tip]');if(!t){tip.style.display='none';return}
 tip.innerHTML=t.dataset.tip;tip.style.display='block';tip.style.left=Math.min(innerWidth-tip.offsetWidth-8,e.clientX+12)+'px';tip.style.top=(e.clientY+12)+'px'});
let S='All';try{S=localStorage.getItem('hra-scope')||'All'}catch(e){} if(!D[S])S='All';
function tile(v,l,d,cls){return `<div class="card tile"><div class="v">${v}</div><div class="l">${l}</div>${d?`<div class="d ${cls||''}">${d}</div>`:''}</div>`}
function delta(t,l,good){const c=t/l-1,up=c>=0,ok=good==='up'?up:!up;return `<span class="${ok?'up':'dn'}">${up?'▲':'▼'} ${pct(Math.abs(c))}</span> vs last year`}
function dpt(t,l,good){const c=(t-l)*100,up=c>=0,ok=good==='up'?up:!up;return `<span class="${ok?'up':'dn'}">${up?'▲':'▼'} ${Math.abs(c).toFixed(1)} pts</span> vs last year`}
const nice=v=>{const e=Math.pow(10,Math.floor(Math.log10(v))),f=v/e;return (f<=1?1:f<=2?2:f<=2.5?2.5:f<=4?4:f<=5?5:f<=8?8:10)*e};
// grouped columns, one axis
function cols(rows,a,b,la,lb,fmt,H){const W=600;H=H||230;const p={l:48,r:8,t:10,b:24},iw=W-p.l-p.r,ih=H-p.t-p.b;
 const mx=nice(Math.max(...rows.map(r=>Math.max(r[a],b?r[b]:0)))*1.05),y=v=>p.t+ih-v/mx*ih,bw=iw/rows.length,w=Math.max(4,(bw-10)/(b?2:1)-2);
 let g='<g class="grid">';for(let i=0;i<=4;i++){const v=mx*i/4;g+=`<line x1="${p.l}" x2="${W-p.r}" y1="${y(v)}" y2="${y(v)}"/><text x="${p.l-6}" y="${y(v)+4}" text-anchor="end">${fmt(v)}</text>`}g+='</g>';
 const rr=(x,y0,w,h,c,t)=>h<=0?'':`<path data-tip="${t}" fill="${c}" d="M${x},${y0+h}V${y0+Math.min(4,h)}q0,-${Math.min(4,h)} 4,-${Math.min(4,h)}h${w-8}q4,0 4,${Math.min(4,h)}V${y0+h}Z"/>`;
 rows.forEach((r,i)=>{const x=p.l+i*bw+5;
  if(b){const h=ih-(y(r[b])-p.t);g+=rr(x,y(r[b]),w,h,'var(--s250)',`<b>${r.m}</b><br>${lb}: ${fmt(r[b])}<br>${la}: ${fmt(r[a])}`)}
  const xa=b?x+w+2:x+(bw-10-w)/2,h=ih-(y(r[a])-p.t);g+=rr(xa,y(r[a]),w,h,'var(--series-1)',`<b>${r.m}</b><br>${la}: ${fmt(r[a])}${b?`<br>${lb}: ${fmt(r[b])}`:''}`);
  g+=`<text x="${p.l+i*bw+bw/2}" y="${H-6}" text-anchor="middle">${r.m}</text>`});
 return `${b?`<div class="legend"><span><i style="background:var(--series-1)"></i>${la}</span><span><i style="background:var(--s250)"></i>${lb}</span></div>`:''}<svg viewBox="0 0 ${W} ${H}" width="100%">${g}</svg>`}
// multi-series lines, one axis; series:[{n,c,v,dash}]
function lines(labels,series,fmt,lo,hi,xt){const W=600,H=240,p={l:48,r:56,t:12,b:26},iw=W-p.l-p.r,ih=H-p.t-p.b;
 const y=v=>p.t+ih-(v-lo)/(hi-lo)*ih,x=i=>p.l+i*iw/(labels.length-1);let g='<g class="grid">';
 for(let i=0;i<=4;i++){const v=lo+(hi-lo)*i/4;g+=`<line x1="${p.l}" x2="${W-p.r}" y1="${y(v)}" y2="${y(v)}"/><text x="${p.l-6}" y="${y(v)+4}" text-anchor="end">${fmt(v)}</text>`}g+='</g>';
 labels.forEach((l,i)=>{g+=`<text x="${x(i)}" y="${H-8}" text-anchor="middle">${l}</text>`});
 series.forEach(s=>{g+=`<polyline fill="none" stroke="${s.c}" stroke-width="2" ${s.dash?'stroke-dasharray="5 4"':''} points="${s.v.map((v,i)=>x(i)+','+y(v)).join(' ')}"/>`;
  s.v.forEach((v,i)=>{g+=`<circle cx="${x(i)}" cy="${y(v)}" r="8" fill="transparent" data-tip="<b>${xt?xt(labels[i]):labels[i]}</b><br>${series.map(q=>q.n+': '+fmt(q.v[i])).join('<br>')}"/>`;
   if(!s.dash)g+=`<circle cx="${x(i)}" cy="${y(v)}" r="3.5" fill="${s.c}" stroke="var(--surface-1)" stroke-width="2" pointer-events="none"/>`});
  const L=s.v.length-1;g+=`<text x="${x(L)+8}" y="${y(s.v[L])+4}" style="fill:var(--text-primary);font-weight:600">${s.lab||''}</text>`});
 return `<div class="legend">${series.map(s=>`<span><i style="background:${s.c}"></i>${s.n}${s.dash?' (dashed)':''}</span>`).join('')}</div><svg viewBox="0 0 ${W} ${H}" width="100%">${g}</svg>`}
function tbl(rows,colsDef,barKey){const mx=barKey?Math.max(...rows.map(r=>r[barKey])):0;
 return `<div class="wrap"><table><tr>${colsDef.map(c=>`<th>${c[0]}</th>`).join('')}</tr>${rows.map(r=>`<tr>${colsDef.map((c,i)=>`<td>${c[1](r)}${barKey&&c[2]?`<span class="bar" style="width:${r[barKey]/mx*120}px"></span>`:''}</td>`).join('')}</tr>`).join('')}</table></div>`}
const P={
overview:x=>{const t=x.ty,l=x.ly,M=x.mon;
 return `<div class="grid k">${tile(km(t.rev),'Room revenue (Sep–Jun)',delta(t.rev,l.rev,'up'))}${tile(f0(t.rn),'Room nights sold',delta(t.rn,l.rn,'up'))}
 ${tile(f1(t.adr),'ADR',delta(t.adr,l.adr,'up'))}${tile(pct(t.canc),'Cancellation rate',dpt(t.canc,l.canc,'down'))}
 ${tile(f0(t.lead)+' days','Avg lead time (kept bookings)',`was ${f0(l.lead)} days`)}${tile(f1(t.los),'Avg length of stay (nights)',`was ${f1(l.los)}`)}
 ${tile(km(t.lost),'Value of cancelled bookings',`${f1(t.lost/t.rev)}× realised revenue`)}${tile(pct(t.repeat),'Repeat guests',`was ${pct(l.repeat)}`)}</div>
 <div class="grid two" style="margin-top:12px"><div class="card"><h3>Room revenue by month</h3><div class="sub">Realised revenue of stayed nights · Jul 16–Jun 17 vs Jul 15–Jun 16${S!=='Resort Hotel'?' · City Hotel Jul–Aug 2015 incomplete in source':''}</div>${cols(M,'rev','revLY','This year','Last year',km)}</div>
 <div class="card"><h3>ADR by month</h3><div class="sub">Average rate of stayed nights</div>${lines(M.map(r=>r.m),[{n:'This year',c:'var(--series-1)',v:M.map(r=>r.adr),lab:f0(M[11].adr)},{n:'Last year',c:'var(--muted)',v:M.map(r=>r.adrLY),dash:1,lab:f0(M[11].adrLY)}],f0,Math.floor(Math.min(...M.map(r=>Math.min(r.adr,r.adrLY||r.adr)))/10)*10-10,Math.ceil(Math.max(...M.map(r=>Math.max(r.adr,r.adrLY)))/10)*10+10)}</div></div>
 <div class="card" style="margin-top:12px"><h3>Key findings &amp; what I would do</h3><div class="sub">Written from the numbers on this page</div><div class="fd">
 ${x.findings.map((f,i)=>`<div class="f ${i===x.findings.length-1?'warn':''}"><b>${f[0]}</b><p>${f[1]}</p><div class="a">→ ${f[2]}</div></div>`).join('')}</div></div>`},
pace:x=>{const C=D['City Hotel'].curve,R=D['Resort Hotel'].curve,labs=C.map(c=>c.d);
 return `<div class="grid two"><div class="card"><h3>Booking curve</h3><div class="sub">Share of final room nights already on the books, by days before arrival (uneven day steps · kept bookings, Jul 16–Jun 17)</div>
 ${lines(labs,[{n:'City Hotel',c:'var(--series-1)',v:C.map(c=>c.p)},{n:'Resort Hotel',c:'var(--series-2)',v:R.map(c=>c.p)}],p0,0,1,d=>d+' days before arrival')}</div>
 <div class="card"><h3>Lead-time bands</h3><div class="sub">${S==='All'?'Both hotels':S} · share of bookings, cancellation rate and ADR of kept bookings</div>
 ${tbl(x.lt,[['Lead time',r=>r.k],['Bookings',r=>f0(r.bookings)],['Share',r=>pct(r.share),1],['Cancelled',r=>pct(r.canc)],['ADR',r=>f1(r.adr)]],'share')}
 <p class="note">Last-minute bookings (0–7 days) are the most reliable: they almost never cancel.</p></div>
 <div class="card"><h3>ADR by day of week</h3><div class="sub">Stayed nights · ${S==='All'?'both hotels':S} · flat across the week: little weekend premium</div>${cols(x.dow,'adr',null,'ADR','',f0,200)}</div>
 <div class="card"><h3>Cancellation rate by lead time</h3><div class="sub">Share of bookings cancelled, by how far ahead they were made</div>${cols(x.lt.map(r=>({m:r.k,c:r.canc*100})),'c',null,'Cancelled %','',v=>v.toFixed(0)+'%',200)}</div></div>`},
mix:x=>{const tot=x.seg.reduce((s,r)=>s+r.rn,0),tc=x.chan.reduce((s,r)=>s+r.rn,0);
 return `<div class="card"><h3>Market segments</h3><div class="sub">${S==='All'?'Both hotels':S} · Jul 16–Jun 17 · revenue and nights of kept bookings, cancellation rate of all bookings</div>
 ${tbl(x.seg,[['Segment',r=>r.k],['Room revenue',r=>km(r.rev),1],['Room nights',r=>f0(r.rn)],['Share of nights',r=>pct(r.rn/tot)],['ADR',r=>f1(r.adr)],['Cancelled',r=>pct(r.canc)],['Avg lead',r=>f0(r.lead)+' d'],['Avg LOS',r=>f1(r.los)]],'rev')}</div>
 <div class="grid two" style="margin-top:12px"><div class="card"><h3>Distribution channels</h3><div class="sub">TA/TO = travel agents &amp; tour operators (incl. OTAs)</div>
 ${tbl(x.chan,[['Channel',r=>r.k],['Room nights',r=>f0(r.rn),1],['Share',r=>pct(r.rn/tc)],['ADR',r=>f1(r.adr)],['Cancelled',r=>pct(r.canc)]],'rn')}</div>
 <div class="card"><h3>Top 10 source markets</h3><div class="sub">Room nights of kept bookings (ISO country code)</div>
 ${tbl(x.countries,[['Country',r=>r.k],['Room nights',r=>f0(r.rn),1],['Share',r=>pct(r.share)],['ADR',r=>f1(r.adr)]],'rn')}</div></div>`},
cancel:x=>{const segs=[...new Set(x.heat.map(h=>h.s))],bands=x.lt.map(r=>r.k),steps=['--s100','--s250','--s400','--s550','--s700'];
 const cell=h=>{if(h.c===null)return `<td style="text-align:center;color:var(--muted)" data-tip="<b>${h.s} · ${h.b}</b><br>Too few bookings (${h.n})">–</td>`;const i=Math.min(4,Math.floor(h.c*5));
  return `<td data-tip="<b>${h.s} · ${h.b} days</b><br>Cancelled: ${pct(h.c)}<br>Bookings: ${f0(h.n)}" style="background:var(${steps[i]});color:${i>1?'#fff':'#0b0b0b'};text-align:center;border:2px solid var(--surface-1)">${p0(h.c)}</td>`};
 return `<div class="card wrap"><h3>Cancellation rate by segment and lead time</h3><div class="sub">${S==='All'?'Both hotels':S} · Jul 16–Jun 17 · darker = more cancellations · where to set deposits and overbooking</div>
 <table><tr><th>Segment</th>${bands.map(b=>`<th style="text-align:center">${b}</th>`).join('')}</tr>${segs.map(s=>`<tr><td>${s}</td>${bands.map(b=>cell(x.heat.find(h=>h.s===s&&h.b===b))).join('')}</tr>`).join('')}</table></div>
 <div class="grid two" style="margin-top:12px"><div class="card"><h3>Cancellation rate by arrival month</h3><div class="sub">Share of bookings cancelled · Jul 16–Jun 17</div>${cols(x.mon.map(r=>({m:r.m,c:r.canc*100})),'c',null,'Cancelled %','',v=>v.toFixed(0)+'%',220)}</div>
 <div class="card"><h3>Deposit type</h3><div class="sub">Cancellation rate by deposit policy</div>${tbl(x.dep,[['Deposit',r=>r.k],['Bookings',r=>f0(r.bookings),1],['Cancelled',r=>pct(r.canc)]],'bookings')}
 <p class="note"><b>Data-quality flag:</b> non-refundable bookings show close to 100% cancellation, which is not credible for a non-refundable rate. I would raise this with the data owner and keep these records out of policy decisions.</p></div></div>`},
method:x=>`<div class="card"><h3>Method &amp; data notes</h3><ul class="note">
 <li><b>Source:</b> Antonio, Almeida &amp; Nunes (2019), <i>Hotel booking demand datasets</i>, Data in Brief 22. Real, anonymised bookings of a city hotel and a resort hotel in Portugal, arrivals Jul 2015 – Aug 2017. Public dataset; no employer data used.</li>
 <li><b>Cleaning:</b> removed 1 negative-ADR and 1 extreme-ADR (5,400) record and 2 rows with undefined segment; ${f0(D.meta.rows)} bookings kept.</li>
 <li><b>Room revenue</b> = ADR × nights of non-cancelled stays, assigned to the month of each stayed night. <b>ADR</b> = average rate of stayed nights. Rates are shown in the source's currency units.</li>
 <li><b>Like-for-like:</b> headline KPIs compare Sep–Jun of both years, because City Hotel volumes for Jul–Aug 2015 are incomplete in the source (comparing full years would overstate growth).</li>
 <li><b>Booking curve:</b> share of final room nights whose booking date (arrival − lead time) was at least X days before arrival.</li>
 <li><b>Not shown:</b> occupancy and RevPAR need room inventory, which the dataset does not include; competitor (STR-style) benchmarks are not available either.</li>
 <li><b>Tools:</b> Python (pandas) for preparation, an HTML/SVG dashboard for presentation; the same model can be rebuilt in Power BI (Power Query + DAX).</li></ul></div>`};
function render(){const id=(location.hash||'#overview').slice(1),k=P[id]?id:'overview';
 document.getElementById('m').innerHTML=P[k](D[S]);document.getElementById('per').textContent=k==='overview'?'KPIs: Sep 2016–Jun 2017 vs Sep 2015–Jun 2016 (like-for-like)':'';
 document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('on',a.getAttribute('href')==='#'+k));
 document.querySelectorAll('#scope button').forEach(b=>b.classList.toggle('on',b.dataset.s===S))}
document.getElementById('scope').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;S=b.dataset.s;try{localStorage.setItem('hra-scope',S)}catch(e){}render()});
addEventListener('hashchange',render);render();
</script></body></html>"""
open(OUT, 'w', encoding='utf-8').write(HTML.replace('__DATA__', json.dumps(D, separators=(',', ':'))))
print('ok', OUT)
