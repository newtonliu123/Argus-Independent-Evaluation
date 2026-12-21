"""Passive measurement only. Caller controls target state."""
import ctypes as c, os, re, time, json, sys, subprocess, argparse
from pathlib import Path
from datetime import datetime
from collections import defaultdict
from ctypes import wintypes as w
ROOT=Path(__file__).resolve().parents[1]

pdh,k,u=c.WinDLL('pdh'),c.WinDLL('kernel32'),c.WinDLL('user32')
P=c.c_void_p
U=c.c_uint32
ref=c.byref
class Val(c.Structure):
    _fields_=[('status',U),('value',c.c_double)]
class Item(c.Structure):
    _fields_=[('name',c.c_wchar_p),('v',Val)]
class Entry(c.Structure):
    _fields_=[('size',U),('cnt',U),('pid',U),('heap',c.c_size_t),('mid',U),('threads',U),('parent',U),('priority',c.c_int),('flags',U),('name',c.c_wchar*260)]
k.CreateToolhelp32Snapshot.restype=P
def procs():
    h=P(k.CreateToolhelp32Snapshot(2,0))
    a=Entry(); a.size=c.sizeof(a)
    t={}
    try:
        ok=k.Process32FirstW(h,ref(a))
        while ok:
            t[a.pid]=(a.parent,a.name.lower())
            ok=k.Process32NextW(h,ref(a))
        if not t: raise RuntimeError('Process list unavailable')
        return t
    finally: k.CloseHandle(h)
def related(t,name):
    ids={pid for pid,(par,n) in t.items() if n==name or name=='argus.exe' and n.startswith('argus')}
    while True:
        more={pid for pid,(par,n) in t.items() if par in ids}-ids
        if not more: return ids
        ids.update(more)
def collect(h):
    n=U(); sz=U()
    f=pdh.PdhGetFormattedCounterArrayW
    f(h,0x8200,ref(sz),ref(n),None)
    if not sz.value: return {}
    b=c.create_string_buffer(sz.value)
    if f(h,0x8200,ref(sz),ref(n),b): return {}
    return {a.name:a.v.value for a in (Item*n.value).from_buffer(b) if a.v.status in (0,1)}
class Counters:
    def __init__(self, v2=False):
        self.v2=v2
        self.q=P(); self.hs={}
        if pdh.PdhOpenQueryW(None,0,ref(self.q)): raise RuntimeError('PDH query failed')
        paths=dict(commit=r'\Memory\Committed Bytes',free=r'\Memory\Available Bytes',diskR=r'\PhysicalDisk(_Total)\Disk Read Bytes/sec',diskW=r'\PhysicalDisk(_Total)\Disk Write Bytes/sec',netR=r'\Network Interface(*)\Bytes Received/sec',netW=r'\Network Interface(*)\Bytes Sent/sec',engine=r'\GPU Engine(*)\Utilization Percentage',vram=r'\GPU Process Memory(*)\Dedicated Usage',shared=r'\GPU Process Memory(*)\Shared Usage')
        paths.update({key:'\\Process(*)\\'+v for key,v in dict(id='ID Process',cpu='% Processor Time',ws='Working Set',pws='Working Set - Private',private='Private Bytes',threads='Thread Count',handles='Handle Count',ioR='IO Read Bytes/sec',ioW='IO Write Bytes/sec').items()})
        for key,path in paths.items():
            if v2 and key=='id':continue
            if v2:path=path.replace('Process(*)','Process V2(*)')
            h=P()
            r=pdh.PdhAddEnglishCounterW(self.q,path,0,ref(h))
            if r: raise RuntimeError((path,hex(r&0xffffffff)))
            self.hs[key]=h
        self.prev=None
    def read(self,ids):
        if pdh.PdhCollectQueryData(self.q): raise RuntimeError('collect failed')
        a,b,d=c.c_ulonglong(),c.c_ulonglong(),c.c_ulonglong()
        if not k.GetSystemTimes(ref(a),ref(b),ref(d)): raise RuntimeError('system times')
        idle,tot=a.value,b.value+d.value
        out=dict(sysCPU=None,procs=len(ids),pids=sorted(ids))
        if self.prev and tot>self.prev[1]: out['sysCPU']=100*(1-(idle-self.prev[0])/(tot-self.prev[1]))
        self.prev=(idle,tot)
        data={key:collect(h) for key,h in self.hs.items()}
        if self.v2:
            data['id']={key:int(key.rsplit(':',1)[1]) for key in data['ws'] if ':' in key and key.rsplit(':',1)[1].isdigit()}
            out['v2']=1
            out['pidStats']={int(pid):{metric:data[metric].get(key) for metric in ('cpu','ws','pws','private','threads','handles','ioR','ioW')} for key,pid in data['id'].items() if pid in ids}
        for key in ('commit','free','diskR','diskW','netR','netW'):
            out[key]=sum(data[key].values()) if data[key] else None
        for prefix,pids in [('mon_', {os.getpid()}),('',ids)]:
            ns=[name for name,pid in data['id'].items() if pid in pids]
            for key in ('cpu','ws','pws','private','threads','handles','ioR','ioW'):
                out[prefix+key]=sum(data[key][m] for m in ns)/(os.cpu_count() if key=='cpu' else 1) if pids and len(ns)==len(pids) and all(m in data[key] for m in ns) else None
        for key in ('engine','vram','shared'):
            values=defaultdict(float)
            for inst,x in data[key].items():
                m=re.match(r'pid_(\d+)_(.+)',inst)
                if m and int(m[1]) in ids: values[m[2]]+=x
            out[key+'_instances']=len(data[key])
            out[key]=(max(values.values()) if key=='engine' else sum(values.values())) if values else None
            if key=='engine': out['engines']={n:v for n,v in values.items() if v>0}
        return out
def measure():
    """Passive sampler. No control over a running program or its windows."""
    import csv
    parser=argparse.ArgumentParser()
    parser.add_argument('target',choices=['native','argus','baseline'])
    parser.add_argument('--seconds',type=int,default=305)
    args=parser.parse_args()
    if args.seconds<1:parser.error('duration must be positive')
    output=ROOT/'local-only'
    output.mkdir(exist_ok=True)
    path=output/(args.target+datetime.now().strftime('-%Y%m%d-%H%M%S.csv'))
    q=Counters(v2=True)
    def ids():
        t=procs()
        native=related(t,'taskmgr.exe')
        argus=related(t,'argus.exe')
        if args.target=='native':
            if not native or argus:raise RuntimeError('Need Task Manager alone, with no Argus service')
            return native
        if args.target=='argus':
            if native or not argus:raise RuntimeError('Check target state')
            return argus
        if native or argus:raise RuntimeError('Need a clean baseline. Do not stop other tasks.')
        return set()
    group=ids()
    time.sleep(15)
    q.read(group)
    begin=prev=time.perf_counter()
    keys='elapsed dt sysCPU cpu ws pws private threads handles ioR ioW engine vram shared commit free diskR diskW netR netW procs mon_cpu mon_ws'.split()
    with path.open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys)
        w.writeheader()
        for index in range(1,args.seconds+1):
            time.sleep(max(0,begin+index-time.perf_counter()))
            current=ids()
            if current!=group:raise RuntimeError('Process group changed, inspect incomplete sample')
            info=q.read(group)
            now=time.perf_counter()
            info.update(elapsed=now-begin,dt=now-prev)
            w.writerow({k:info.get(k) for k in keys})
            prev=now
    print('Saved',path.name)
if __name__=='__main__':measure()
