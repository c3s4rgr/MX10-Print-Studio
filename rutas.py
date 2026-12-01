import os, sys, json
from pathlib import Path
ROOT = Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'MX10 Print Studio' if getattr(sys,'frozen',False) else Path(__file__).resolve().parent
ROOT.mkdir(parents=True,exist_ok=True)
for name,data in {'calidad.json':{'intensidad':'normal','vista_previa':True},'papel.json':{'recortar':True,'margen_mm':5},'velocidad.json':{'perfil':'directo'}}.items():
    p=ROOT/name
    if not p.exists():p.write_text(json.dumps(data),encoding='utf-8')
def command(mode,*args):
    if getattr(sys,'frozen',False):return [sys.executable,mode,*map(str,args)]
    return [sys.executable,str(Path(__file__).with_name('studio.py')),mode,*map(str,args)]
