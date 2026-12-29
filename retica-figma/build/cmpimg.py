import json,os,sys
from PIL import Image,ImageChops
S=os.path.dirname(os.path.abspath(__file__)); D=sys.argv[1]
res=[]
for j in json.load(open(S+'/jobs.json')):
    a=Image.open(j['png']).convert('RGB'); f=S+'/'+D+'/'+j['id']+'.png'
    if not os.path.exists(f): res.append((999,j['id'],'manca'));continue
    b=Image.open(f).convert('RGB')
    if a.size!=b.size:
        if a.width>=b.width: a=a.resize(b.size,Image.LANCZOS)
    d=ImageChops.difference(a,b).convert('L').point(lambda v:255 if v>40 else 0)
    res.append((round(100*sum(1 for v in d.getdata() if v)/(d.width*d.height),3),j['id'],''))
res.sort(reverse=True); print(len(res),'peggiori:',res[:15]); print('sopra 0.5%:',sum(r[0]>0.5 for r in res))
