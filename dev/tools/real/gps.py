# GPS dentro do app: popup centralizado, rota desenhada, instruções, recálculo e chegada.
from ambiente import *
import json
from playwright.sync_api import sync_playwright
exec(open('busca.py').read().split('with sync_playwright()')[0])
A=(-23.5230,-46.8640);M=(-23.5230,-46.8615);B=(-23.5245,-46.8615)
osrm=dict(code='Ok',routes=[dict(distance=420,duration=95,geometry=dict(type='LineString',coordinates=[[A[1],A[0]],[-46.8628,-23.5230],[M[1],M[0]],[B[1],B[0]]]),legs=[dict(steps=[
 dict(name='Rua Ibirá',maneuver=dict(type='depart',location=[A[1],A[0]])),
 dict(name='Rua Campos Sales',maneuver=dict(type='turn',modifier='right',location=[M[1],M[0]])),
 dict(name='',maneuver=dict(type='arrive',location=[B[1],B[0]]))])])])
pedidas=[]
def rota2(r):
    if 'routing.openstreetmap.de' in r.request.url:pedidas.append(r.request.url);return r.fulfill(json=osrm,headers={'access-control-allow-origin':'*'})
    return rota(r)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    for vw in [{'width':390,'height':844},{'width':1280,'height':860}]:
        c=b.new_context(viewport=vw,geolocation={'latitude':A[0],'longitude':A[1]},permissions=['geolocation'],device_scale_factor=2)
        c.route('**/*',rota2);p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)))
        p.goto(U+'/buscar.html');p.wait_for_timeout(1300)
        p.evaluate("document.querySelector('.mapa-w').scrollIntoView({block:'center'})");p.wait_for_timeout(300)
        p.locator('.leaflet-marker-icon[title="Space Barberia"]').click();p.wait_for_timeout(500)
        bx=p.locator('.pp-b.ouro').bounding_box();cw=p.locator('.leaflet-popup-content').bounding_box()
        print('popup',round(bx['x']-cw['x']),round(cw['x']+cw['width']-bx['x']-bx['width']))
        assert abs((bx['x']-cw['x'])-(cw['x']+cw['width']-bx['x']-bx['width']))<3,'botao nao centralizado'
        p.locator('.leaflet-popup').screenshot(path=TMP+f"/pop-{vw['width']}.png")
        p.click('.pp-b[data-ir=space]');p.wait_for_timeout(2600)
        assert p.is_visible('#nav');print('pedido rota',pedidas[-1][:90])
        t=p.inner_text('.nav-topo');print('topo',t.replace('\n',' | '))
        assert 'Vire à direita na Rua Campos Sales' in t
        print('base',p.inner_text('.nav-base').replace('\n',' | '))
        p.screenshot(path=TMP+f"/gps-{vw['width']}.png")
        # anda até perto da curva
        c.set_geolocation({'latitude':-23.5230,'longitude':-46.8622});p.wait_for_timeout(1500)
        print('perto',p.inner_text('.nav-topo').replace('\n',' | '))
        # sai da rota -> recalcula
        n=len(pedidas)
        for i in range(4):c.set_geolocation({'latitude':-23.5260+i*1e-5,'longitude':-46.8660});p.wait_for_timeout(700)
        p.wait_for_timeout(9000)
        for i in range(4):c.set_geolocation({'latitude':-23.5261+i*1e-5,'longitude':-46.8661});p.wait_for_timeout(700)
        print('recalculou',len(pedidas)>n)
        # chega
        c.set_geolocation({'latitude':B[0],'longitude':B[1]});p.wait_for_timeout(1500)
        assert p.is_visible('#nav-chegou');print('chegou',p.inner_text('#nav-chegou').replace('\n',' | '))
        p.screenshot(path=TMP+f"/gps-chegou-{vw['width']}.png")
        p.click('#nav-sair');p.wait_for_timeout(400);assert p.is_hidden('#nav')
        # card abre o GPS também
        p.locator('.card [data-ir=space]').click();p.wait_for_timeout(800);assert p.is_visible('#nav');p.go_back();p.wait_for_timeout(400);assert p.is_hidden('#nav'),'voltar fecha'
        c.close()
    print('erros',errs);assert not errs
    print('GPS OK')
