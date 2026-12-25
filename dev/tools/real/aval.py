from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2)
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
    c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1')
    p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+'/space/painel');p.wait_for_timeout(500);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','v@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(500);p.fill('#c-n','Space Barbearia');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(1200)
    p.goto(U+'/space/painel#ajustes');p.wait_for_timeout(1500)
    p.fill('#a-gg','https://example.com/x');p.click('form[data-f=google] button');p.wait_for_timeout(300)
    assert p.evaluate('C().google_review')in(None,''),'aceitou link errado'
    p.fill('#a-gg','https://g.page/r/CSpaceTeste/review');p.click('form[data-f=google] button');p.wait_for_timeout(500)
    assert p.evaluate('C().google_review')=='https://g.page/r/CSpaceTeste/review'
    assert 'R$ 29,90' in p.inner_text('.vitrine')
    p.locator('.vitrine').screenshot(path=TMP+'/vitrine.png')
    p.route('**/*mercadopago*/**',lambda r:r.fulfill(status=200,body='<html><body>MP</body></html>',content_type='text/html'))
    p.click('[data-a=pagar-destaque]');p.wait_for_url('**mercadopago**',timeout=5000);print('destaque abre MP')
    p.go_back();p.wait_for_timeout(800)
    # cliente marca
    k=c.new_page();k.on('pageerror',lambda e:errs.append(str(e)));k.goto(U+'/space');k.wait_for_timeout(800)
    sid=k.evaluate("C().services[0].id");k.click(f'.item-b[data-v="{sid}"]');k.click('[data-a=svc-ok]');k.wait_for_timeout(300)
    k.locator('.dia:not([disabled])').nth(1).click();k.wait_for_timeout(150);k.locator('.hora:not([disabled])').first.click();k.wait_for_timeout(200)
    k.fill('#f-nome','Carlos Silva');k.fill('#f-tel','11977776666');k.click('#b-pedir');k.wait_for_timeout(1200)
    # barbeiro marca Atendido: abre o pedido de avaliação pronto para o WhatsApp do cliente, com o link do Google
    k.close();p.reload();p.wait_for_timeout(1000);p.evaluate("window.open=function(){return {closed:false,close(){},document:{write(){}},location:{}}}");p.evaluate("location.hash='hoje'");p.wait_for_timeout(400)
    p.locator('.pedido:has-text("Carlos Silva") [data-a=aceitar]').click();p.wait_for_timeout(600)
    bk=[x for x in p.evaluate("__st().bookings") if x['client_name']=='Carlos Silva'][0]
    p.evaluate(f"ACOES.st(todos().find(x=>x.id=='{bk['id']}').o+'|{bk['id']}|concluido')");p.wait_for_timeout(900)
    import urllib.parse as up
    t=p.inner_text('#dlg');h=up.unquote(p.get_attribute('#dlg a.btn','href') or '');print(h[:300])
    assert 'pedir avaliação' in t.lower() and 'phone=5511977776666' in h.replace('wa.me/5511977776666','phone=5511977776666') and 'Gostaria de avaliar o atendimento?' in h and 'https://g.page/r/CSpaceTeste/review' in h,(t,h)
    p.locator('#dlg').screenshot(path='../s/aval-pedir.png');p.locator('#dlg [data-a=fecha]').last.click();p.close()
    q=c.new_page();q.goto(U+'/buscar.html');q.wait_for_timeout(300)
    q.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('__mockdb'));s.bookings.forEach(b=>{if(b.client_name=='Carlos Silva')b.status='concluido'});localStorage.setItem('__mockdb',JSON.stringify(s))})()");q.close()
    k=c.new_page();k.on('pageerror',lambda e:errs.append(str(e)));k.goto(U+'/space#meus');k.wait_for_timeout(1500)
    assert k.locator('.aval-pede').count()==1, k.inner_text('main')[:500]
    k.screenshot(path=TMP+'/aval-meus.png')
    k.locator('.aval-pede [data-a=aval]').nth(3).click();k.wait_for_timeout(300)
    k.locator('#dlg [data-a=aval-n][data-v="5"]').click();k.wait_for_timeout(200);k.fill('#av-c','Corte impecável, atendimento pontual.')
    k.locator('#dlg').screenshot(path=TMP+'/aval-dlg.png')
    k.click('#av-btn');k.wait_for_timeout(1000)
    t=k.inner_text('#dlg');print(t);assert 'Avaliar no Google' in t and k.locator('#dlg a[href="https://g.page/r/CSpaceTeste/review"]').count()==1
    k.locator('#dlg').screenshot(path=TMP+'/aval-google.png')
    k.locator('#dlg [data-a=fecha]').last.click();k.wait_for_timeout(800)
    assert k.locator('.aval-feita').count()==1
    k.goto(U+'/space');k.wait_for_timeout(1200);print(k.inner_text('.marca-nota'))
    k.click('[data-a=ver-aval]');k.wait_for_timeout(300);print(k.inner_text('#dlg'));k.screenshot(path=TMP+'/aval-pag.png')
    print('erros',errs);assert not errs
