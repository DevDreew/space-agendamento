# Conta do cliente: cria depois de agendar, entra em outro aparelho e vê os horários; barbeiro vê "tem conta".
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765'
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844});c.add_init_script('window._pediuAviso=1')
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='/*cdn*/',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
    c.add_init_script(MOCK);errs=[]
    p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+'/space/painel');p.wait_for_timeout(500);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','v@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(500);p.fill('#c-n','Space');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(900)
    k=c.new_page();k.on('pageerror',lambda e:errs.append(str(e)));k.goto(U+'/space');k.wait_for_timeout(600);k.evaluate("window.open=()=>({close(){},location:{},document:{write(){}}})")
    k.click('.item >> nth=0');k.click('[data-a=svc-ok]');k.locator('.dia:not([disabled])').nth(1).click();k.locator('.hora:not([disabled])').first.click()
    k.fill('#f-nome','Ana Souza');k.fill('#f-tel','11940039508')
    if k.locator('input[name=avisar]').count():k.uncheck('input[name=avisar]')
    k.click('#b-pedir');k.wait_for_timeout(900)
    assert k.locator('form[data-f=criaconta]').count()==1, k.inner_text('main')[:400]
    k.fill('#cc-s','1234');k.click('form[data-f=criaconta] button[type=submit]');k.wait_for_timeout(700)
    assert k.locator('form[data-f=criaconta]').count()==0
    # outro aparelho: sem os tokens locais
    k2=c.new_page();k2.on('pageerror',lambda e:errs.append(str(e)));k2.goto(U+'/space');k2.wait_for_timeout(300)
    k2.evaluate("localStorage.removeItem('space-pedidos-space');localStorage.removeItem('space-conta-space');localStorage.removeItem('dreew-conta')");k2.goto(U+'/space#meus');k2.reload();k2.wait_for_timeout(900)
    assert 'nenhum horário' in k2.inner_text('main').lower()
    k2.click('[data-a=ver-entrar]');k2.fill('#ec-t','940039508');k2.fill('#ec-s','errada');k2.click('form[data-f=entraconta] button[type=submit]');k2.wait_for_timeout(500)
    k2.fill('#ec-s','1234');k2.click('form[data-f=entraconta] button[type=submit]');k2.wait_for_timeout(900)
    t=k2.inner_text('main');assert 'Ana Souza' in t and 'Sair' in t and 'próximos' in t.lower(), repr(t[:500])
    k2.goto(U+'/space#agendar');k2.wait_for_timeout(500);k2.click('.item >> nth=1');k2.click('[data-a=svc-ok]');k2.locator('.dia:not([disabled])').nth(2).click();k2.locator('.hora:not([disabled])').first.click();k2.wait_for_timeout(200)
    print('PREENCHIDO',repr(k2.input_value('#f-nome')),repr(k2.input_value('#f-tel')),k2.evaluate('JSON.stringify(Store.conta)'));assert k2.input_value('#f-nome')=='Ana Souza' and '94003-9508' in k2.input_value('#f-tel')
    p.goto(U+'/space/painel#clientes');p.wait_for_timeout(1200);p.reload();p.wait_for_timeout(1200);tp=p.inner_text('main')
    assert 'tem conta' in tp.lower() and '(11) 94003-9508' in tp, tp[:500]
    print('errs',errs);assert not errs;print('CONTA OK');b.close()
