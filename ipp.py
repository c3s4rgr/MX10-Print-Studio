import struct as s, io, threading, queue, asyncio, uuid, traceback
from http.server import BaseHTTPRequestHandler, HTTPServer
from PIL import Image, ImageOps
from mx10 import App, WIDTH
from papel import prepare
from calidad import config
import tempfile, subprocess, sys
from rutas import command
from pathlib import Path
URI='ipp://127.0.0.1:8631/ipp/print'
Q=queue.Queue(); jobs={}; nextid=0
I=lambda n:s.pack('>i',n)
def attr(tag,name,*vals):
    out=b''
    for n,v in enumerate(vals):
        k=name.encode() if n==0 else b''
        if isinstance(v,str):v=v.encode()
        elif isinstance(v,int):v=I(v)
        out+=bytes([tag])+s.pack('>H',len(k))+k+s.pack('>H',len(v))+v
    return out
A=attr
base=b'\x01'+A(0x47,'attributes-charset','utf-8')+A(0x48,'attributes-natural-language','es')
media='custom_56x80mm_56x80mm'
attrs=[(0x45,'printer-uri-supported',URI),(0x44,'uri-authentication-supported','none'),(0x44,'uri-security-supported','none'),(0x42,'printer-name','MX10 Printer'),(0x41,'printer-info','MX10 Printer'),(0x41,'printer-make-and-model','MX10 Thermal'),(0x45,'printer-uuid','urn:uuid:5b0bc153-f7f3-4f2c-b4d2-202610100010'),(0x23,'printer-state',3),(0x44,'printer-state-reasons','none'),(0x22,'printer-is-accepting-jobs',b'\x01'),(0x21,'queued-job-count',0),(0x21,'printer-up-time',1),(0x44,'ipp-versions-supported','1.1','2.0'),(0x23,'operations-supported',2,4,5,6,9,10,11),(0x47,'charset-configured','utf-8'),(0x47,'charset-supported','utf-8'),(0x48,'natural-language-configured','es'),(0x48,'generated-natural-language-supported','es','en'),(0x49,'document-format-default','image/pwg-raster'),(0x49,'document-format-supported','image/pwg-raster','application/pdf'),(0x44,'compression-supported','none'),(0x44,'media-supported',media),(0x44,'media-default',media),(0x44,'media-ready',media),(0x44,'sides-supported','one-sided'),(0x44,'sides-default','one-sided'),(0x22,'color-supported',b'\x00'),(0x44,'print-color-mode-supported','monochrome'),(0x44,'print-color-mode-default','monochrome'),(0x32,'printer-resolution-supported',I(203)+I(203)+b'\x03'),(0x32,'printer-resolution-default',I(203)+I(203)+b'\x03'),(0x32,'pwg-raster-document-resolution-supported',I(203)+I(203)+b'\x03'),(0x44,'pwg-raster-document-type-supported','sgray_8'),(0x33,'copies-supported',I(1)+I(1)),(0x21,'copies-default',1),(0x44,'job-creation-attributes-supported','document-format','media','copies','sides','print-color-mode','printer-resolution'),(0x44,'ipp-features-supported','ipp-everywhere')]
def parse(b):
    f=io.BytesIO(b); f.read(8); d={}; name=''
    while True:
        t=f.read(1)
        if not t:raise ValueError('IPP incompleto')
        if t==b'\x03':return d,f.read()
        if t[0]<16:continue
        n=s.unpack('>H',f.read(2))[0]; k=f.read(n)
        if k:name=k.decode()
        n=s.unpack('>H',f.read(2))[0]; d.setdefault(name,[]).append(f.read(n))
def pages(data):
    if data.startswith(b'%PDF'):
        import fitz
        with fitz.open(stream=data,filetype='pdf') as doc:
            for p in doc:
                pix=p.get_pixmap(matrix=fitz.Matrix(203/72,203/72),colorspace=fitz.csGRAY,alpha=False)
                yield Image.frombytes('L',(pix.width,pix.height),pix.samples)
        return
    if not data.startswith(b'RaS2'):raise ValueError('Formato no admitido')
    f=io.BytesIO(data[4:])
    def read(n):
        b=f.read(n)
        if len(b)!=n:raise ValueError('Raster truncado')
        return b
    while True:
        h=f.read(1796)
        if not h:return
        if len(h)!=1796:raise ValueError('Cabecera raster incompleta')
        u=lambda off:s.unpack_from('>I',h,off)[0]
        w,height,bpc,bpp,stride,order,cs=[u(x) for x in (372,376,384,388,392,396,400)]
        if not (0<w<=10000 and 0<height<=10000 and w*height<=30000000 and order==0 and bpp in (8,24) and bpc==8 and stride>=w*(bpp//8)):raise ValueError('Raster no compatible')
        pixel=bpp//8; rows=bytearray(); y=0
        while y<height:
            repeat=read(1)[0]+1; row=bytearray()
            while len(row)<stride:
                c=read(1)[0]
                if c<=127:row.extend(read(pixel)*(c+1))
                else:row.extend(read((257-c)*pixel))
            if len(row)!=stride or y+repeat>height:raise ValueError('Raster invalido')
            rows.extend(row[:w*pixel]*repeat); y+=repeat
        yield Image.frombytes('L' if pixel==1 else 'RGB',(w,height),bytes(rows)).convert('L')
class Motor:
    find=App.find; send=App.send
    def log(self,msg):print(msg,flush=True)
async def print_data(data):
    m=Motor()
    for im in pages(data):
        # Old cached 48-mm jobs remain usable; 56-mm jobs include side margins.
        physical=im.width>=416
        if config().get('vista_previa'):
            with tempfile.TemporaryDirectory() as td:
                src=Path(td)/'original.png'; dst=Path(td)/'resultado.png'; im.save(src)
                subprocess.run(command('--job',src,dst),check=True)
                if not dst.exists():
                    m.log('Trabajo cancelado en vista previa'); return
                with Image.open(dst) as result: out=result.copy()
        else: out=prepare(im,physical)
        if out is None:
            m.log('Pagina blanca omitida'); continue
        m.log(f'Papel: {im.height} filas originales; {out.height} filas finales (incluye margen)')
        await m.send(out)

def worker():
    while True:
        j,data=Q.get(); jobs[j]=5
        try:asyncio.run(print_data(data)); jobs[j]=9
        except Exception:jobs[j]=8;traceback.print_exc()
        finally:Q.task_done()
def jobattrs(j):return b'\x02'+A(0x21,'job-id',j)+A(0x45,'job-uri',URI+'/'+str(j))+A(0x23,'job-state',jobs[j])+A(0x44,'job-state-reasons','none' if jobs[j]!=8 else 'aborted-by-system')
class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        global nextid
        try:
            if self.headers.get('Transfer-Encoding','').lower()=='chunked':
                data=bytearray()
                while True:
                    n=int(self.rfile.readline().split(b';')[0],16)
                    if not n: self.rfile.readline();break
                    if len(data)+n>50000000:raise ValueError('Trabajo demasiado grande')
                    data.extend(self.rfile.read(n));self.rfile.read(2)
                b=bytes(data)
            else:
                n=int(self.headers.get('Content-Length','0'))
                if not 8<=n<=50000000:raise ValueError('Tamano invalido')
                b=self.rfile.read(n)
            op=s.unpack_from('>H',b,2)[0]; d,data=parse(b); body=base; status=0
            j=int.from_bytes(d.get('job-id',[b'\0'])[0],'big')
            if not j and 'job-uri' in d:j=int(d['job-uri'][0].split(b'/')[-1])
            if op==11:body+=b'\x04'+b''.join(A(*a) for a in attrs)
            elif op in (2,5):
                nextid+=1;j=nextid;jobs[j]=3
                if op==2:Q.put((j,data))
                body+=jobattrs(j)
            elif op==6 and j in jobs and jobs[j]==3:Q.put((j,data));body+=jobattrs(j)
            elif op==9 and j in jobs:body+=jobattrs(j)
            elif op==10:
                for j in jobs.copy():body+=jobattrs(j)
            elif op==4:pass
            elif op==8:status=0x0501
            else:status=0x0501
            res=b[:2]+s.pack('>H',status)+b[4:8]+body+b'\x03'
            self.send_response(200);self.send_header('Content-Type','application/ipp');self.send_header('Content-Length',str(len(res)));self.end_headers();self.wfile.write(res)
        except Exception:traceback.print_exc();self.send_error(400)
if __name__=='__main__':
    threading.Thread(target=worker,daemon=True).start(); print('MX10 IPP: '+URI+'\nMantenga esta ventana abierta.',flush=True);HTTPServer(('127.0.0.1',8631),Handler).serve_forever()
