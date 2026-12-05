# Conta única do cliente: uma conta (WhatsApp + senha) vale em todas as barbearias, com vínculo por barbearia.
import json
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
TEL='11940039508'
def rota(r):
    u=r.request.url
    if u.startswith(U):return r.continue_()
    if 'jsdelivr' in u:return r.fulfill(body='/*cdn*/',content_type='application/javascript')
    if 'unpkg.com/leaflet' in u:return r.fulfill(path='/tmp/lf/node_modules/leaflet/dist/'+u.split('/dist/')[1])
    if 'tile.openstreetmap' in u:return r.fulfill(path='/tmp/tile.png')
    return r.abort()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2);c.add_init_script('window._pediuAviso=1');c.route('**/*',rota);c.add_init_script(MOCK)
    def pg(u,ctx=c):
        p=ctx.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+u);p.wait_for_timeout(700);p.evaluate("window.open=()=>({close(){},location:{},document:{write(){}}})");return p
    def loja(sl,nm,em):
        q=pg('/'+sl+'/painel');q.click('[data-a=acesso][data-v=cadastro]');q.fill('#l-e',em);q.fill('#l-s','senha1234');q.click('button[type=submit]');q.wait_for_timeout(500);q.fill('#c-n',nm);q.fill('#c-s',sl);q.fill('#c-w','11 91234-5678');q.click('button[type=submit]');q.wait_for_timeout(900)
        q.evaluate("Store.sb.auth.signOut&&Store.sb.auth.signOut()");q.close()
    loja('space','Space Barbearia','s@b.com');loja('central','Barbearia Central','c@b.com');loja('premium','Barbearia Premium','p@b.com')
    def marca(k,nome=None,tel=None,n=1):
        k.click('.item >> nth=0');k.click('[data-a=svc-ok]');k.locator('.dia:not([disabled])').nth(n).click();k.locator('.hora:not([disabled])').first.click();k.wait_for_timeout(200)
        if nome:k.fill('#f-nome',nome)
        if tel:k.fill('#f-tel',tel)
        if k.locator('input[name=avisar]').count():k.uncheck('input[name=avisar]')
        k.click('#b-pedir');k.wait_for_timeout(1000)
    # 1 cria a conta na Space depois de marcar
    k=pg('/space');marca(k,'Ana Souza',TEL)
    k.fill('#cc-s','1234');k.click('form[data-f=criaconta] button[type=submit]');k.wait_for_timeout(800)
    assert k.evaluate("JSON.parse(localStorage.getItem('dreew-conta')).phone")==TEL
    # 2 abre o link da Central já logado: vira vínculo sozinho, sem nova conta
    k.goto(U+'/central#meus');k.wait_for_timeout(1400)
    t=k.inner_text('main');assert 'Minhas barbearias' in t and 'Space Barbearia' in t and 'Barbearia Central' in t,t[:600]
    assert k.locator('.mb-l li.aqui:has-text("Barbearia Central")').count()==1
    assert 'Barbearia Premium' not in t,'mostrou barbearia sem vínculo'
    k.locator('.minhas').screenshot(path='../s/minhas.png')
    st=json.loads(k.evaluate("localStorage.getItem('__mockdb')"));assert len(st['contas'])==1 and {v['origem'] for v in st['vinc']}=={'agendamento','link'},st['vinc']
    # 3 marca na Central logado: nome e WhatsApp vêm da conta; aparece em Próximos da Central
    k.goto(U+'/central');k.wait_for_timeout(800);k.evaluate("window.open=()=>({close(){},location:{},document:{write(){}}})");marca(k,n=2)
    k.goto(U+'/central#meus');k.wait_for_timeout(1000);t=k.inner_text('main')
    assert 'Próximos' in t or 'PRÓXIMOS' in t,t[:500]
    # 4 outro aparelho: entra com WhatsApp e senha pelo link da Premium e ganha o vínculo com ela
    c2=b.new_context(viewport={'width':390,'height':844});c2.add_init_script('window._pediuAviso=1');c2.route('**/*',rota);c2.add_init_script(MOCK)
    db=k.evaluate("localStorage.getItem('__mockdb')");c2.add_init_script(f"if(!localStorage.getItem('__x')){{localStorage.setItem('__mockdb',{db!r});localStorage.setItem('__x','1')}}")
    k2=pg('/premium#meus',c2);k2.click('[data-a=ver-entrar]');k2.fill('#ec-t','940039508');k2.fill('#ec-s','1234');k2.click('form[data-f=entraconta] button[type=submit]');k2.wait_for_timeout(1400)
    t=k2.inner_text('main');assert all(n in t for n in ['Space Barbearia','Barbearia Central','Barbearia Premium']),t[:700]
    # 5 tirar da lista
    k2.locator('.mb-l li:has-text("Space Barbearia") [data-a=mb-rm]').click();k2.click('#dlg [data-a=mb-rm-ok]');k2.wait_for_timeout(900)
    assert k2.locator('.mb-l li:has-text("Space Barbearia")').count()==0
    # 6 mesma pessoa tentando criar outra conta em outra barbearia: vai para Entrar
    k3=pg('/premium',c2);k3.evaluate("localStorage.removeItem('dreew-conta')");k3.reload();k3.wait_for_timeout(800);k3.evaluate("window.open=()=>({close(){},location:{},document:{write(){}}})");marca(k3,'Ana Souza',TEL,n=3)
    if k3.locator('form[data-f=criaconta]').count():
        k3.fill('#cc-s','9999');k3.click('form[data-f=criaconta] button[type=submit]');k3.wait_for_timeout(900)
        assert k3.locator('form[data-f=entraconta]').count()==1,k3.inner_text('main')[:400]
    st=json.loads(k3.evaluate("localStorage.getItem('__mockdb')"));assert len(st['contas'])==1,'criou conta duplicada'
    # 7 dono da Central vê "tem conta"; dono da Premium não vê clientes de outra barbearia sem vínculo
    p=pg('/central/painel');p.fill('#l-e','c@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(1200);p.evaluate("location.hash='clientes'");p.wait_for_timeout(900)
    assert 'tem conta' in p.inner_text('main').lower(),p.inner_text('main')[:400]
    # 8 página inicial mostra Minhas barbearias para quem tem conta
    h=c.new_page();h.on('pageerror',lambda e:errs.append(str(e)))
    h.route('**/rest/v1/rpc/cliente_barbearias',lambda r:r.fulfill(json=[{'slug':'space','name':'Space Barbearia','logo':None,'prox_dia':None,'prox_min':None,'visitas':2},{'slug':'central','name':'Barbearia Central','logo':None,'prox_dia':'2026-12-09','prox_min':600,'visitas':0}]))
    h.route('**/rest/v1/rpc/busca_barbearias',lambda r:r.fulfill(json=[]))
    h.goto(U+'/buscar.html');h.wait_for_timeout(1200)
    assert h.is_visible('#minhas') and h.locator('#mb-l li').count()==2 and '10:00' in h.inner_text('#mb-l'),h.inner_text('body')[:300]
    h.locator('#minhas').screenshot(path='../s/minhas-home.png')
    print('erros',errs);assert not errs;print('MULTI OK');b.close()
