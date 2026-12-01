from rutas import ROOT
import time, json, asyncio, tkinter as tk, threading, traceback
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from bleak import BleakScanner, BleakClient
from calidad import settings as quality_settings, mono
WIDTH=384
WRITE='0000ae01-0000-1000-8000-00805f9b34fb'
NOTIFY='0000ae02-0000-1000-8000-00805f9b34fb'
def packet(op, data):
    crc=0
    for b in data:
        crc ^= b
        for _ in range(8): crc=((crc<<1) ^ (7 if crc&128 else 0))&255
    return b'\x51\x78'+bytes([op,0])+len(data).to_bytes(2,'little')+data+bytes([crc,255])
def rle_row(im,y):
    out=bytearray(); color=not bool(im.getpixel((0,y))); n=0
    for x in range(WIDTH):
        bit=not bool(im.getpixel((x,y)))
        if bit!=color or n==127:
            out.append((128 if color else 0)|n); color=bit; n=0
        n+=1
    out.append((128 if color else 0)|n)
    return bytes(out)
def job(im,compress=False,energy=None):
    im=im.convert('1')
    yield packet(0xa3,b'\0'); yield packet(0xa4,b'\x32')
    if energy is not None:
        yield packet(0xaf,energy.to_bytes(2,'little'))
        yield packet(0xbe,b'\x01')
    yield packet(0xa6,bytes.fromhex('aa551738445f5f5f44382c'))
    for y in range(im.height):
        row=bytearray(48)
        for x in range(WIDTH):
            if not im.getpixel((x,y)): row[x//8] |= 1<<(x%8)
        rle=rle_row(im,y) if compress else b""
        yield packet(0xbf,rle) if compress and len(rle)<48 else packet(0xa2,bytes(row))
    yield packet(0xa1,b'\x30\0'); yield packet(0xa6,bytes.fromhex('aa55170000000000000017')); yield packet(0xa3,b'\0')
class App:
    def __init__(self,root):
        self.root=root; self.device=None; self.busy=False
        root.title('MX10 Printer | v0.6'); root.geometry('610x460'); root.minsize(500,400)
        f=ttk.Frame(root,padding=18); f.pack(fill='both',expand=True)
        ttk.Label(f,text='MX10 Printer',font=('Segoe UI',22,'bold')).pack(anchor='w')
        ttk.Label(f,text='Windows 11 · Bluetooth directo · Prototipo').pack(anchor='w',pady=(0,14))
        self.buttons=[]
        for label,fn in [('1. Buscar y comprobar MX10',lambda:self.run(self.scan)),('2. Imprimir prueba',lambda:self.run(self.test)),('3. Imprimir imagen',self.choose)]:
            b=ttk.Button(f,text=label,command=fn); b.pack(fill='x',pady=4); self.buttons.append(b)
        self.logbox=tk.Text(f,height=12,wrap='word',state='disabled'); self.logbox.pack(fill='both',expand=True,pady=(12,0))
        self.log('Cierre Fun Print y Cat Printer Web antes de comenzar.')
    def log(self,msg):
        def update():
            self.logbox.config(state='normal'); self.logbox.insert('end',str(msg)+'\n'); self.logbox.see('end'); self.logbox.config(state='disabled')
        self.root.after(0,update)
    def run(self,fn):
        if self.busy:return
        self.busy=True
        for b in self.buttons:b.config(state='disabled')
        def worker():
            try: asyncio.run(fn())
            except Exception as e: self.log('ERROR: '+str(e)); (ROOT/'diagnostico.txt').write_text(traceback.format_exc(),encoding='utf-8')
            finally: self.root.after(0,self.done)
        threading.Thread(target=worker,daemon=True).start()
    def done(self):
        self.busy=False
        for b in self.buttons:b.config(state='normal')
    async def find(self):
        self.log('Buscando MX10 durante 10 segundos...')
        devices=await BleakScanner.discover(timeout=10,return_adv=True)
        matches=[d for d,a in devices.values() if 'MX10' in (a.local_name or d.name or '').upper()]
        if len(matches)!=1: raise RuntimeError(f'Se encontraron {len(matches)} MX10. Encienda solo una y vuelva a intentar.')
        self.log(f'Detectada: {matches[0].name} / {matches[0].address}'); return matches[0]
    async def scan(self):
        d=await self.find()
        async with BleakClient(d,timeout=20) as c:
            self.log('Conexión establecida.')
            for s in c.services:
                for ch in s.characteristics:self.log(f'{ch.uuid} : {", ".join(ch.properties)}')
            if not c.services.get_characteristic(WRITE):raise RuntimeError('No se encuentra el canal de impresión AE01.')
            self.log('Canal de impresión encontrado. Puede probar la impresión.')
    async def send(self,im):
        d=await self.find()
        async with BleakClient(d,timeout=20) as c:
            ch=c.services.get_characteristic(WRITE)
            if ch is None:raise RuntimeError('Canal AE01 no encontrado.')
            config=json.loads((ROOT/'velocidad.json').read_text(encoding='utf-8'))
            mode=config.get('perfil','normal')
            profiles={'directo':(0,244),'compatible':(.025,20),'normal':(.010,64),'rapido':(.005,128),'turbo':(.002,244),'adaptativo':(.002,244),'comprimido':(.002,244)}
            if mode not in profiles: raise ValueError('Perfil desconocido: '+str(mode))
            delay,limit=profiles[mode]
            props=ch.properties
            response='write' in props and (mode=='compatible' or 'write-without-response' not in props)
            if not response and 'write-without-response' not in props:raise RuntimeError('Canal no admite escritura.')
            optimized=mode in ('adaptativo','comprimido')
            if optimized or mode=='directo':
                await asyncio.sleep(1)
            mtu=c.mtu_size
            maximum=ch.max_write_without_response_size
            size=min(limit,max(20,mtu-3) if response and optimized else 20 if response else maximum)
            self.log(f'BLE: MTU={mtu}; max sin respuesta={maximum}; propiedades={props}')
            for service in c.services:
                for characteristic in service.characteristics:
                    self.log(f'GATT {characteristic.uuid}: {characteristic.properties}')
            ready=asyncio.Event(); ready.set(); rx=bytearray()
            def notify(_,data):
                self.log('RX: '+data.hex(' ')); rx.extend(data)
                while len(rx)>=8:
                    pos=rx.find(b'\x51\x78')
                    if pos<0:
                        del rx[:-1]; return
                    del rx[:pos]
                    if len(rx)<8:return
                    n=int.from_bytes(rx[4:6],'little')
                    if n>512: del rx[0]; continue
                    if len(rx)<n+8:return
                    frame=bytes(rx[:n+8]); del rx[:n+8]
                    if frame[3]==1 and frame[2]==0xae and n==1 and packet(0xae,frame[6:7])[-2:]==frame[-2:]:
                        if frame[6]&0x1f: ready.clear()
                        else: ready.set()
            
            if c.services.get_characteristic(NOTIFY):
                await c.start_notify(NOTIFY,notify)
            self.log(f'Perfil {mode}: {size} bytes, {delay*1000:g} ms, respuesta={response}')
            start=time.monotonic(); count=0; total=0; pending=bytearray()
            async def write(data):
                nonlocal count,total
                if optimized: await asyncio.wait_for(ready.wait(),timeout=20)
                await c.write_gatt_char(ch,data,response=response)
                count+=1; total+=len(data)
                await asyncio.sleep(delay)
            energy,contrast=quality_settings()
            self.log(f'Calidad: energia={energy}; contraste={contrast}')
            frames=list(job(im,mode=='comprimido',energy))
            self.log(f'Codificacion: {sum(p[2]==0xbf for p in frames)} filas RLE; {sum(len(p) for p in frames)} bytes')
            for p in frames:
                if mode=='compatible':
                    for i in range(0,len(p),20):await write(p[i:i+20])
                elif p[2] not in (0xa2,0xbf):
                    if pending:await write(bytes(pending));pending.clear()
                    for i in range(0,len(p),size):await write(p[i:i+size])
                else:
                    pending.extend(p)
                    while len(pending)>=size:
                        await write(bytes(pending[:size]));del pending[:size]
            if pending:await write(bytes(pending))
            elapsed=time.monotonic()-start
            self.log(f'Transmision: {im.height} filas, {total} bytes, {count} paquetes, {elapsed:.2f} s; {im.height/max(elapsed,.001):.1f} filas/s')
            await asyncio.sleep(2)
            self.log('Datos enviados. Compruebe el papel; el envio no garantiza la impresion.')
    async def test(self):
        im=Image.new('1',(WIDTH,144),1); d=ImageDraw.Draw(im)
        try: font=ImageFont.truetype('arial.ttf',24)
        except OSError:font=ImageFont.load_default()
        d.text((16,12),'MX10 - Windows 11',font=font,fill=0); d.text((16,48),'Prueba de impresion',font=font,fill=0)
        d.rectangle((16,85,367,110),outline=0,width=2)
        for x in range(20,365,12):d.line((x,89,x,106),fill=0,width=2)
        await self.send(im)
    def choose(self):
        path=filedialog.askopenfilename(filetypes=[('Imagenes','*.png *.jpg *.jpeg *.bmp')]);
        if path:self.run(lambda:self.image(path))
    async def image(self,path):
        with Image.open(path) as src:
            src=ImageOps.exif_transpose(src).convert('RGBA'); bg=Image.new('RGBA',src.size,'white'); bg.alpha_composite(src); im=bg.convert('L'); h=max(1,round(im.height*WIDTH/im.width))
            if h>1600:raise ValueError('Imagen demasiado larga para este prototipo (máximo 1600 filas).')
            im=mono(im.resize((WIDTH,h),Image.Resampling.LANCZOS)); out=Image.new('1',(WIDTH,h+32),255); out.paste(im,(0,0))
        await self.send(out)
if __name__=='__main__':
    root=tk.Tk(); App(root); root.mainloop()
