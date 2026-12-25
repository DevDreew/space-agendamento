from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);c=b.new_context(viewport={'width':390,'height':844},geolocation={'latitude':-23.52,'longitude':-46.86},permissions=['geolocation'])
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()));c.add_init_script(MOCK)
    q=c.new_page();q.on('pageerror',lambda e:errs.append(str(e)));q.goto(U+'/joao/painel');q.wait_for_timeout(600)
    q.click('[data-a=acesso][data-v=cadastro]');q.fill('#l-e','joao@b.com');q.fill('#l-s','senha1234');q.click('button[type=submit]');q.wait_for_timeout(400);q.fill('#c-n','Barbearia do Joao');q.fill('#c-s','joao');q.fill('#c-w','11 91234-5678');q.click('button[type=submit]');q.wait_for_timeout(2500)
    q.goto(U+'/joao/painel#ajustes');q.wait_for_timeout(1500)
    s=q.locator('section:has-text("Aparecer para clientes perto")');assert s.count()==1;print(s.inner_text())
    q.click('[data-a=geo-gps]');q.wait_for_timeout(1200);print(s.inner_text().split('\n')[3])
    q.click('[data-a=busca-on]');q.wait_for_timeout(600);print('busca',q.evaluate('C().busca'),q.evaluate('JSON.stringify(C().geo)'))
    s.screenshot(path=TMP+'/aj-busca.png');print(errs)
