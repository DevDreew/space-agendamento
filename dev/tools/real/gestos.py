# Mapa da página inicial: rolar a página por cima do mapa não mexe no mapa; segurar move; Ctrl+rolagem dá zoom no computador.
from playwright.sync_api import sync_playwright
exec(open('busca.py').read().split('with sync_playwright()')[0])
def toque(cdp,tipo,x,y):cdp.send('Input.dispatchTouchEvent',{'type':tipo,'touchPoints':[] if tipo=='touchEnd' else [{'x':x,'y':y}]})
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,device_scale_factor=2)
    c.route('**/*',rota);p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)))
    p.goto(U+'/buscar.html');p.wait_for_timeout(1300)
    p.evaluate("window.scrollTo(0,0)");bx=p.locator('.mapa-w').bounding_box();print('altura mapa',bx['height'])
    cdp=c.new_cdp_session(p);cx=bx['x']+bx['width']/2;cy=bx['y']+bx['height']*.7
    c0=p.evaluate("mapa.getCenter()");y0=p.evaluate('scrollY')
    # celular: mapa em tela cheia (estilo Google Maps) arrasta direto com um dedo; a página não rola
    assert p.evaluate("document.body.classList.contains('modo-mapa')") and bx['height']>600,bx
    cy=bx['y']+260
    toque(cdp,'touchStart',cx,cy)
    for i in range(1,9):toque(cdp,'touchMove',cx+i*12,cy+i*15);p.wait_for_timeout(16)
    toque(cdp,'touchEnd',0,0);p.wait_for_timeout(700)
    c1=p.evaluate("mapa.getCenter()");y1=p.evaluate('scrollY');print('arrastou: mapa mexeu',c0!=c1,'pagina',y0,'->',y1)
    assert c1!=c0 and abs(y1-y0)<2
    # arrastar o mapa baixa a gaveta para mostrar mais mapa
    assert p.get_attribute('#folha','data-folha')=='baixo',p.get_attribute('#folha','data-folha')
    # toque rápido no pino ainda abre o popup
    p.evaluate("(()=>{const m=document.querySelector('.leaflet-marker-icon[title=\"Space Barberia\"]');let ll;mapa.eachLayer(l=>{if(l.getElement&&l.getElement()===m)ll=l.getLatLng()});mapa.setView(ll,15,{animate:false});0})()");p.wait_for_timeout(400)
    mb=p.locator('.leaflet-marker-icon[title="Space Barberia"]').bounding_box();p.touchscreen.tap(mb['x']+mb['width']/2,mb['y']+mb['height']/2);p.wait_for_timeout(500);assert p.is_visible('.pp-bts');print('tap abre popup')
    pb=p.locator('.leaflet-popup').bounding_box();mb=p.locator('.mapa-w').bounding_box();print('popup dentro do mapa',pb['y']>=mb['y'] and pb['y']+pb['height']<=mb['y']+mb['height'])
    p.locator('.mapa-w').screenshot(path='/tmp/mapa-pop.png')
    c.close()
    c=b.new_context(viewport={'width':1280,'height':860});c.route('**/*',rota);p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)))
    p.goto(U+'/buscar.html');p.wait_for_timeout(1300);bx=p.locator('.mapa-w').bounding_box()
    p.mouse.move(bx['x']+300,bx['y']+300);z0=p.evaluate('mapa.getZoom()')
    p.mouse.wheel(0,300);p.wait_for_timeout(400);print('rolagem sem ctrl: zoom igual',p.evaluate('mapa.getZoom()')==z0)
    p.keyboard.down('Control');p.mouse.wheel(0,-200);p.keyboard.up('Control');p.wait_for_timeout(500);z1=p.evaluate('mapa.getZoom()');print('ctrl+rolagem zoom',z0,'->',z1);assert z1>z0
    print('erros',errs);assert not errs;print('GESTOS OK')
