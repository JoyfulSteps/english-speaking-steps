"""Gom mọi cụm/câu đã có sẵn audio giọng Jon (typing-app + hoc-quy-tac) thành _src/pool.json. Không tốn credit."""
import json,sys,re
from pathlib import Path
APP=Path(r"D:\English\typing-app"); HQT=Path(r"D:\English\luyen-phat-am\hoc-quy-tac"); HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(APP))
from backend.audio_store import tkey,say_of
its=json.load(open(APP/'data/items.json',encoding='utf-8'))['items']
ix=json.load(open(APP/'data/audio/index.json',encoding='utf-8'))['files']
pool={}
norm=lambda t:re.sub(r"[^a-z0-9' ]","",t.lower()).strip()
def add(t,v,path,src):
    k=norm(t)
    if not k or len(k.split())<2: return
    if k in pool:
        if v and not pool[k]['v']: pool[k]['v']=v
        return
    pool[k]={'t':t,'v':v or '','p':str(path).replace('\\','/'),'s':src}
m=json.load(open(HQT/'_src/audio_map.json',encoding='utf-8'))['jon']
for x in json.load(open(HQT/'practice.json',encoding='utf-8')):
    if x.get('vo')=='jon' and x['t'] in m: add(x['t'],x.get('v'),HQT/m[x['t']],'hqt:'+x['c'])
for x in json.load(open(HQT/'_src/echo.json',encoding='utf-8')):
    t=x['w'].replace(' | ',' ').replace('*','')
    if t in m: add(t,x.get('v'),HQT/m[t],'hqt:echo')
rank={'speak':0,'pron':1,'listen':2,'words':3}
def unit(i):
    s=i.get('source'); return (s.get('course'),s.get('unit')) if isinstance(s,dict) else (str(s),'')
for i in sorted(its,key=lambda i:rank.get(unit(i)[0],9)):
    c,u=unit(i)
    for f,t in (('text',say_of(i)),('ex',i.get('example'))):
        if not t or (c=='listen' and u in('L01','L02','L03')): continue
        e=ix.get(tkey(t))
        if e and 'el-jon' in e: add(t,i.get('meaning_vi') if f=='text' else '',APP/'data/audio'/e['el-jon'],f'{c}:{u}')
out=sorted(pool.values(),key=lambda x:(len(x['t'].split()),x['s'],x['t']))
for n,x in enumerate(out): x['id']=n
json.dump(out,open(HERE/'pool.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(out))
