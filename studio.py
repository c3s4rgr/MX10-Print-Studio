import sys, traceback
from rutas import ROOT

def main():
    if '--job' in sys.argv or '--config' in sys.argv:
        import configuracion
    else:
        import residente

if __name__=='__main__':
    try:main()
    except Exception:
        with open(ROOT/'servidor.log','a',encoding='utf-8') as f:traceback.print_exc(file=f)
        raise
