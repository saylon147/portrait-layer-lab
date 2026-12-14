import json,subprocess,concurrent.futures as cf,pathlib,hashlib
def get(t):
 name,url,sha=t
 p=pathlib.Path(name);p.parent.mkdir(exist_ok=True,parents=True)
 temp=name+".tmp"
 if p.exists():return True
 for n in range(4):
  r=subprocess.run(["curl.exe","-fsSL","--connect-timeout","20","--speed-time","50","--speed-limit","2048","-C","-","-o",temp,url+"?download=true&try="+str(n)])
  if r.returncode:continue
  if sha and hashlib.file_digest(open(temp,"rb"),"sha256").hexdigest()!=sha:
   print("hash failed",name,flush=True);continue
  pathlib.Path(temp).rename(p);print("ok",name,p.stat().st_size,flush=True);return True
 print("FAIL",name,flush=True)
tasks=[]
for key in ['model','depth']:
 d=json.load(open(key+'.json'));id=d['id']
 data=json.load(open(key+'-info.json'))
 for f in data["siblings"]:
  file=f["rfilename"]
  if file.startswith('.'):continue
  tasks.append((key+'/'+file,'https://huggingface.co/'+id+'/resolve/'+data['sha']+'/'+file,f.get("lfs",{}).get("sha256")))
 print(key,data['sha'],sum(f['size'] for f in data['siblings']),flush=True)
with cf.ThreadPoolExecutor(6) as pool:
 results=list(pool.map(get,sorted(tasks,key=lambda t:not t[0].endswith('safetensors'))))
if not all(results):raise SystemExit("Some model files failed to download. Check FAIL messages above.")

