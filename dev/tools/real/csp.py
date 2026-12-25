# Segurança: aplica a mesma CSP do vercel.json nas páginas e confere que nada do app é bloqueado
# (página inicial, página da barbearia com pedido, painel do barbeiro).
from ambiente import *
import json, datetime as dt
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765'
V=json.load(open('../../../vercel.json'))
CSP=[h['value'] for g in V['headers'] if g['source']=='/(.*)' for h in g['headers'] if h['key']=='Content-Security-Policy'][0]
viol=[]
def rota(r):
    u=r.request.url
    if u.startswith(U):
        if r.request.resource_type=='document':
            resp=r.fetch();h=dict(resp.headers);h['content-security-policy']=CSP;return r.fulfill(response=resp,headers=h)
        return r.continue_()
    return r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in u else r.abort()
SPY="document.addEventListener('securitypolicyviolation',e=>{(window._csp=window._csp||[]).push(e.violatedDirective+' '+e.blockedURI)})"
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844});c.route('**/*',rota);c.add_init_script(MOCK);c.add_init_script(SPY);c.add_init_script('window._pediuAviso=1;window.open=()=>null')
    def olha(p,nome):
        for v in p.evaluate('window._csp||[]'):viol.append(nome+': '+v)
    p=c.new_page();p.goto(U+'/buscar');p.wait_for_timeout(2500);olha(p,'buscar')
    p=c.new_page();p.goto(U+'/space/painel');p.wait_for_timeout(1500)
    p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','dono@app.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(600)
    p.fill('#c-n','Space Barbearia');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(1500)
    for h in ['hoje','agenda','clientes','resultados','ajustes']:p.evaluate(f"location.hash='{h}'");p.wait_for_timeout(400)
    olha(p,'painel')
    k=c.new_page();k.goto(U+'/space');k.wait_for_timeout(1500)
    k.locator('.item').first.click();k.click('[data-a=svc-ok]');k.wait_for_timeout(300);k.locator('.hora:not([disabled])').first.click();k.wait_for_timeout(300)
    k.fill('#f-nome','Bruno Teste');k.fill('#f-tel','11955556666')
    if k.locator('input[name=avisar]').count():k.uncheck('input[name=avisar]')
    k.click('button[type=submit]');k.wait_for_timeout(1200);k.evaluate("location.hash='meus'");k.wait_for_timeout(500);olha(k,'cliente')
    b.close()
for v in viol:print(' -',v)
assert not viol,f'{len(viol)} bloqueios da CSP'
print('CSP OK')
