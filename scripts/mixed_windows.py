"""Optional single mixed phase. No application control, installation, or high-GPU pilot."""
import ctypes as c,threading,time,sys,os,zlib,subprocess,json,datetime
from measure_windows import Counters,procs,related,k,P,ref,ROOT
now=time.perf_counter
dedicated=False
MB=1<<20
PTX=b""".version 7.0
.target sm_80
.address_size 64
.visible .entry workload(.param .u64 p){
.reg .pred %p0;
.reg .b32 %r<6>;
.reg .f32 %f<3>;
.reg .b64 %rd<4>;
mov.u32 %r0,%ctaid.x;
mov.u32 %r1,%tid.x;
mad.lo.s32 %r2,%r0,256,%r1;
cvt.rn.f32.u32 %f1,%r2;
mov.u32 %r3,32768;
L: fma.rn.f32 %f1,%f1,0f3f7ffffe,0f3e800000;
add.s32 %r3,%r3,-1;
setp.gt.s32 %p0,%r3,0;
@%p0 bra L;
ld.param.u64 %rd0,[p];
mul.wide.u32 %rd1,%r2,4;
add.s64 %rd2,%rd0,%rd1;
st.global.f32 [%rd2],%f1;
ret;}
"""
def guard():
    ac=(c.c_ubyte*12)()
    if not k.GetSystemPowerStatus(ref(ac)) or ac[0]!=1:raise RuntimeError('AC required')
    m=(c.c_ulonglong*8)()
    m[0]=64
    if not k.GlobalMemoryStatusEx(ref(m)):raise RuntimeError('memory')
    if m[2]<1750*MB or m[4]<1800*MB:raise RuntimeError(('headroom',m[2]//MB,m[4]//MB))
    return m[2]//MB,m[4]//MB
def graphics():
    raw=subprocess.check_output([os.path.join(os.environ['SystemRoot'],'System32','nvidia-smi.exe'),'-i','0','--query-gpu=temperature.gpu,utilization.gpu,memory.free,power.draw,clocks.sm','--format=csv,noheader,nounits'],creationflags=0x08000000,timeout=5)
    temp,gpu,free,power,clock=map(float,raw.strip().split(b','))
    if temp>=81 or free<1024:raise RuntimeError(('GPU margin',temp,free))
    return dict(temp=temp,gpu=gpu,free=free,power=power,clock=clock)
def low():
    if not k.SetThreadPriority(P(-2),-2):raise RuntimeError('priority')
def cpu(i,stop,counts,errors):
    try:
        low()
        buf=bytes(range(256))*1024
        while not stop.is_set():
            zlib.compress(buf,3)
            counts[i]+=1
    except Exception as e:errors.append(str(e));stop.set()
def gpu(stop,counts,errors,budget):
    ctx=P()
    try:
        d=c.WinDLL(os.path.join(os.environ['SystemRoot'],'System32','nvcuda.dll'))
        def api(fn,*a):
            rc=getattr(d,fn)(*a)
            if rc:raise RuntimeError((fn,rc))
        api('cuInit',0)
        dev=c.c_int()
        api('cuDeviceGet',ref(dev),0)
        api('cuCtxCreate_v2',ref(ctx),4,dev)
        m,f,buf,stream=P(),P(),P(),P()
        api('cuModuleLoadData',ref(m),PTX)
        api('cuModuleGetFunction',ref(f),m,b'workload')
        api('cuMemAlloc_v2',ref(buf),c.c_size_t(MB))
        api('cuStreamCreateWithPriority',ref(stream),1,0)
        args=(P*1)(c.addressof(buf))
        while not stop.is_set():
            start=now()
            until=start+(0.021 if dedicated else 0.022)
            while now()<until and not stop.is_set():
                n=3 if dedicated else 1
                for _ in range(n):api('cuLaunchKernel',f,256 if dedicated else 1024,1,1,256,1,1,0,stream,args,None)
                api('cuStreamSynchronize',stream)
                counts[-1]+=n
            budget[1]+=now()-start
            stop.wait(budget[0])
        api('cuStreamDestroy_v2',stream)
        api('cuMemFree_v2',buf)
        api('cuModuleUnload',m)
    except Exception as e:errors.append(str(e));stop.set()
    finally:
        if ctx:d.cuCtxDestroy_v2(ctx)

def main():
    if sys.argv[1:] not in (['--run','on'],['--run','off']):
        print('Optional 320 s mixed workload. Review REPRODUCTION.md and code first.')
        return
    if os.cpu_count()<32 or not sys.platform.startswith('win') or c.sizeof(P)!=8:
        raise RuntimeError('Study-sized x64 Windows hosts only')
    a,b=guard()
    g=graphics()
    if a<3760 or b<3800 or g['gpu']>25 or g['temp']>70:
        raise RuntimeError('Insufficient spare capacity')
    def targets():
        t=procs()
        ids=related(t,'argus.exe')
        names={t[i][1] for i in ids}
        if 'argus-service.exe' not in names or related(t,'taskmgr.exe'):
            raise RuntimeError('Use only on an existing service configuration')
        if (len(ids)>1)!=(sys.argv[-1]=='on'):raise RuntimeError('Check application state')
        return ids
    ids=targets()
    out=ROOT/'local-only'
    out.mkdir(exist_ok=True)
    f=out/datetime.datetime.now().strftime('phase-%Y%m%d-%H%M%S.jsonl')
    stop=threading.Event()
    errors=[];workers=[];chunks=[];counts=[0]*17;budget=[.020,0.]
    try:
        for i in range(25):
            guard()
            chunks.append(bytearray(64*MB))
            c.memset(c.addressof(c.c_ubyte.from_buffer(chunks[-1])),90,64*MB)
        for i in range(-1,16):
            target,args=(gpu,(stop,counts,errors,budget)) if i==-1 else (cpu,(i,stop,counts,errors))
            w=threading.Thread(target=target,args=args,daemon=True)
            w.start();workers.append(w)
        q=Counters(v2=True)
        begin=now();high=0
        with f.open('x') as stream:
            for idx in range(321):
                stop.wait(max(0,begin+idx-now()))
                if errors:raise RuntimeError(errors)
                a,b=guard()
                if targets()!=ids:raise RuntimeError('Unexpected process change')
                if idx%3==0:
                    g=graphics()
                    budget[0]=.100 if g['temp']>=78 else (.045 if g['temp']>=76 else .020)
                r=q.read(ids)
                if idx>3 and (r['sysCPU'] or 0)>93:high+=1
                else:high=0
                if high>=5:raise RuntimeError('CPU busy')
                item={k:r[k] for k in ['cpu','sysCPU','pws','private','vram','engine','free','handles']}
                item.update(steady=idx>15,elapsed=now()-begin,cumulativeCPU=sum(counts[:-1]),cumulativeGPU=counts[-1],board=g if idx%3==0 else None)
                print(json.dumps(item),file=stream,flush=True)
    finally:
        stop.set();chunks.clear()
        for w in workers:w.join(5)
if __name__=='__main__':main()
