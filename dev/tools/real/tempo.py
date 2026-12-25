# Busca: com o GPS ligado, a bolinha do cliente e as distâncias acompanham ele andando.
from ambiente import *
from playwright.sync_api import sync_playwright
exec(open('busca.py').read().split('with sync_playwright()')[0])
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},geolocation={'latitude':-23.5230,'longitude':-46.8640,'accuracy':20},permissions=['geolocation'])
    c.route('**/*',rota);p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)))
    p.goto(U+'/buscar.html');p.wait_for_timeout(1300)
    p.click('#gps');p.wait_for_timeout(1500)
    d0=p.evaluate("S.lojas.map(l=>l.slug+':'+l.dist_km)");e0=p.evaluate("euMk&&euMk.getLatLng()");print('antes',d0,e0)
    c.set_geolocation({'latitude':-23.5300,'longitude':-46.8700,'accuracy':10});p.wait_for_timeout(2000)
    d1=p.evaluate("S.lojas.map(l=>l.slug+':'+l.dist_km)");e1=p.evaluate("euMk&&euMk.getLatLng()");print('depois',d1,e1)
    assert e0!=e1 and d0!=d1
    p.click('#tira');p.wait_for_timeout(500);assert p.evaluate('vigia')==None and p.evaluate('S.gps')==False;print('limpar para o GPS')
    print('erros',errs);assert not errs;print('TEMPO REAL OK')
