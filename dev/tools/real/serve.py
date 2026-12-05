import pathlib as _pl;RAIZ=str(_pl.Path(__file__).resolve().parents[2])
import http.server,os
B=RAIZ
SAIDA=B+'/deploy' if _pl.Path(B+'/deploy').is_dir() else str(_pl.Path(B).parent)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=SAIDA,**k)
    def translate_path(s,p):
        p=p.split('?')[0].split('#')[0]
        if p=='/index.html' or '.' not in p.rsplit('/',1)[-1]:return B+'/index-real.html'
        return super().translate_path(p)
    def log_message(s,*a):pass
http.server.ThreadingHTTPServer(('127.0.0.1',8765),H).serve_forever()
