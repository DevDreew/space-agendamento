# Plano por tamanho e plano anual no painel do barbeiro (barbearia antiga, sem plano salvo, com 1 barbeiro = Solo).
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2)
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else (r.fulfill(status=200,body='<html><body>MP</body></html>',content_type='text/html') if 'mercadopago' in r.request.url else r.abort())))
    c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1')
    p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)))
    p.goto(U+'/space/painel');p.wait_for_timeout(500);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','v@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(500);p.fill('#c-n','Space');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(900)
    p.goto(U+'/space/painel#ajustes');p.wait_for_timeout(800)
    p.evaluate("""()=>{for(const k of Object.keys(localStorage)){try{const s=JSON.parse(localStorage.getItem(k));if(s&&s.shops){s.mp=true;s.shops.forEach(x=>{x.mensalidade=69.9;x.preco_auto=true;x.config=x.config||{};x.config.barbers=(x.config.barbers||[]).slice(0,1);delete x.config.plano_app});localStorage.setItem(k,JSON.stringify(s))}}catch(e){}}}""")
    p.reload();p.wait_for_timeout(1500)
    p.locator('.assin-resumo summary').click();p.wait_for_timeout(200)
    t=p.inner_text('.banner-pag');print(t.replace('\n',' | '))
    assert 'Plano Solo' in t and '69,90' in t and 'Plano anual' in t and '699' in t
    p.locator('.banner-pag').screenshot(path=TMP+'/plano.png')
    p.click('[data-a=pagar-anual]');p.wait_for_url('**mercadopago**',timeout=6000);print('anual abre MP')
    # Com débito automático ativo (teste de 10 dias com cartão) o anual continua disponível e avisa que o mensal é cancelado.
    p.goto(U+'/space/painel#ajustes');p.wait_for_timeout(800)
    p.evaluate("""()=>{for(const k of Object.keys(localStorage)){try{const s=JSON.parse(localStorage.getItem(k));if(s&&s.shops){s.auto='authorized';localStorage.setItem(k,JSON.stringify(s))}}catch(e){}}}""")
    p.reload();p.wait_for_timeout(1500)
    p.locator('.assin-resumo summary').click();p.wait_for_timeout(200)
    t=p.inner_text('.banner-pag');print(t.replace('\n',' | '))
    assert 'Débito automático ativo' in t and 'Plano anual' in t and 'cancelado sozinho' in t
    p.locator('.banner-pag').screenshot(path=TMP+'/plano-cartao.png')
    p.click('[data-a=pagar-anual]');p.wait_for_url('**mercadopago**',timeout=6000);print('anual com cartão abre MP')
    print('erros',errs);assert not errs;print('PLANO OK')
