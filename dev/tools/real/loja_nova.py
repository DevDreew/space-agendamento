# Barbearia nova: começa sem barbeiro, serviço ou clube de exemplo, com passo a passo; no fim o cliente consegue marcar.
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js',encoding='utf-8').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    for plano in('barbearia','solo'):
        c=b.new_context(viewport={'width':390,'height':844})
        c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else r.abort())
        c.add_init_script(MOCK);c.add_init_script("window._pediuAviso=1;window._lojaVazia=1;try{['instalar','push','instalar-cli','push-cli'].forEach(k=>sessionStorage.setItem('ban_'+k,'1'))}catch(e){}")
        def pg(u):
            p=c.new_page();p.on('pageerror',lambda e:errs.append(u+': '+str(e)));p.goto(U+u);p.wait_for_timeout(700);return p
        p=pg('/nova/painel?plano='+plano);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','a@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(500)
        p.fill('#c-n','Barbearia Nova');p.fill('#c-s','nova');p.fill('#c-w','11955550000')
        if p.locator(f'input[name=plano][value={plano}]').count():p.locator(f'input[name=plano][value={plano}]').check(force=True)
        p.click('button[type=submit]');p.wait_for_timeout(900)
        assert p.evaluate('[C().barbers,C().services,C().planos].map(x=>x.length).join()')=='0,0,0'
        t=p.inner_text('main');assert 'Comece por aqui' in t and 'Rafael' not in t,t[:400]
        p.screenshot(path=TMP+f'/nova-{plano}.png',full_page=True)
        p.locator('[data-a=manual]:visible').first.click();p.wait_for_timeout(200);assert 'primeiro barbeiro' in p.inner_text('#toast')
        for r in('agenda','clientes','resultados','ajustes'):
            p.evaluate(f"location.hash='{r}'");p.wait_for_timeout(250);assert p.evaluate('document.documentElement.scrollWidth-innerWidth')<=0,r
            if r=='agenda':assert 'cadastre o primeiro barbeiro' in p.inner_text('main').lower()
        k=pg('/nova');assert 'agenda em preparação' in k.inner_text('main').lower();k.screenshot(path=TMP+'/nova-cliente.png')
        p.evaluate("location.hash='hoje'");p.wait_for_timeout(300)
        p.locator('.checklist [data-a=ed-bar]').click();p.fill('#dlg [name=name]','Marcos');p.click('#dlg button[type=submit]');p.wait_for_timeout(400)
        p.locator('.checklist [data-a=ed-svc]').click();p.fill('#dlg [name=name]','Corte');p.fill('#dlg [name=dur]','40');p.fill('#dlg [name=price]','45');p.click('#dlg button[type=submit]');p.wait_for_timeout(400)
        t=p.inner_text('main');assert 'Comece por aqui' not in t and 'Complete sua barbearia' in t,t[-500:]
        k=pg('/nova');k.locator('.item').first.click();k.click('[data-a=svc-ok]');k.wait_for_timeout(300);k.locator('.dia:not([disabled])').nth(1).click();k.locator('.hora:not([disabled])').first.click()
        k.fill('#f-nome','Ana Souza');k.fill('#f-tel','11955554444');k.click('#b-pedir');k.wait_for_timeout(900)
        assert 'Seu pedido já chegou para Marcos' in k.inner_text('main').replace('\n',' '),k.inner_text('main')[:300]
        # Solo: o segundo barbeiro continua bloqueado
        p.evaluate("location.hash='ajustes'");p.wait_for_timeout(300);assert p.locator('[data-a=ed-bar][data-v=""]').count()==(1 if plano=='barbearia' else 0)
        c.close()
    b.close()
assert not errs,errs
print('LOJA NOVA OK')
