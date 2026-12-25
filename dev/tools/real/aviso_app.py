# Aviso no estilo do iPhone: instalar o app e ativar as notificações (painel e cliente).
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765'
AND='Mozilla/5.0 (Linux; Android 14; SM-A546E) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36'
IOS='Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1'
FAKE="""window.__prompt=0;setTimeout(()=>{const e=new Event('beforeinstallprompt');e.prompt=()=>{window.__prompt++};e.userChoice=Promise.resolve({outcome:'dismissed'});window.dispatchEvent(e)},300);"""
def ctx(b,ua,fake=False):
    c=b.new_context(viewport={'width':390,'height':844},user_agent=ua,has_touch=True)
    c.grant_permissions(['notifications'],origin=U)
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='/*cdn*/',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
    c.add_init_script(MOCK)
    if fake:c.add_init_script(FAKE)
    return c
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=ctx(b,AND,True);p=c.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
    p.goto(U+'/space/painel');p.wait_for_timeout(500);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','v@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(500)
    p.fill('#c-n','Barbearia Bryan');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]')
    p.wait_for_selector('#ban.on',timeout=15000);assert 'Instale o app' in p.inner_text('#ban b')
    x=p.locator('#ban .ban-x').bounding_box();assert x['width']>=44 and x['height']>=44,x
    p.click('#ban [data-a=ban-instalar]');p.wait_for_timeout(400);assert p.evaluate('__prompt')==1
    p.wait_for_selector('#ban.on',timeout=15000);assert 'Ative as notificações' in p.inner_text('#ban b')
    p.keyboard.press('Escape') if False else None
    p.click('#ban [data-a=ban-nao]');p.wait_for_timeout(9000);assert p.locator('#ban').count()==0,'voltou na mesma visita'
    assert not errs,errs;c.close()
    c=ctx(b,IOS);k=c.new_page();errs=[];k.on('pageerror',lambda e:errs.append(str(e)))
    k.goto(U+'/space');k.wait_for_selector('#ban.on',timeout=20000);assert 'tela inicial' in k.inner_text('#ban b')
    k.click('#ban [data-a=ban-instalar]');k.wait_for_timeout(500);assert 'TELA DE INÍCIO' in k.inner_text('#dlg h2').upper()
    assert not errs,errs;c.close();b.close()
print('AVISO OK')
