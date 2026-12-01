import json
from pathlib import Path
from PIL import Image, ImageEnhance
from rutas import ROOT
ENERGY={'original':None,'clara':8000,'normal':12000,'oscura':15000,'intensa':17500}
DEFAULT={'intensidad':'normal','contraste':50,'brillo':50,'nitidez':50,'algoritmo':'Floyd-Steinberg','vista_previa':True,'rotacion':0,'invertir':False,'ajuste':'Ajustar página','margen_izq':0,'margen_der':0,'margen_sup':0}
def config():
    return {**DEFAULT,**json.loads((ROOT/'calidad.json').read_text(encoding='utf-8'))}
def settings():
    d=config(); return ENERGY[d['intensidad']],d['contraste']
K={'Atkinson':(8,[(1,0,1),(2,0,1),(-1,1,1),(0,1,1),(1,1,1),(0,2,1)]),'Jarvis-Judice-Ninke':(48,[(1,0,7),(2,0,5),(-2,1,3),(-1,1,5),(0,1,7),(1,1,5),(2,1,3),(-2,2,1),(-1,2,3),(0,2,5),(1,2,3),(2,2,1)]),'Stucki':(42,[(1,0,8),(2,0,4),(-2,1,2),(-1,1,4),(0,1,8),(1,1,4),(2,1,2),(-2,2,1),(-1,2,2),(0,2,4),(1,2,2),(2,2,1)]),'Burkes':(32,[(1,0,8),(2,0,4),(-2,1,2),(-1,1,4),(0,1,8),(1,1,4),(2,1,2)]),'Sierra':(32,[(1,0,5),(2,0,3),(-2,1,2),(-1,1,4),(0,1,5),(1,1,4),(2,1,2),(-1,2,2),(0,2,3),(1,2,2)])}
ALG=['Automático','Sin dithering','Floyd-Steinberg',*K,'Bayer']
def mono(im,q=None):
    q=config() if q is None else q
    im=im.convert('L'); c=q['contraste']; b=q['brillo']; n=q['nitidez']
    if b!=50:im=ImageEnhance.Brightness(im).enhance(2**((b-50)/50))
    if n!=50:im=ImageEnhance.Sharpness(im).enhance(n/50)
    if c!=50:im=im.point([round(255*(x/255)**(2**((c-50)/50))) for x in range(256)])
    if q.get('invertir'):im=im.point(lambda x:255-x)
    a=q['algoritmo']; w,h=im.size
    if a=='Automático':
        hist=im.histogram(); a='Sin dithering' if sum(hist[16:240])<w*h*.03 else 'Floyd-Steinberg'
    if a=='Sin dithering':return im.convert('1',dither=Image.Dither.NONE)
    if a=='Floyd-Steinberg':return im.convert('1')
    if a=='Bayer':
        mat=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
        out=bytes(255 if v>(mat[(i//w)%4][i%w%4]+.5)*16 else 0 for i,v in enumerate(im.tobytes()))
    else:
        div,k=K[a]; rows=[list(map(float,im.crop((0,y,w,y+1)).tobytes())) for y in range(min(3,h))]; out=bytearray()
        for y in range(h):
            for x in range(w):
                old=rows[0][x]; val=255 if old>=128 else 0; out.append(val); err=(old-val)/div
                for dx,dy,weight in k:
                    if 0<=x+dx<w and dy<len(rows): rows[dy][x+dx]+=err*weight
            rows.pop(0)
            if y+3<h:rows.append(list(map(float,im.crop((0,y+3,w,y+4)).tobytes())))
    return Image.frombytes('L',(w,h),bytes(out)).convert('1',dither=Image.Dither.NONE)
