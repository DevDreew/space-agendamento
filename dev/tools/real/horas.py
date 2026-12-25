# Página do cliente: horários livres no topo. Toca no horário, escolhe o serviço, vai para os dados.
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    for w in [390,360,1280]:
        c=b.new_context(viewport={'width':w,'height':844},device_scale_factor=2)
        c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()));c.add_init_script(MOCK)
        c.add_init_script('window._pediuAviso=1')
        d=c.new_page();d.goto(U+'/space/painel');d.wait_for_timeout(500);d.click('[data-a=acesso][data-v=cadastro]');d.fill('#l-e','v@b.com');d.fill('#l-s','senha1234');d.click('button[type=submit]');d.wait_for_timeout(500);d.fill('#c-n','Space');d.fill('#c-s','space');d.fill('#c-w','11978996199');d.click('button[type=submit]');d.wait_for_timeout(900);d.close()
        p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)))
        p.goto(U+'/space');p.wait_for_timeout(1200)
        n=p.locator('.hl-c[data-a=rapido]').count();print(w,'chips',n);assert n==3 and p.locator('.hl-todos').count()==1
        p.screenshot(path=TMP+f'/hl-{w}.png')
        # caminho 1: toca no 1º horário
        p.locator('.hl-c[data-a=rapido]').first.click();p.wait_for_timeout(500)
        assert p.locator('.hl-escolhido').count()==1;print('escolhido:',p.inner_text('.hl-escolhido').replace('\n',' | '))
        if w==390:p.screenshot(path=TMP+'/hl-escolhido.png')
        p.locator('.item-b').first.click();p.wait_for_timeout(200);p.click('[data-a=svc-ok]');p.wait_for_timeout(600)
        assert p.evaluate('U.step')==3,p.evaluate('U.step');print('caminho 1 ok: foi direto para os dados')
        # caminho 2: ver todos os horários primeiro
        p.evaluate('reinicia();R(true)');p.wait_for_timeout(300)
        p.click('.hl-todos');p.wait_for_timeout(500);assert p.evaluate('U.step')==2
        print('passo2 sub:',p.inner_text('.sub'))
        p.locator('.hora:not([disabled])').first.click();p.wait_for_timeout(500)
        assert p.evaluate('U.step')==1 and p.locator('.hl-escolhido').count()==1
        p.locator('.item-b').first.click();p.click('[data-a=svc-ok]');p.wait_for_timeout(600);assert p.evaluate('U.step')==3;print('caminho 2 ok')
        # trocar
        p.evaluate('reinicia();R(true)');p.locator('.hl-c[data-a=rapido]').first.click();p.wait_for_timeout(300);p.click('[data-a=hr-trocar]');p.wait_for_timeout(300);assert p.locator('.hl-c[data-a=rapido]').count()==3;print('trocar ok')
        c.close()
    print('erros',errs);assert not errs;print('HORAS OK')
