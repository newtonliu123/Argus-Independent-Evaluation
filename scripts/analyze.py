"""Regenerate the published benchmark tables and charts from de-identified CSVs. Standard library only."""
from pathlib import Path
from collections import defaultdict
from statistics import mean,median
import csv,math,html
root=Path(__file__).resolve().parents[1]
out=root/'figures'
out.mkdir(exist_ok=True)
def read(name):
    with (root/'data'/name).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def vals(rows,k,scale=1):return [float(x[k])/scale for x in rows if x[k]!='']
def pct(x,p):return sorted(x)[math.ceil(len(x)*p)-1]
def fmt(v):return '' if v is None else f'{v:.6f}'
def table(name,rows):
    with (out/name).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow(r)
cases=defaultdict(list)
counts=defaultdict(int)
for x in read('measurements.csv'):
    counts[x['run']]+=1
    if x['included']=='1':cases[x['case']].append(x)
for r in read('runs.csv'):assert counts[r['run']]==int(r['samples'])
assert len(cases['J+'])==3610
for k in 'A B C E D+ E+ F+ G+ H+ K+'.split():assert len(cases[k])==915
phases=defaultdict(list)
jobs={x['run'] for x in read('load-runs.csv') if x['workload']=='mixed' and x['outcome']=='complete'}
for x in read('load.csv'):
    if x['run'] in jobs and x['steady']=='1':
        phases[x['phase']].append(x)
        cases['I+' if x['phase'].endswith('on') else 'I_control'].append(x)
assert len(phases)==6 and all(len(a)==305 and sum(vals(a,'dt'))>=300 for a in phases.values())
summary=[];mib=2**20
for case,rows in cases.items():
    for k in 'cpu sysCPU ws pws private engine vram shared threads handles procs commit free ioR ioW diskR diskW netR netW mon_cpu mon_ws dt read_ms'.split():
        scale=mib if k in 'ws pws private vram shared commit free mon_ws'.split() else 1
        a=vals(rows,k,scale)
        if not a:continue
        integral=sum(float(x[k])*float(x['dt']) for x in rows if x.get(k) and x.get('dt'))/mib if k in 'ioR ioW diskR diskW netR netW'.split() else None
        summary.append(dict(case=case,metric=k,rows=len(rows),valid=len(a),mean=fmt(mean(a)),median=fmt(median(a)),p95=fmt(pct(a,.95)),peak=fmt(max(a)),minimum=fmt(min(a)),end_minus_start=fmt(a[-1]-a[0]),estimated_MiB=fmt(integral)))
table('statistics.csv',summary)
throughput=[]
for n in '123':
    for metric in ('cpuOps','gpuOps'):
        rates=[sum(vals(phases[n+suffix],metric))/sum(vals(phases[n+suffix],'dt')) for suffix in ('off','on')]
        throughput.append(dict(pair=n,work=metric,off_per_sec=fmt(rates[0]),on_per_sec=fmt(rates[1]),percent_change=fmt(100*(rates[1]/rates[0]-1))))
table('throughput.csv',throughput)
def label(x,y,s,size=16,fill='#183752',bold=False):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{700 if bold else 400}">{html.escape(s)}</text>'
def save(name,title,H,parts):
    content=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="{H}" viewBox="0 0 1020 {H}" font-family="Segoe UI, Arial, sans-serif" role="img"><title>{html.escape(title)}</title>', '<rect width="100%" height="100%" fill="#f6f9fb"/>',label(30,42,title,24,bold=True),*parts,'</svg>']
    (out/name).write_text('\n'.join(content)+'\n','utf8')
labels={'B':'Task Manager · visible','D+':'Argus · visible','C':'Task Manager · minimized','E+':'Argus · tray','F+':'Argus · tray + history','G+':'Argus · MCP idle','H+':'Argus · MCP queries','InstalledGPU':'Installed · GPU rendering','Installed':'Installed · software rendering','InstalledReplaced':'Installed · replacement on'}
p=[label(30,74,'Means on one laptop. Each metric has its own zero-based scale. Minimized and tray states differ.',16),label(300,113,'CPU · % of all cores',15,bold=True),label(545,113,'Private working set · MiB',15,bold=True),label(790,113,'Dedicated GPU · MiB',15,bold=True)]
y=154
for k,title in labels.items():
    if k not in cases:continue
    shade='#3755ae' if k in ('B','C') else '#00796e'
    p.append(label(30,y,title,16,shade,True))
    for x,metric,scale,limit,dec in [(300,'cpu',1,.5,3),(545,'pws',mib,120,1),(790,'vram',mib,250,1)]:
        v=mean(vals(cases[k],metric,scale))
        p.extend([f'<rect x="{x}" y="{y-17}" height="18" width="150" rx="3" fill="#dfe8ee"/>',f'<rect x="{x}" y="{y-17}" height="18" width="{150*min(v/limit,1):.2f}" rx="2" fill="{shade}"/>',label(x+160,y,f'{v:.{dec}f}',16,shade,True)])
    y+=46
    if k in ('D+','H+'):y+=12
p.append(label(30,y+6,'Argus 0.9.1 · Service included for all Argus rows. No subtraction of system baselines.',15))
save('comparison.svg','Windows Task Manager and Argus 0.9.1',y+32,p)
a=cases['J+']
p=[label(30,72,'One 3,610-second run. Each point averages up to 30 samples. Vertical axes are cropped.',16)]
for j,(metric,title,scale) in enumerate([('private','Private bytes · MiB',mib),('pws','Private working set · MiB',mib),('handles','Handles · count',1)]):
    series=[mean(vals(a[i:i+30],metric,scale)) for i in range(0,len(a),30)]
    lo,hi=min(series),max(series);m=max((hi-lo)*.12,.2);lo-=m;hi+=m
    y=120+181*j
    p.append(label(30,y,title,16,bold=True))
    for v in [hi,(hi+lo)/2,lo]:
        h=y+18+100*(hi-v)/(hi-lo)
        p.extend([f'<path d="M110 {h}H975" stroke="#d4e1e8"/>',label(30,h+5,f'{v:,.1f}',14)])
    pts=' '.join(f'{110+865*i*30/len(a):.1f},{y+18+100*(hi-v)/(hi-lo):.1f}' for i,v in enumerate(series))
    p.append(f'<polyline points="{pts}" stroke="#00796e" fill="none" stroke-width="2.4"/>')
    for t in range(0,61,15):p.append(label(102+t*865/60,y+141,str(t),14))
p.append(label(30,663,'Minutes since steady-state sampling began. Working-set trimming is distinct from a release of private bytes.',15))
save('long-run.svg','Tray stability · service included',686,p)
print('Verified counts. Included measurement rows:',sum(map(len,cases.values())),'including six mixed-load phases')
