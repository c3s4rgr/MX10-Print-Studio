import json
from calidad import mono
from PIL import Image, ImageOps
from rutas import ROOT

def settings():
    d=json.loads((ROOT/'papel.json').read_text(encoding='utf-8'))
    return bool(d.get('recortar',True)), max(0,min(30,float(d.get('margen_mm',5))))

def prepare(im, physical=False, q=None, paper=None):
    from calidad import config
    q=config() if q is None else q
    im=im.convert('L')
    if q.get('rotacion'): im=im.rotate(q['rotacion'],expand=True,fillcolor=255)
    dots=lambda mm: round(float(mm)*203/25.4)
    left,right,top=[max(0,dots(q.get(k,0))) for k in ('margen_izq','margen_der','margen_sup')]
    w=384-left-right
    if w<32: raise ValueError('Márgenes laterales demasiado grandes')
    # Fit the complete incoming page inside the printable width, never crop sides.
    if q.get('ajuste')=='Ajustar contenido':
        box=ImageOps.invert(im).getbbox()
        if box: im=im.crop((box[0],0,box[2],im.height))
    h=max(1,round(im.height*w/im.width))
    im=mono(im.resize((w,h),Image.Resampling.LANCZOS),q)
    trim,mm=settings() if paper is None else paper
    box=ImageOps.invert(im.convert('L')).getbbox()
    if trim:
        if box is None:return None
        im=im.crop((0,0,w,box[3]))
    out=Image.new('1',(384,top+im.height+dots(mm)),255)
    out.paste(im,(left,top));return out
