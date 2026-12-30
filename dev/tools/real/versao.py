"""Sem internet, cada página abre a própria cópia; e a página do mapa se atualiza sozinha quando sai versão nova."""
import http.server,threading,functools,os,sys,re,pathlib
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parents[3]
VER=[(R/'versao.txt').read_text().strip()];CARGAS=[0]
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a):super().__init__(*a,directory=str(R))
    def log_message(s,*a):pass
    def do_GET(s):
        p=s.path.split('?')[0]
        if p=='/versao.txt':
            b=VER[0].encode();s.send_response(200);s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b);return
        if p in('/','/buscar'):CARGAS[0]+=1;s.path='/buscar.html'
        elif p in('/termos','/privacidade','/seguranca','/barbearias'):s.path=p+'.html'
        elif '.' not in p.rsplit('/',1)[-1]:s.path='/index.html'
        super().do_GET()
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
B=f'http://127.0.0.1:{srv.server_address[1]}';ok=True
def diz(n,c):
    global ok;ok&=bool(c);print(('ok  ' if c else 'ERRO ')+n)
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context();c.route(re.compile(r'^https://'),lambda r:r.abort());g=c.new_page()
    g.goto(B+'/buscar');g.wait_for_function("navigator.serviceWorker.ready.then(()=>!!navigator.serviceWorker.controller)");
    g.goto(B+'/barbearia-bryan');g.wait_for_timeout(500);g.goto(B+'/termos');g.wait_for_timeout(500)
    c.set_offline(True);srv.shutdown() if False else None
    g.goto(B+'/barbearia-bryan');h=g.content();diz('sem internet, a barbearia abre a barbearia, e não os Termos','Termos de uso</h1>' not in h and 'id="app"' in h or 'Abrindo a barbearia' in h)
    g.goto(B+'/termos');diz('sem internet, os Termos abrem os Termos','Termos' in g.title())
    c.set_offline(False);g.goto(B+'/buscar');g.wait_for_timeout(800);n=CARGAS[0]
    VER[0]='20991231235959';g.evaluate("window.dispatchEvent(new Event('focus'));document.dispatchEvent(new Event('visibilitychange'))");g.wait_for_timeout(2500)
    m=CARGAS[0];diz('mapa aberto se atualiza quando sai versão nova',m==n+1)
    g.evaluate("window.dispatchEvent(new Event('focus'));document.dispatchEvent(new Event('visibilitychange'))");g.wait_for_timeout(2000);diz('e não fica recarregando sem parar',CARGAS[0]==m)
    b.close()
sys.exit(0 if ok else 1)
