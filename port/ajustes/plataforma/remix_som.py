#!/usr/bin/env python3
"""Som do menu HOME: a musica do encontro com o Lugia (na HeartGold, o Ho-Oh), com o grito dele, tocada a partir da ROM de cada pessoa.

    python3 remix_som.py ROM SAIDA.wav PASTA_DO_NDSPY PASTA_DO_BANNER3D

Toca a sequencia (SSEQ) com os instrumentos do jogo, no mesmo passo do DS (192 por segundo), e corta em 2,95 s: o
menu aceita ate 3. O resultado tem som do jogo: nao vai para o repositorio."""
import math
import struct
import sys
import wave

import numpy as np

R=32728
IDX=[-1,-1,-1,-1,2,4,6,8]*2
STEP=[min(32767,x) for x in [7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767]]
cache={}
def onda(w):
    if id(w) in cache: return cache[id(w)]
    d=bytes(w.data); t=int(w.waveType)
    if t==0: s=np.frombuffer(d,np.int8).astype(float)*256; ini=w.loopOffset*4
    elif t==1: s=np.frombuffer(d,'<i2').astype(float); ini=w.loopOffset*2
    else:
        p,i=struct.unpack_from('<hH',d); i=min(i&127,88); o=[]
        for b in d[4:]:
            for n in(b&15,b>>4):
                st=STEP[i]; q=st>>3
                if n&1:q+=st>>2
                if n&2:q+=st>>1
                if n&4:q+=st
                p=max(-32767,p-q) if n&8 else min(32767,p+q); i=max(0,min(88,i+IDX[n])); o.append(p)
        s=np.array(o,float); ini=(w.loopOffset-1)*8
    cache[id(w)]=(s/32768,bool(w.isLooped),max(0,ini)); return cache[id(w)]
db=lambda v:-723. if v<=0 else max(-723.,400*math.log10(v/127))
ATK=[0,1,5,14,26,38,51,63,73,84,92,100,109,116,123,127,132,137,143]
ata=lambda a:255-a if a<109 else ATK[127-a]
que=lambda d:65535 if d==127 else 15360 if d==126 else d*2+1 if d<50 else 7680//(126-d)
class T:
    def __init__(s,p): s.p=p;s.w=0;s.prog=0;s.vol=127;s.ex=127;s.pan=0;s.tr=0;s.b=0;s.br=2;s.nw=True;s.tie=False;s.pil=[];s.lp=[];s.md=s.mt=s.mdl=0;s.ms=16;s.mr=1;s.adsr=[None]*4;s.fim=False;s.v=[];s.po=False;s.pk=60;s.pt=0;s.sw=0
def toca(D, nome, seg):
    q=next(x for n,x in D.sequences if n==nome); e=bytes(q._eventsData); bk=D.banks[q.bankID][1]; av=set()
    ts=[T(0)]; tempo=120; cont=240; mv=127; N=round(R/192); L=int(seg*192); out=np.zeros((L*N,2))
    u24=lambda p:e[p]|e[p+1]<<8|e[p+2]<<16
    def vl(t):
        x=0
        while 1:
            b=e[t.p];t.p+=1;x=x<<7|b&127
            if b<128:return x
    for passo in range(L):
        while cont>=240:
            cont-=240
            for t in list(ts):
                for v in t.v:
                    if v['dur']>0:
                        v['dur']-=1
                        if v['dur']==0:v['rel']=True
                if t.fim: continue
                if t.w>0:
                    t.w-=1
                    if t.w>0: continue
                while t.w==0 and not t.fim:
                    c=e[t.p];t.p+=1
                    if c<128:
                        vel=e[t.p];t.p+=1;dur=vl(t);k=max(0,min(127,c+t.tr))
                        ins=bk.instruments[t.prog] if t.prog<len(bk.instruments) else None; nd=None
                        if ins is None: av.add(('sem instr',t.prog))
                        elif hasattr(ins,'noteDefinition'): nd=ins.noteDefinition
                        elif hasattr(ins,'regions'): nd=next((r.noteDefinition for r in ins.regions if k<=r.lastPitch),None)
                        elif 0<=k-ins.firstPitch<len(ins.noteDefinitions): nd=ins.noteDefinitions[k-ins.firstPitch]
                        if nd is not None and int(nd.type)==1:
                            w=D.waveArchives[bk.waveArchiveIDs[nd.waveArchiveIDID]][1].waves[nd.waveID]; s,lo,ini=onda(w)
                            a=[x if x is not None else y for x,y in zip(t.adsr,(nd.attack,nd.decay,nd.sustain,nd.release))]
                            sp=t.sw+((t.pk-k)*64 if t.po else 0); st=(t.pt*t.pt*abs(sp)>>11) if t.pt else dur*240/tempo
                            t.v.append(dict(s=s,lo=lo,ini=ini,f=w.sampleRate,k=k,base=nd.pitch,ph=0.,env=-92544,est=0,a=ata(a[0]),d=que(a[1]),su=db(a[2])*128,r=que(a[3]),vel=db(vel),pan=nd.pan-64,dur=dur if dur else -1,rel=False,n=0,lf=0,g=None,sp=sp,st=max(1,st)))
                        elif nd is not None: av.add(('tipo',str(nd.type)))
                        t.pk=k
                        if t.nw: t.w=dur
                    elif c==0x80:t.w=vl(t)
                    elif c==0x81:t.prog=vl(t)
                    elif c==0x93: ts.append(T(u24(t.p+1)));t.p+=4
                    elif c==0x94:t.p=u24(t.p)
                    elif c==0x95:t.pil.append(t.p+3);t.p=u24(t.p)
                    elif c==0xFD:t.p=t.pil.pop()
                    elif c==0xFE:t.p+=2
                    elif c==0xFF:t.fim=True
                    elif 0xB0<=c<=0xBD:t.p+=3
                    elif c in(0xE0,0xE1,0xE3):
                        x=e[t.p]|e[t.p+1]<<8;t.p+=2
                        if c==0xE1:tempo=x
                        elif c==0xE0:t.mdl=x
                        else:t.sw=x-65536 if x>32767 else x
                    elif c==0xFC:
                        if t.lp:
                            t.lp[-1][0]-=1
                            if t.lp[-1][0]==0:t.lp.pop()
                            else:t.p=t.lp[-1][1]
                    elif 0xC0<=c<=0xD6:
                        x=e[t.p];t.p+=1;sx=x-256 if x>127 else x
                        if c==0xC0:t.pan=x-64
                        elif c==0xC1:t.vol=x
                        elif c==0xC2:mv=x
                        elif c==0xC3:t.tr=sx
                        elif c==0xC4:t.b=sx
                        elif c==0xC5:t.br=x
                        elif c==0xC7:t.nw=bool(x)
                        elif c==0xC8 and x:av.add('tie')
                        elif c==0xC9:t.pk=x+t.tr;t.po=True
                        elif c==0xCA:t.md=x
                        elif c==0xCB:t.ms=x
                        elif c==0xCC:t.mt=x
                        elif c==0xCD:t.mr=x
                        elif c==0xCE:t.po=bool(x)
                        elif c==0xCF:t.pt=x
                        elif 0xD0<=c<=0xD3:t.adsr[c-0xD0]=x
                        elif c==0xD4:t.lp.append([x or 9**9,t.p])
                        elif c==0xD5:t.ex=x
                    else: av.add(hex(c)); t.fim=True
        cont+=tempo
        for t in ts:
            for v in t.v:
                if v['rel']: v['env']-=v['r']
                elif v['est']==0:
                    v['env']=-int(-v['env']*v['a']/256)
                    if v['env']==0:v['est']=1
                else: v['env']=max(v['su'],v['env']-v['d'])
                v['n']+=1; lf=0
                if v['n']>t.mdl:
                    v['lf']=(v['lf']+t.ms*64)%32768; lf=math.sin(v['lf']/32768*2*math.pi)*127*t.md*t.mr
                if v['env']<=-92544 and v['n']>1: v['ph']=None; continue
                pit=(v['k']-v['base'])*64+t.b*t.br/2+(lf*64/16384 if t.mt==0 else 0)+v['sp']*max(0,1-v['n']/v['st'])
                at=v['env']/128+v['vel']+db(t.vol)+db(t.ex)+db(mv)+db(q.volume)+(lf*60/16384 if t.mt==1 else 0)
                g=10**(max(-723,at)/200) if at>-723 else 0
                pn=max(0,min(127,64+v['pan']+t.pan+(lf*64/16384 if t.mt==2 else 0)))/127; alvo=np.array([1-pn,pn])*g
                ph=v['ph']+np.arange(N)*(v['f']*2**(pit/768)/R); s=v['s'];n=len(s)
                v['ph']=ph[-1]+(v['f']*2**(pit/768)/R)
                if v['lo']: ph=np.where(ph>=n,v['ini']+(ph-v['ini'])%(n-v['ini']),ph)
                i=np.minimum(ph.astype(int),n-1); j=i+1; j=np.where(j>=n,v['ini'] if v['lo'] else n-1,j); fr=ph-np.floor(ph)
                x=s[i]*(1-fr)+s[j]*fr
                if not v['lo']: x=np.where(ph<n-1,x,0); 
                g0=v['g'] if v['g'] is not None else alvo
                out[passo*N:(passo+1)*N]+=x[:,None]*(g0+(alvo-g0)*np.linspace(0,1,N)[:,None]); v['g']=alvo
                if not v['lo'] and v['ph']>=n: v['ph']=None
            t.v=[v for v in t.v if v['ph'] is not None]
    if av: print('  avisos',nome,av)
    return out
def grito(D, n):
    w=D.waveArchives[n][1].waves[0]; s,_,_=onda(w); x=np.interp(np.arange(0,len(s),w.sampleRate/R),np.arange(len(s)),s); return np.stack([x,x],1)*.5


def principal(rom, saida):
    from ndspy import soundArchive
    from nitrofs import parse_nitrofs
    dados = open(rom, 'rb').read()
    arq = next(f for f in parse_nitrofs(dados) if f['path'].endswith('gs_sound_data.sdat'))
    D = soundArchive.SDAT(dados[arq['offset']:arq['offset'] + arq['size']])
    hg = dados[12:16] == b'IPKE'
    som = toca(D, 'SEQ_GS_E_HOUOU' if hg else 'SEQ_GS_E_LUGIA', 3.2)
    som = som / np.abs(som).max()
    g = grito(D, 250 if hg else 249)[:int(1.82 * R)]
    n = int(.05 * R)
    g[-n:] *= (np.cos(np.linspace(0, np.pi, n))[:, None] + 1) / 2
    g[:60] *= np.linspace(0, 1, 60)[:, None]
    k = int(.95 * R)
    n = min(len(g), len(som) - k)
    som[k:k + n] += .8 * g[:n] / np.abs(g).max()
    som = som[:int(2.95 * R)]
    n = int(.35 * R)
    som[-n:] *= (np.cos(np.linspace(0, np.pi, n))[:, None] + 1) / 2
    som[:60] *= np.linspace(0, 1, 60)[:, None]
    som *= min(.13 / np.sqrt((som ** 2).mean()), .8 / np.abs(som).max())
    with wave.open(saida, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(R)
        w.writeframes((som * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    sys.path[:0] = sys.argv[3:5]
    principal(sys.argv[1], sys.argv[2])
