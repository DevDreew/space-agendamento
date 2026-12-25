# Sinal no Pix, produtos, check-in pelo QR e capa da barbearia.
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();errs=[];U='http://127.0.0.1:8765'
def crc(s):
    c=0xFFFF
    for ch in s:
        c^=ord(ch)<<8
        for _ in range(8): c=((c<<1)^0x1021)&0xFFFF if c&0x8000 else (c<<1)&0xFFFF
    return '%04X'%c
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844})
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='text/css') if 'fonts.googleapis' in r.request.url else (r.fulfill(body='/*cdn*/',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort())))
    c.add_init_script("try{['instalar','push','instalar-cli','push-cli'].forEach(k=>sessionStorage.setItem('ban_'+k,'1'))}catch(e){}");c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1')
    def pg(u):
        p=c.new_page();p.on('pageerror',lambda e:errs.append(u+': '+str(e)));p.goto(U+u);p.wait_for_timeout(600);return p
    p=pg('/modelo/painel')
    p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','dono@modelo.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(400)
    p.fill('#c-n','Barbearia Modelo');p.fill('#c-s','modelo');p.fill('#c-w','11955550000');p.click('button[type=submit]');p.wait_for_timeout(800)
    # 1 sinal no Pix pelo Ajustes
    p.evaluate("location.hash='ajustes'");p.wait_for_timeout(400)
    f=p.locator('form[data-f=sinal]');f.locator('input[name=ativo]').check();f.locator('input[name=faltas]').fill('1');f.locator('input[name=valor]').fill('15')
    f.locator('select[name=tipo]').select_option('celular');f.locator('input[name=pix]').fill('11955550000');f.locator('input[name=nome]').fill('Barbearia Modelo');f.locator('input[name=cidade]').fill('Barueri')
    f.locator('button[type=submit]').click();p.wait_for_timeout(500)
    sn=p.evaluate("C().sinal");assert sn['ativo'] and sn['valor']==15 and sn['faltas']==1,sn
    # chave errada é recusada
    f=p.locator('form[data-f=sinal]');f.locator('select[name=tipo]').select_option('cpf');f.locator('input[name=pix]').fill('123');f.locator('button[type=submit]').click();p.wait_for_timeout(300)
    assert p.evaluate("C().sinal.tipo")=='celular','chave inválida foi salva'
    p.reload();p.wait_for_timeout(700)
    # 2 produto
    p.locator('[data-a=ed-prod][data-v=""]').click();p.fill('#pd-n','Pomada modeladora');p.fill('#pd-p','45');p.fill('#pd-d','Efeito matte');p.click('#dlg button[type=submit]');p.wait_for_timeout(500)
    pr=p.evaluate("C().produtos");assert len(pr)==1 and pr[0]['price']==45,pr
    assert p.locator('.qr-bal svg').count()==1,'QR do balcão não desenhou'
    # cliente que já faltou uma vez
    p.evaluate("""(()=>{const s=JSON.parse(localStorage.getItem('__mockdb'));const sh=s.shops.find(x=>x.slug=='modelo');s.bookings.push({id:crypto.randomUUID(),manage_token:crypto.randomUUID(),shop_id:sh.id,barber_id:sh.config.barbers[0].id,day:'2026-11-20',start_min:600,dur:40,svc:'corte',svc_name:'Corte',price:50,status:'nao-veio',client_name:'Lucas Andrade',client_phone:'11977776666',note:'',is_example:false,created_at:new Date().toISOString(),sinal:0,sinal_pago:false,chegou_em:null,produtos:[]});localStorage.setItem('__mockdb',JSON.stringify(s))})()""")
    # 3 cliente marca: aparece o aviso e o Pix
    k=pg('/modelo');assert k.locator('.vitrine .vt-c').count()==1 and k.locator('.vitrine [data-a=separar]').count()==0
    k.click('.item >> nth=0');k.click('[data-a=svc-ok]');k.locator('.dia:not([disabled])').nth(1).click();k.locator('.hora:not([disabled])').first.click()
    k.fill('#f-nome','Lucas Andrade');k.fill('#f-tel','11977776666');k.press('#f-tel','Tab');k.wait_for_timeout(500)
    assert k.locator('#sinal-aviso:not([hidden])').count()==1 and 'R$ 15' in k.inner_text('#sinal-aviso').replace('\xa0',' '),k.inner_text('main')[-500:]
    if k.locator('input[name=avisar]').count():k.uncheck('input[name=avisar]')
    k.click('button[type=submit]');k.wait_for_timeout(1200)
    assert k.locator('.sinal-card').count()==1,k.inner_text('main')[:500]
    k.wait_for_timeout(600);assert k.locator('.sinal-qr svg').count()==1,('QR do Pix não desenhou',k.inner_html('.sinal-card')[:600],k.evaluate('typeof qrcode'))
    cc=k.locator('.sinal-card [data-a=pix-copia]').get_attribute('data-v');assert cc.startswith('000201') and '540515.00' in cc and '+5511955550000' in cc and crc(cc[:-4])==cc[-4:],cc
    k.screenshot(path='../s/n-pix.png',full_page=True)
    bk=[x for x in k.evaluate("__st().bookings") if x['client_name']=='Lucas Andrade' and x['status']=='pendente'][0];assert bk['sinal']==15
    # cliente sem falta não paga sinal
    r=k.evaluate("(async()=>(await supabase.createClient().rpc('sinal_para',{p_slug:'modelo',p_phone:'11911112222'})).data)()");assert r==0
    # 4 separar produto para o horário
    k.evaluate("location.hash='meus'");k.wait_for_timeout(500);k.locator('.vitrine [data-a=separar]').first.click();k.wait_for_timeout(600)
    bk=[x for x in k.evaluate("__st().bookings") if x['id']==bk['id']][0];assert len(bk['produtos'])==1 and bk['produtos'][0]['name']=='Pomada modeladora',bk
    assert 'Separado' in k.inner_text('main')
    # 5 barbeiro vê sinal, falta e produto; confirma o sinal
    p.evaluate("location.hash='hoje'");p.reload();p.wait_for_timeout(1000)
    card=p.locator('.pedido:has-text("Lucas Andrade")');t=card.inner_text();assert 'aguardando Pix' in t and '1 falta' in t and 'Pomada' in t,t
    p.screenshot(path='../s/n-pedido.png',full_page=True)
    card.locator('[data-a=sinal-ok]').click();p.wait_for_timeout(700)
    assert [x for x in p.evaluate("__st().bookings") if x['id']==bk['id']][0]['sinal_pago']
    assert 'Sinal pago' in p.locator('.pedido:has-text("Lucas Andrade")').inner_text()
    k.reload();k.wait_for_timeout(800);assert k.locator('.sinal-ok').count()>=1 and k.locator('.sinal-card').count()==0,k.inner_text('main')[:400]
    # 6 atendido: produto separado vira venda
    p.evaluate("window.open=function(){return {}}");p.locator('.pedido:has-text("Lucas Andrade") [data-a=aceitar]').click();p.wait_for_timeout(600)
    p.evaluate(f"ACOES.st(todos().find(x=>x.id=='{bk['id']}').o+'|{bk['id']}|concluido')");p.wait_for_timeout(700);p.evaluate("if(document.querySelector('#dlg')&&document.querySelector('#dlg').open&&/Atendimento registrado/i.test(document.querySelector('#dlg').innerText))document.querySelector('#dlg').close()")
    v=p.evaluate("__st().vendas");assert len(v)==1 and v[0]['total']==45 and v[0]['booking_id']==bk['id'],v
    # 7 venda no balcão, sem horário
    p.evaluate("location.hash='hoje'");p.wait_for_timeout(400);p.click('[data-a=vender]');p.click('#dlg [data-a=vd-mais]');p.click('#dlg [data-a=vd-mais]');p.wait_for_timeout(100)
    assert 'R$ 90' in p.inner_text('#dlg .vd-tot').replace('\xa0',' '),p.inner_text('#dlg');p.click('#dlg [data-a=vd-ok]');p.wait_for_timeout(700)
    v=p.evaluate("__st().vendas");assert len(v)==2 and v[1]['total']==90 and v[1]['itens'][0]['q']==2,v
    assert 'R$ 90' in p.inner_text('.kpis').replace('\xa0',' '),p.inner_text('.kpis')
    p.evaluate("location.hash='resultados'");p.wait_for_timeout(500);t=p.inner_text('main').lower();assert 'produtos vendidos' in t and 'produtos por barbeiro' in t,t[:900]
    p.screenshot(path='../s/n-resultados.png',full_page=True)
    # 8 check-in pelo QR do balcão (pelo WhatsApp)
    hj=p.evaluate("hoje()");bar=p.evaluate("C().barbers[0].id")
    r=p.evaluate(f"(async()=>(await supabase.createClient().rpc('pedir_horario',{{p_slug:'modelo',p_barber:'{bar}',p_day:'{hj}',p_start:1170,p_svc:'corte',p_name:'Pedro Lima',p_phone:'11966665555'}})).error)()");assert not r,r
    q=pg('/modelo/chegou');assert 'bem-vindo' in q.inner_text('main').lower(),q.inner_text('main')[:300]
    assert q.locator('nav.tabbar a[href="#chegou"].on').count()==1
    q.fill('#ck-t','11966665555');q.click('form[data-f=chegou] button[type=submit]');q.wait_for_timeout(700)
    assert 'pronto, pedro' in q.inner_text('main').lower(),q.inner_text('main')[:300]
    assert [x for x in q.evaluate("__st().bookings") if x['client_name']=='Pedro Lima'][0]['chegou_em']
    q.screenshot(path='../s/n-chegou.png',full_page=True)
    q2=pg('/modelo/chegou');q2.fill('#ck-t','11900000000');q2.click('form[data-f=chegou] button[type=submit]');q2.wait_for_timeout(600);assert 'não achamos' in q2.inner_text('main').lower()
    p.evaluate("location.hash='hoje'");p.reload();p.wait_for_timeout(900);assert 'chegou' in p.locator(':is(.pedido,.fila>*):has-text("Pedro Lima")').first.inner_text().lower()  # pedido vencido fica só na fila
    # link de barbeiro continua funcionando
    lb=pg('/modelo/'+bar);assert lb.evaluate("U.barber")==bar
    # 9 capa com logo no celular
    p.evaluate("Store.salvaCfg(Object.assign({},C(),{fachada:'data:image/svg+xml;base64,'+btoa('<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"16\" height=\"9\"><rect width=\"16\" height=\"9\" fill=\"#8a6\"/></svg>'),logo:'data:image/svg+xml;base64,'+btoa('<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"9\" height=\"9\"><rect width=\"9\" height=\"9\" fill=\"#d4ab5f\"/></svg>')}))");p.wait_for_timeout(400)
    m=pg('/modelo');assert m.locator('.logo-capa').is_visible() and m.locator('.capa .fachada').is_visible();m.screenshot(path='../s/n-capa.png')
    assert m.evaluate("document.documentElement.scrollWidth-innerWidth")<=0
    assert not errs,errs
    print('NOVOS OK')
