# Cliente escolhe vários serviços: soma tempo e valor, e a agenda bloqueia o tempo todo.
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    for vw in [{'width':390,'height':844},{'width':1366,'height':900}]:
        c=b.new_context(viewport=vw)
        c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
        c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1')
        p=c.new_page();p.goto(U+'/space/painel');p.wait_for_timeout(500);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','v@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(500);p.fill('#c-n','Space');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(900)
        k=c.new_page();k.on('pageerror',lambda e:errs.append(str(e)));k.goto(U+'/space');k.wait_for_timeout(700)
        svcs=k.evaluate("C().services.map(s=>({id:s.id,n:s.name,d:s.dur,p:s.price}))")
        a,z=svcs[0],svcs[-1]
        assert k.locator('.svc-barra').count()==0
        k.click(f'.item-b[data-v="{a["id"]}"]');k.click(f'.item-b[data-v="{z["id"]}"]');k.wait_for_timeout(200)
        bar=k.inner_text('.svc-barra');tot=a['d']+z['d']
        assert '2 serviços' in bar and a['n'] in bar and z['n'] in bar, bar
        k.screenshot(path=TMP+f"/varios-{vw['width']}.png")
        # desmarca e marca de novo
        k.click(f'.item-b[data-v="{z["id"]}"]');k.wait_for_timeout(100);assert '1 serviço' in k.inner_text('.svc-barra')
        k.click(f'.item-b[data-v="{z["id"]}"]');k.click('[data-a=svc-ok]');k.wait_for_timeout(300)
        assert k.evaluate('U.step')==2 and k.evaluate('U.svc')==a['id']+'+'+z['id'], k.evaluate('U.svc')
        assert k.evaluate('servico(U.svc).dur')==tot
        dia=k.locator('.dia:not([disabled])').nth(2);dv=dia.get_attribute('data-v');dia.click();k.wait_for_timeout(150)
        h=k.locator('.hora:not([disabled])').first;hv=int(h.get_attribute('data-v'));h.click();k.wait_for_timeout(200)
        k.fill('#f-nome','Cliente Combo');k.fill('#f-tel','11977776666');k.click('#b-pedir');k.wait_for_timeout(1200)
        bk=k.evaluate("__st().bookings.find(x=>x.client_name=='Cliente Combo')")
        assert bk and bk['dur']==tot and bk['price']==a['p']+z['p'] and ' + ' in bk['svc_name'], bk
        # outro cliente: horários dentro do bloco somado não aparecem para o mesmo barbeiro
        k2=c.new_page();k2.goto(U+'/space');k2.wait_for_timeout(700)
        k2.evaluate(f"U.barber='{bk['barber_id']}'");k2.click(f'.item-b[data-v="{a["id"]}"]');k2.click('[data-a=svc-ok]');k2.wait_for_timeout(200)
        k2.locator(f'.dia[data-v="{dv}"]').click();k2.wait_for_timeout(200)
        livres=[int(x) for x in k2.locator('.hora:not([disabled])').evaluate_all("e=>e.map(x=>x.dataset.v)")]
        assert not any(hv<=t<hv+tot for t in livres), (hv,tot,livres[:8])
        print(vw['width'],'ok',bk['svc_name'],bk['dur'],'min',bk['price'],'| livres depois:',[t for t in livres if t>=hv][:3])
        k.evaluate("localStorage.clear()");c.close()
    b.close()
print('errs',errs);assert not errs;print('VARIOS OK')
