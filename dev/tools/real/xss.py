# Segurança: nome/recado com código (XSS) devem aparecer como texto e nunca rodar,
# no app do cliente e no painel do barbeiro.
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765'
P='<img src=x onerror="window._xss=1">'
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844});c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1;window.open=()=>null')
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else r.abort())
    p=c.new_page();p.goto(U+'/space/painel');p.wait_for_timeout(1500)
    p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','dono@app.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(600)
    p.fill('#c-n','Loja '+P);p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(1500)
    k=c.new_page();k.goto(U+'/space');k.wait_for_timeout(1500)
    k.locator('.item').first.click();k.click('[data-a=svc-ok]');k.wait_for_timeout(300);k.locator('.hora:not([disabled])').first.click();k.wait_for_timeout(300)
    k.fill('#f-nome','Ana '+P);k.fill('#f-tel','11955556666')
    if k.locator('#f-obs,textarea').count():k.locator('#f-obs,textarea').first.fill('Recado '+P)
    if k.locator('input[name=avisar]').count():k.uncheck('input[name=avisar]')
    k.click('button[type=submit]');k.wait_for_timeout(1200);k.evaluate("location.hash='meus'");k.wait_for_timeout(600)
    p.reload();p.wait_for_timeout(1500);txt=''
    for h in ['hoje','agenda','clientes']:
        p.evaluate(f"location.hash='{h}'");p.wait_for_timeout(600);txt+=p.inner_text('body')
    falhas=[]
    for pg,n in [(p,'painel'),(k,'cliente')]:
        if pg.evaluate('window._xss'):falhas.append(n+': código rodou')
        if pg.locator('img[src=x]').count():falhas.append(n+': virou imagem de verdade')
    if 'onerror' not in txt:falhas.append('painel: o nome com código não apareceu como texto')
    b.close()
for f in falhas:print(' -',f)
assert not falhas
print('XSS OK: código aparece como texto e não roda (cliente e painel)')
