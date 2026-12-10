import glob,os,sys
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
for f in sorted(glob.glob(R+'/_tmp/hires/retica_*@2x.png')):
    n=os.path.basename(f).replace('@2x','')
    if n.endswith('_mockup-feed.png'): continue
    im=Image.open(f).convert('RGB'); im=im.resize((im.width//2,im.height//2),Image.LANCZOS)
    im.save(os.path.join(R,'grafiche',n),optimize=True)
print('ok')
