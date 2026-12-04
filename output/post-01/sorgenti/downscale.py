# porta i @2x a pixel esatti 1080 px (formato finale LinkedIn)
import glob,os
from PIL import Image
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','grafiche')
for f in glob.glob(D+'/hires/*@2x.png'):
    im=Image.open(f).convert('RGB'); im=im.resize((im.width//2,im.height//2),Image.LANCZOS)
    n=os.path.basename(f).replace('@2x',''); im.save(os.path.join(D,n),optimize=True); print(n,im.size)
