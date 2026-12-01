import sys, threading, traceback
from pathlib import Path
from rutas import ROOT, command
log=open(ROOT/'servidor.log','a',encoding='utf-8',buffering=1)
sys.stdout=sys.stderr=log
try:
    import ipp, pystray
    from PIL import Image, ImageDraw
    import os, subprocess
    server=ipp.HTTPServer(('127.0.0.1',8631),ipp.Handler)
    threading.Thread(target=ipp.worker,daemon=True).start()
    threading.Thread(target=server.serve_forever,daemon=True).start()
    im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im);d.rounded_rectangle((8,19,56,49),5,fill='#26845c');d.rectangle((17,5,47,23),fill='white',outline='#333333');d.rectangle((17,39,47,59),fill='white',outline='#333333')
    def stop(icon,item):
        server.shutdown();server.server_close();icon.stop()
    pystray.Icon('MX10',im,'MX10 - Servidor activo',menu=pystray.Menu(pystray.MenuItem('Abrir registro',lambda:os.startfile(str(ROOT/'servidor.log'))),pystray.MenuItem('Configuracion de impresion',lambda:subprocess.Popen(command('--config'))),pystray.MenuItem('Salir',stop))).run()
except Exception:
    traceback.print_exc()
