import json,datetime
from playwright.sync_api import sync_playwright
U='http://127.0.0.1:8765';LF='/tmp/lf/node_modules/leaflet/dist/';errs=[]
hrs={str(d):[540,1200] for d in range(1,7)};hrs['0']=None
hoje=datetime.date.today().isoformat()
lojas=[
 dict(slug='space',name='Space Barberia',address='R. Ibirá, 30 · Jd. Gabriela, Barueri - SP',lat=-23.5245,lng=-46.8615,dist_km=0.45,logo=None,cor='#d4ab5f',hours=hrs,lunch=None,step=40,fechados=[],barbers=[{'id':'vini','name':'Vinícius'}],services=[{'name':'Pezinho','price':20,'dur':20},{'name':'Sobrancelha','price':20,'dur':20},{'name':'Barba','price':40,'dur':40},{'name':'Corte','price':50,'dur':40},{'name':'Corte e barba','price':80,'dur':80},{'name':'Luzes e corte','price':130,'dur':80}],preco_min=20,destaque=True,verificada=True,nota=4.9,avaliacoes=23),
 dict(slug='seu-ze',name='Barbearia do Seu Zé',address='Av. Henriqueta Mendes Guerra, 500 · Barueri',lat=-23.5105,lng=-46.8760,dist_km=1.2,logo=None,cor='#d4ab5f',hours=hrs,lunch=[720,780],step=30,fechados=[],barbers=[{'id':'ze','name':'Zé'}],services=[],preco_min=40,destaque=False),
 dict(slug='tio-januario',name='Tio Januário',address='R. Campos Sales, 210 · Centro, Barueri',lat=-23.5000,lng=-46.8790,dist_km=2.6,logo=None,cor='#d4ab5f',hours={'0':None,'1':None,'2':[600,1140],'3':[600,1140],'4':[600,1140],'5':[600,1140],'6':[540,960]},lunch=None,step=40,fechados=[{'d':hoje,'b':'todos'}],barbers=[{'id':'j','name':'Januário'}],services=[],preco_min=35,destaque=False)]
def rota(r):
    u=r.request.url
    if u.startswith(U):return r.continue_()
    if 'unpkg.com/leaflet' in u:
        f=u.split('/dist/')[1];return r.fulfill(path=LF+f)
    if 'tile.openstreetmap' in u:return r.fulfill(path='/tmp/tile.png')
    if 'busca_barbearias' in u:
        body=json.loads(r.request.post_data or '{}');return r.fulfill(json=lojas if body.get('p_lat') else [dict(l,dist_km=None) for l in lojas])
    if 'horarios_ocupados' in u:
        b=json.loads(r.request.post_data);return r.fulfill(json=[{'barber_id':'ze','day':b['p_de'],'start_min':m,'dur':30} for m in range(540,1200,30)] if b['p_slug']=='seu-ze' else [])
    return r.abort()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},geolocation={'latitude':-23.5230,'longitude':-46.8640},permissions=['geolocation'],device_scale_factor=2)
    c.route('**/*',rota);p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)))
    p.goto(U+'/buscar.html');p.wait_for_timeout(250);p.screenshot(path='/tmp/home-sk.png');p.wait_for_timeout(1000)
    assert p.locator('.card').count()==3,p.inner_text('body')[:500]
    p.click('#gps');p.wait_for_timeout(1500)
    t=p.inner_text('#lista');print(t[:900])
    assert 'destaque' in t.lower() and '450 m' in t and 'Próximo horário livre' in t and 'Agendar horário' in t
    assert p.locator('.leaflet-marker-icon').count()==4
    p.screenshot(path='/tmp/busca-m.png',full_page=True)
    p.click('.chip[data-f=aberto]');p.wait_for_timeout(300);print('abertos',p.locator('.card').count())
    p.click('.chip[data-f=aberto]');p.click('.chip[data-f=ate50]');p.wait_for_timeout(300);print('ate50',p.locator('.card').count())
    p.click('.chip[data-f=ate50]');p.evaluate("document.querySelector('.mapa-w').scrollIntoView({block:'center'})");p.wait_for_timeout(300);p.locator('.leaflet-marker-icon[title="Space Barberia"]').click();p.wait_for_timeout(400);p.screenshot(path='/tmp/busca-pop.png')
    p.set_viewport_size({'width':1280,'height':900});p.wait_for_timeout(400);p.screenshot(path='/tmp/busca-d.png',full_page=True)
    p.set_viewport_size({'width':390,'height':844});p.wait_for_timeout(300)
    p.click('[data-precos=space]');p.wait_for_timeout(200);assert 'Luzes e corte' in p.inner_text('#lista')
    p.goto(U+'/buscar.html');p.wait_for_timeout(1200);p.screenshot(path='/tmp/home-m.png')
    p.click('.abas a[data-aba=adicionar]');p.wait_for_timeout(400);assert not p.is_hidden('#v-adicionar') and p.is_hidden('#v-encontrar')
    p.screenshot(path='/tmp/home-add.png',full_page=True)
    p.click('.abas a[data-aba=encontrar]');p.wait_for_timeout(300);assert p.is_hidden('#v-adicionar')
    p.set_viewport_size({'width':1280,'height':900});p.wait_for_timeout(500);p.screenshot(path='/tmp/home-d.png')
    print('erros',errs);assert not errs
