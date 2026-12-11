"""Sinh audio ElevenLabs cho bậc 5–7 (Chris = câu mẫu, Alice = giám khảo).

    python _src/gen_audio.py            # chạy thử: chỉ đếm, không gọi API
    python _src/gen_audio.py --yes      # sinh thật, dừng khi chạm --max-credits

Key đọc từ biến môi trường ELEVENLABS_API_KEY (hoặc biến User của Windows). Không ghi key ra đâu cả.
"""
import argparse,hashlib,json,os,subprocess,sys,time,urllib.error,urllib.request
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parent; OUT=ROOT/'audio'; MAN=HERE/'audio_manifest.json'
VOICES={'chris':'iP95p4xoKVk53GoZ742B','alice':'Xb7hH8MSUJpSbSDYk0k2'}
MODEL='eleven_v4'  # người dùng chọn model tốt nhất, hết credit thì để lần sau chạy tiếp
def api_key():
    if os.name=='nt':
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k: return winreg.QueryValueEx(k,'ELEVENLABS_API_KEY')[0]
        except OSError: pass
    return os.environ.get('ELEVENLABS_API_KEY','')
def name(voice,text): return f"{voice[0]}-{hashlib.sha1(f'{MODEL}|{voice}|{text}'.encode()).hexdigest()[:10]}.mp3"
def jobs():
    c=json.load(open(HERE/'parts.json',encoding='utf-8')); J=[]
    for t in c['p1']:
        for x in t['qs']: J.append((0,'alice',x['q']))
    for t in c['p3']:
        for x in t['qs']: J.append((0,'alice',x['q']))
    for t in c['p1']:
        for x in t['qs']: J.append((1,'chris',x['a']))
    for x in c['p2']: J.append((2,'chris',x['a']))
    for n in range(5):
        for t in c['p3']: J.append((3,'chris',t['qs'][n]['a']))
    return sorted(J,key=lambda j:j[0])
def tts(key,voice,text):
    body=json.dumps({'text':text,'model_id':MODEL,'language_code':'en','voice_settings':{'stability':0.5,'similarity_boost':0.75}}).encode()
    r=urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICES[voice]}?output_format=mp3_44100_128',data=body,headers={'xi-api-key':key,'Content-Type':'application/json'})
    with urllib.request.urlopen(r,timeout=180) as f: return f.read(),int(f.headers.get('character-cost') or 0)
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--yes',action='store_true'); ap.add_argument('--max-credits',type=int,default=100000); ap.add_argument('--limit',type=int,default=0); a=ap.parse_args()
    man=json.load(open(MAN,encoding='utf-8')) if MAN.exists() else {}
    spent=sum(v['credits'] for v in man.values()); todo=[j for j in jobs() if name(j[1],j[2]) not in man]
    print(f"da tao {len(man)} file, {spent} credit; con {len(todo)} file, {sum(len(j[2]) for j in todo)} ky tu",flush=True)
    for p in range(4):
        q=[j for j in todo if j[0]==p]; print('  nhom',p,len(q),'file',sum(len(j[2]) for j in q),'ky tu')
    if not a.yes: return
    key=api_key(); OUT.mkdir(exist_ok=True); n=0; het=0
    for p,v,t in todo:
        if a.limit and n>=a.limit: break
        if spent+len(t)*0.85>a.max_credits: print('cham tran credit, dung'); break
        for k in range(4):
            try: mp3,cost=tts(key,v,t); break
            except urllib.error.HTTPError as e:
                msg=e.read().decode('utf-8','replace')[:300]
                if e.code in(429,500,502,503): time.sleep(5*(k+1)); continue
                if 'quota' in msg:
                    het+=1; mp3=None
                    if het>=3: print('HET CREDIT, dung. Lan sau chay lai lenh nay la tiep tuc.'); return
                    break
                print('LOI',e.code,msg); return
            except Exception as e: time.sleep(4)
        else: print('bo qua',t[:40]); continue
        if mp3 is None: continue
        het=0; f=name(v,t); (OUT/f).write_bytes(mp3); man[f]={'voice':v,'text':t,'chars':len(t),'credits':cost}; spent+=cost; n+=1
        json.dump(man,open(MAN,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    print('xong',n,'file; tong credit',spent)
if __name__=='__main__': main()
