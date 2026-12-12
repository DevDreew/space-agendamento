# Página inicial com a biblioteca do mapa fora do ar.
# Caso A: unpkg cai, jsDelivr responde -> mapa funciona igual.
# Caso B: os dois caem -> sem erro, sem cartões cinza eternos: a lista aparece e o quadro do mapa some.
import json,datetime
from playwright.sync_api import sync_playwright
U='http://127.0.0.1:8765';LF='/tmp/lf/node_modules/leaflet/dist/'
hrs={str(d):[540,1200] for d in range(0,7)}
lojas=[dict(slug='space',name='Space Barbearia',address='R. Ibirá, 30 · Barueri - SP',lat=-23.5245,lng=-46.8615,dist_km=0.45,logo=None,cor='#d4ab5f',hours=hrs,lunch=None,step=40,fechados=[],barbers=[{'id':'v','name':'Vinícius'}],services=[{'name':'Corte','price':50,'dur':40}],preco_min=50,destaque=False),
       dict(slug='seu-ze',name='Barbearia do Seu Zé',address='Av. Central, 500 · Barueri',lat=-23.5105,lng=-46.8760,dist_km=1.2,logo=None,cor='#d4ab5f',hours=hrs,lunch=None,step=30,fechados=[],barbers=[{'id':'ze','name':'Zé'}],services=[],preco_min=40,destaque=False)]
def rota_de(jsdelivr_ok):
    def rota(r):
        u=r.request.url
        if u.startswith(U):return r.continue_()
        if 'unpkg.com' in u:return r.abort()
        if 'cdn.jsdelivr.net/npm/leaflet' in u:
            return r.fulfill(path=LF+u.split('/dist/')[1]) if jsdelivr_ok else r.abort()
        if 'tile.openstreetmap' in u:return r.fulfill(path='/tmp/tile.png')
        if 'busca_barbearias' in u:return r.fulfill(json=[dict(l,dist_km=None) for l in lojas])
        if 'horarios_ocupados' in u:return r.fulfill(json=[])
        return r.abort()
    return rota
falhas=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for caso,ok in [('A-reserva',True),('B-sem-mapa',False)]:
        errs=[]
        c=b.new_context(viewport={'width':390,'height':844});c.route('**/*',rota_de(ok))
        p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)))
        p.goto(U+'/buscar.html');p.wait_for_timeout(2500)
        cards=p.locator('#lista .card').count();sk=p.locator('#lista .sk').count()
        tem_mapa=p.locator('.leaflet-container').count();mapa_vis=p.locator('.mapa-w').is_visible()
        p.screenshot(path=f'/tmp/claude-0/s/501507988866/scratchpad/semmapa-{caso}.png',full_page=True)
        print(caso,'erros',errs,'cartoes',cards,'esqueleto',sk,'mapa',tem_mapa,'quadro visivel',mapa_vis)
        if errs:falhas.append(f'{caso}: erro na página {errs[:1]}')
        if cards!=2:falhas.append(f'{caso}: lista com {cards} barbearias (esperado 2)')
        if ok and not tem_mapa:falhas.append(f'{caso}: mapa não montou pelo endereço reserva')
        if not ok and mapa_vis:falhas.append(f'{caso}: quadro vazio do mapa continua na tela')
        c.close()
    b.close()
assert not falhas,falhas
print('SEM MAPA OK')
