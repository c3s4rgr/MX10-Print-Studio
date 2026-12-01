import tkinter as tk
from tkinter import ttk,messagebox,filedialog
from pathlib import Path
import json,sys
from PIL import Image,ImageTk,ImageOps
from calidad import config,ALG,DEFAULT
from papel import prepare,settings
from rutas import ROOT
q=config(); trim,margin=settings(); job=len(sys.argv)==4 and sys.argv[1]=='--job'
r=tk.Tk();r.title('MX10 Print Studio v1.0');r.geometry('1050x800');r.minsize(850,650)
left=ttk.Frame(r,padding=12);left.pack(side='left',fill='y'); right=ttk.Frame(r,padding=12);right.pack(side='left',fill='both',expand=True)
vars={k:(tk.BooleanVar(value=v) if isinstance(v,bool) else tk.IntVar(value=v) if isinstance(v,int) else tk.StringVar(value=v)) for k,v in q.items()}; m=tk.StringVar(value=str(margin));t=tk.BooleanVar(value=trim)
src=None;out=None;physical=False; pending=None
if job: src=Image.open(sys.argv[2]).convert('L');physical=src.width>=416

def values():return {k:v.get() for k,v in vars.items()}
def paper():
    mm=float(m.get())
    if not 0<=mm<=30:raise ValueError('Margen entre 0 y 30 mm')
    return t.get(),mm

def refresh():
    global out,pending
    pending=None
    if src is None:return
    try:
        out=prepare(src,physical,values(),paper())
        for label,im in [(original,src),(preview,out)]:
            if im is None:label.configure(image='',text='Página blanca');continue
            im=im.copy();im.thumbnail((310,460),Image.Resampling.NEAREST);label.photo=ImageTk.PhotoImage(im);label.configure(image=label.photo,text='')
        info.configure(text=f'Longitud raster: {out.height*25.4/203:.1f} mm (más avance del firmware)' if out else 'Página blanca omitida')
    except Exception as e:out=None;info.configure(text=str(e))
def schedule(*_):
    global pending
    if pending:r.after_cancel(pending)
    pending=r.after(250,refresh)
def load():
    global src,physical
    p=filedialog.askopenfilename(filetypes=[('Imágenes','*.png *.jpg *.jpeg *.bmp *.webp'),('PDF','*.pdf')]);
    if not p:return
    try:
        if p.lower().endswith('.pdf'):
            import fitz
            with fitz.open(p) as doc:
                pix=doc[0].get_pixmap(matrix=fitz.Matrix(203/72,203/72),colorspace=fitz.csGRAY,alpha=False);src=Image.frombytes('L',(pix.width,pix.height),pix.samples)
            physical=src.width>=416
        else:
            with Image.open(p) as im:
                im=ImageOps.exif_transpose(im).convert('RGBA');bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);src=bg.convert('L')
            physical=False
        refresh()
    except Exception as e:messagebox.showerror('MX10',str(e))
def save():
    try:
        tr,mm=paper()
        for name,data in [('calidad.json',values()),('papel.json',{'recortar':tr,'margen_mm':mm})]:
            p=ROOT/name;tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(data),encoding='utf-8');tmp.replace(p)
        return True
    except Exception as e:messagebox.showerror('MX10',str(e));return False
def reset():
    for k,v in DEFAULT.items():vars[k].set(v)
    m.set('5');t.set(True)

def export():
    refresh()
    if out is not None:
        p=filedialog.asksaveasfilename(defaultextension='.png',filetypes=[('PNG','*.png')]);
        if p:out.save(p)
def accept():
    refresh()
    if out is not None and save():out.save(sys.argv[3]);r.destroy()

ttk.Label(left,text='MX10 Print Studio',font=('Segoe UI',16,'bold')).pack(anchor='w')
for k,label,opts in [('algoritmo','Dithering',ALG),('intensidad','Intensidad térmica',['original','clara','normal','oscura','intensa']),('rotacion','Rotación (grados)',[0,90,180,270])]:
    ttk.Label(left,text=label).pack(anchor='w',pady=(10,0));ttk.Combobox(left,textvariable=vars[k],values=opts,state='readonly',width=25).pack(fill='x')
ttk.Label(left,text='Ajuste al papel').pack(anchor='w');ttk.Combobox(left,textvariable=vars['ajuste'],values=['Ajustar página','Ajustar contenido'],state='readonly').pack(fill='x')
mg=ttk.Frame(left);mg.pack(fill='x',pady=3)
for i,(k,label) in enumerate([('margen_izq','Izq.'),('margen_der','Der.'),('margen_sup','Sup.')]):
    ttk.Label(mg,text=label+' (mm)').grid(row=0,column=i);ttk.Spinbox(mg,from_=0,to=15,textvariable=vars[k],width=6).grid(row=1,column=i)
for k in ['brillo','contraste','nitidez']:
    ttk.Label(left,text=k.capitalize()+' (50 = original)').pack(anchor='w');tk.Scale(left,from_=0,to=100,orient='horizontal',variable=vars[k]).pack(fill='x')
ttk.Checkbutton(left,text='Invertir blanco y negro',variable=vars['invertir']).pack(anchor='w');ttk.Checkbutton(left,text='Recortar blanco final',variable=t).pack(anchor='w');ttk.Label(left,text='Margen inferior (mm)').pack(anchor='w');ttk.Spinbox(left,from_=0,to=30,textvariable=m,width=8).pack(anchor='w');ttk.Checkbutton(left,text='Vista previa desde Windows',variable=vars['vista_previa']).pack(anchor='w')
if not job:ttk.Button(left,text='Abrir imagen / PDF (primera página)',command=load).pack(fill='x',pady=4)
ttk.Button(left,text='Guardar PNG monocromo',command=export).pack(fill='x',pady=4)
ttk.Button(left,text='Imprimir esta página' if job else 'Guardar configuración',command=accept if job else lambda:save() and messagebox.showinfo('MX10','Configuración guardada')).pack(fill='x',pady=4)
ttk.Button(left,text='Restablecer valores',command=reset).pack(fill='x',pady=4)
if job:ttk.Button(left,text='Cancelar trabajo',command=r.destroy).pack(fill='x')
for v in [*vars.values(),m,t]:v.trace_add('write',schedule)
for i,caption in enumerate(['Original','Vista previa térmica (384 px)']):right.columnconfigure(i,weight=1);ttk.Label(right,text=caption).grid(row=0,column=i,pady=8)
original=ttk.Label(right,text='Abra un archivo');original.grid(row=1,column=0);preview=ttk.Label(right,text='Sin imagen');preview.grid(row=1,column=1);info=ttk.Label(right,text='Bobina 56 mm · área útil 48 mm · 203 DPI');info.grid(row=2,column=0,columnspan=2,pady=10);ttk.Label(right,text='La energía térmica no se puede simular con exactitud en pantalla.',wraplength=550).grid(row=3,column=0,columnspan=2)
refresh();r.mainloop()
