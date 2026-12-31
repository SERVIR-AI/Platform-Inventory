"""Make the pictures small. Run after pictures.js."""
import glob,os
from PIL import Image,ImageChops
def trim(i,m=28):
    b=ImageChops.difference(i,Image.new('RGB',i.size,i.getpixel((2,i.height-3)))).getbbox()
    return i.crop((0,0,i.width,min(i.height,b[3]+m))) if b else i
for f in glob.glob(os.path.dirname(__file__)+'/pictures/*.png'):
    i=Image.open(f)
    if i.mode!='P': trim(i.convert('RGB')).quantize(160,dither=0).save(f,optimize=True)
