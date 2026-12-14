"""Read exported PSD from disk. Preserve each layer's canvas coordinates and draw order."""
import sys,json,html,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from psd_tools import PSDImage
out=Path(sys.argv[1])
file,=[p for p in out.glob('*.psd') if not p.stem.endswith('_depth')]
psd=PSDImage.open(file)
folder=out/'parts'
folder.mkdir(exist_ok=True)
original=Image.open(out/file.stem/'src_img.png').convert('RGBA')
assert original.size==psd.size
layers=[]
composite=Image.new('RGBA',psd.size)
bare=composite.copy()
eyes=composite.copy()
for i,layer in enumerate(psd):
    img=layer.topil().convert('RGBA')
    name=layer.name
    if not img.getbbox():raise ValueError('empty '+name)
    path='parts/%02d_%s.png'%(i,name.replace(' ','_'))
    xy=layer.left,layer.top
    canvas=Image.new('RGBA',psd.size)
    canvas.alpha_composite(img,xy)
    canvas.save(out/path)
    composite.alpha_composite(canvas)
    if 'front hair' not in name: bare.alpha_composite(canvas)
    if 'irides' not in name: eyes.alpha_composite(canvas)
    layers.append(dict(name=name,file=path,bounds=list(layer.bbox),order=i))
    print(i,name,layer.bbox)
assert len(layers)>1
(out/'layers.json').write_text(json.dumps(dict(canvas=psd.size,layers=layers),indent=2),encoding='utf8')
composite.save(out/'Composite.png')
bare.save(out/'WithoutFrontHair.png')
eyes.save(out/'WithoutIrises.png')
bg='#20283d'
try:
    font=ImageFont.truetype('arial.ttf',18)
except OSError:
    font=ImageFont.load_default(size=18)
def card(board,img,title,x,y,w,h):
    d=ImageDraw.Draw(board)
    d.rectangle((x+2,y+2,x+w-3,y+h-3),fill=bg)
    d.text((x+12,y+9),title,fill='#e8eefe',font=font)
    im=img.copy()
    im.thumbnail((w-14,h-42),Image.Resampling.LANCZOS)
    board.paste(im,(x+(w-im.width)//2,y+35+(h-40-im.height)//2),im)
board=Image.new('RGB',(1200,math.ceil(len(layers)/5)*220),'#10172a')
for i,l in enumerate(layers):
    im=Image.open(out/l['file'])
    card(board,im.crop(im.getbbox()),str(i)+'  '+l['name'],i%5*240,i//5*220,240,220)
board.save(out/'Parts.png')
board=Image.new('RGB',(1320,820),'#10172a')
for i,(im,title) in enumerate(zip([original,composite,bare,eyes],['Input','PSD reassembled','Front hair hidden','Irises hidden'])):
    card(board,im.crop(original.getbbox()),title,i*330,0,330,464)
    card(board,im.crop(tuple(round(t*psd.width) for t in (.335,.105,.674,.444))),'Detail',i*330,464,330,356)
board.save(out/'Compare.png')
buttons=''.join(f'<label><input type="checkbox" checked data-id="p{i}">{html.escape(l["name"])}</label>' for i,l in reversed(list(enumerate(layers))))
images=''.join(f'<img id="p{i}" src="{l["file"]}">' for i,l in enumerate(layers))
(out/'Preview.html').write_text('''<!doctype html><meta charset="utf-8"><title>See-through · PSD</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
*{box-sizing:border-box}
body{--panel:clamp(150px,25vw,238px);margin:0;height:100vh;height:100dvh;display:flex;align-items:center;justify-content:center;background:#10172a;color:#edf3ff;font:14px system-ui}
main{position:relative;flex:none;width:min(calc(100vw - var(--panel)),100dvh);aspect-ratio:1;background:#20283d}
img{position:absolute;width:100%;inset:0}
aside{width:var(--panel);height:100%;display:flex;flex-direction:column;background:#182139;border-left:1px solid #34405b}
header{padding:12px 8px;display:grid;grid-template-columns:1fr 1fr;gap:6px;border-bottom:1px solid #34405b}
b{grid-column:1/-1;padding:0 4px 4px}
section{overflow-y:auto;min-height:0;padding:4px;scrollbar-color:#506284 #182139}
label{display:flex;align-items:center;gap:7px;padding:5px;cursor:pointer;border-radius:4px;overflow-wrap:anywhere}
input{accent-color:#95ccfc;width:16px;height:16px;flex:none;margin:0}
button{padding:6px 0;background:#293958;color:inherit;border:1px solid #415678;border-radius:5px;cursor:pointer;font-size:13px}
label:hover,button:hover{background:#354969}
</style>
<main>'''+images+'''</main><aside><header><b>PSD · 图层开关</b><button onclick="allLayers(true)">全部显示</button><button onclick="allLayers(false)">全部隐藏</button></header><section>'''+buttons+'''</section></aside>
<script>function toggle(box){document.getElementById(box.dataset.id).hidden=!box.checked}
document.onchange=e=>toggle(e.target);function allLayers(state){document.querySelectorAll('input').forEach(b=>{b.checked=state;toggle(b)})}</script>''',encoding='utf8')

