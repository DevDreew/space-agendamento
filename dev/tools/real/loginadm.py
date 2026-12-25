# O dono do app entra pelo login normal e cai direto no painel do dono.
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);c=b.new_context(viewport={'width':390,'height':844})
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()));c.add_init_script(MOCK)
    p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)))
    p.goto(U+'/space/painel');p.wait_for_timeout(600);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','dono@app.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(400);p.fill('#c-n','Space');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(900)
    p.evaluate("Store.sb.auth.signOut()");p.wait_for_timeout(300)
    for ini in ['/painel','/space/painel']:
        p.goto(U+ini);p.wait_for_timeout(700)
        if p.locator('#l-e').count()==0: p.evaluate("Store.sb.auth.signOut()");p.reload();p.wait_for_timeout(700)
        p.fill('#l-e','dono@app.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(1500)
        print(ini,'->',p.url);assert p.url.rstrip('/').endswith('/admin')
        p.evaluate("Store.sb.auth.signOut()");p.wait_for_timeout(300)
    # pelo painel do dono, abrir o painel de uma barbearia continua funcionando
    print('erros',errs);assert not errs;print('LOGIN DONO OK')
