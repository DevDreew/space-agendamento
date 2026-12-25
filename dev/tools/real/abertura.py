# Abertura (animação com o logo):
# - cliente: vê a animação inteira (fica pelo menos 1,5 s) na primeira vez que abre;
# - barbeiro no painel: vê a abertura na primeira vez do dia; nas outras vezes do dia o painel entra direto.
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';falhas=[]
def rota(r):
    return r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort())
def splash_em(p,ms):
    p.wait_for_timeout(ms);return p.evaluate("!!document.getElementById('splash')&&!document.getElementById('splash').classList.contains('fora')")
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    # cliente, primeira visita
    c=b.new_context(viewport={'width':390,'height':844});c.route('**/*',rota);c.add_init_script(MOCK)
    p=c.new_page();p.goto(U+'/space',wait_until='commit')
    if not splash_em(p,1350):falhas.append('cliente: abertura sumiu antes de 1,35 s (animação cortada)')
    if splash_em(p,1500):falhas.append('cliente: abertura ainda na tela depois de 2,85 s')
    c.close()
    # barbeiro: primeira vez do dia vê; abrindo de novo no mesmo dia (nova sessão, como o app instalado) entra direto
    c=b.new_context(viewport={'width':390,'height':844});c.route('**/*',rota);c.add_init_script(MOCK)
    p=c.new_page();p.goto(U+'/space/painel',wait_until='commit')
    if not splash_em(p,900):falhas.append('barbeiro: primeira vez do dia sem abertura')
    p.wait_for_timeout(2500)
    p.evaluate("sessionStorage.clear()")  # nova sessão, mesmo aparelho e mesmo dia
    p.goto(U+'/space/painel',wait_until='commit')
    if splash_em(p,700):falhas.append('barbeiro: abertura repetida no mesmo dia (painel devia entrar direto)')
    c.close()
    b.close()
assert not falhas,falhas
print('ABERTURA OK')
