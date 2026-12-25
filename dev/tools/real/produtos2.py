# Produtos: oferta na hora de marcar, estoque, combo, recompra, comissão e categorias.
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();errs=[];U='http://127.0.0.1:8765'
N=lambda t:t.replace('\xa0',' ')
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844})
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='text/css') if 'fonts.googleapis' in r.request.url else (r.fulfill(body='/*cdn*/',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort())))
    c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1')
    def pg(u):
        p=c.new_page();p.on('pageerror',lambda e:errs.append(u+': '+str(e)));p.goto(U+u);p.wait_for_timeout(600);return p
    p=pg('/loja2/painel')
    p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','dono@loja2.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(400)
    p.fill('#c-n','Loja Dois');p.fill('#c-s','loja2');p.fill('#c-w','11955550000');p.click('button[type=submit]');p.wait_for_timeout(800)
    p.evaluate("location.hash='ajustes'");p.wait_for_timeout(400)
    # 1 cadastro com combo, categoria e estoque
    p.locator('[data-a=ed-prod][data-v=""]').click();p.fill('#pd-n','Pomada');p.fill('#pd-p','45');p.fill('#pd-cb','35');p.select_option('#pd-c','Cabelo')
    p.check('#dlg input[name=controla]');p.fill('#pd-q','3');p.fill('#pd-m','1');p.click('#dlg button[type=submit]');p.wait_for_timeout(600)
    p.locator('[data-a=ed-prod][data-v=""]').click();p.fill('#pd-n','Óleo de barba');p.fill('#pd-p','40');p.select_option('#pd-c','Barba');p.click('#dlg button[type=submit]');p.wait_for_timeout(600)
    pr=p.evaluate("C().produtos");pom=[x for x in pr if x['name']=='Pomada'][0];assert pom['combo']==35 and pom['cat']=='Cabelo',pr
    assert p.evaluate(f"Store.estoque['{pom['id']}'].qtd")==3
    assert '3 em estoque' in N(p.inner_text('main'))
    # combo maior que o preço é recusado
    p.locator(f'[data-a=ed-prod][data-v="{pom["id"]}"]').click();p.fill('#pd-cb','50');p.click('#dlg button[type=submit]');p.wait_for_timeout(300);assert p.evaluate("C().produtos[0].combo")==35;p.click('#dlg [data-a=fecha]') if p.locator('#dlg [data-a=fecha]').count() else p.keyboard.press('Escape')
    p.keyboard.press('Escape');p.wait_for_timeout(200)
    p.fill('#pd-com','10');p.locator('form[data-f=comissao] button[type=submit]').click();p.wait_for_timeout(400);assert p.evaluate("C().comissaoProd")==10
    # 2 cliente: oferta na hora de marcar
    k=pg('/loja2');k.click('.item >> nth=0');k.click('[data-a=svc-ok]');k.locator('.dia:not([disabled])').nth(1).click();k.locator('.hora:not([disabled])').first.click()
    assert k.locator('.levar .lv-i').count()==2,k.inner_text('main')[:500]
    k.fill('#f-nome','Ana Souza');k.locator('.lv-i:has-text("Pomada")').click();k.wait_for_timeout(200)
    assert k.input_value('#f-nome')=='Ana Souza','nome sumiu ao escolher produto'
    t=N(k.inner_text('.comanda'));assert '1× Pomada' in t and 'R$ 35' in t,t
    k.screenshot(path='../s/p-levar.png',full_page=True)
    k.fill('#f-tel','11944443333')
    if k.locator('input[name=avisar]').count():k.uncheck('input[name=avisar]')
    k.click('button[type=submit]');k.wait_for_timeout(1000)
    bk=[x for x in k.evaluate("__st().bookings") if x['client_name']=='Ana Souza'][0];assert bk['produtos']==[{'id':pom['id'],'name':'Pomada','price':35,'q':1}],bk['produtos']
    assert '1× Pomada' in N(k.inner_text('.comanda')),k.inner_text('main')[:400]
    # 3 venda no balcão desconta e não passa do estoque
    p.evaluate("location.hash='hoje'");p.reload();p.wait_for_timeout(900)
    p.click('[data-a=vender]');p.fill('#vd-cl','(11) 94444-3333');p.locator('#dlg').screenshot(path='../s/p-venda-cli.png');p.locator('#dlg .vd-i:has-text("Pomada") [data-a=vd-mais]').click();p.locator('#dlg .vd-i:has-text("Pomada") [data-a=vd-mais]').click();p.locator('#dlg .vd-i:has-text("Pomada") [data-a=vd-mais]').click();p.wait_for_timeout(100)
    assert '3 em estoque' in p.inner_text('#dlg') and 'R$ 135' in N(p.inner_text('#dlg .vd-tot'))
    p.locator('#dlg .vd-i:has-text("Pomada") [data-a=vd-mais]').click();p.wait_for_timeout(150);assert 'R$ 135' in N(p.inner_text('#dlg .vd-tot')),'passou do estoque'
    p.locator('#dlg .vd-i:has-text("Pomada") [data-a=vd-menos]').click();p.click('#dlg [data-a=vd-ok]');p.wait_for_timeout(800)
    assert p.evaluate(f"Store.estoque['{pom['id']}'].qtd")==1
    vd=[x for x in p.evaluate("__st().vendas") if x.get('cliente_tel')][-1];assert vd['cliente_tel']=='11944443333' and vd['cliente_nome']=='Ana Souza',vd
    assert p.locator('.bloco.baixa:has-text("Estoque baixo")').count()==1,p.inner_text('main')[:800]
    # 4 atendido com produto separado: esgota e some da vitrine
    p.evaluate("window.open=function(){return {}}");p.locator('.pedido:has-text("Ana Souza") [data-a=aceitar]').click();p.wait_for_timeout(500)
    p.evaluate(f"ACOES.st(todos().find(x=>x.id=='{bk['id']}').o+'|{bk['id']}|concluido')");p.wait_for_timeout(900);p.evaluate("if(document.querySelector('#dlg')&&document.querySelector('#dlg').open&&/Atendimento registrado/i.test(document.querySelector('#dlg').innerText))document.querySelector('#dlg').close()")
    assert p.evaluate(f"Store.estoque['{pom['id']}'].qtd")==0
    assert 'Esgotado' in p.inner_text('.bloco.baixa'),p.inner_text('.bloco.baixa')
    p.evaluate("location.hash='clientes'");p.wait_for_timeout(500);t=N(p.inner_text('.cli-l:has-text("Ana Souza")'));assert 'Comprou 3× Pomada' in t,t
    p.locator('.cli-l:has-text("Ana Souza")').screenshot(path='../s/p-cli-compras.png')
    p.evaluate("location.hash='hoje'");p.wait_for_timeout(300)
    k2=pg('/loja2');k2.wait_for_timeout(500);assert k2.locator('.vt-c:has-text("Pomada")').count()==0 and k2.locator('.vt-c:has-text("Óleo")').count()==1
    k2.click('.item >> nth=0');k2.click('[data-a=svc-ok]');k2.locator('.dia:not([disabled])').nth(2).click();k2.locator('.hora:not([disabled])').first.click()
    assert k2.locator('.lv-i:has-text("Pomada")').count()==0 and k2.locator('.lv-i').count()==1
    # 5 repor pelo aviso
    p.locator('.bloco.baixa [data-a=repor]').click();p.fill('#rp-n','5');p.click('#dlg button[type=submit]');p.wait_for_timeout(700)
    assert p.evaluate(f"Store.estoque['{pom['id']}'].qtd")==5 and p.locator('.bloco.baixa:has-text("Estoque baixo")').count()==0
    # 6 mais vendido e categorias
    p.evaluate("Store.salvaCfg(Object.assign({},C(),{produtos:C().produtos.concat([{id:'px1',name:'Shampoo',price:30,cat:'Cabelo',ativo:true},{id:'px2',name:'Pente',price:15,cat:'Acessórios',ativo:true}])}))");p.wait_for_timeout(500)
    k3=pg('/loja2');k3.wait_for_timeout(600)
    assert k3.locator('.vt-c:has-text("Pomada") .vt-top').count()==1,k3.inner_html('.vitrine')[:600]
    assert k3.locator('.vitrine [data-a=vt-cat]').count()==4
    assert 'levando junto com o corte' in N(k3.inner_text('.vitrine'))
    k3.locator('.vitrine [data-a=vt-cat][data-v="Barba"]').click();k3.wait_for_timeout(200);assert k3.locator('.vt-c').count()==1
    k3.screenshot(path='../s/p-vitrine.png',full_page=True)
    # 7 recompra: quem levou há um mês aparece para oferecer
    p.evaluate("""(()=>{const s=JSON.parse(localStorage.getItem('__mockdb'));const sh=s.shops.find(x=>x.slug=='loja2');const d=new Date(Date.now()-30*864e5),dd=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');const id=crypto.randomUUID();s.bookings.push({id,manage_token:crypto.randomUUID(),shop_id:sh.id,barber_id:sh.config.barbers[0].id,day:dd,start_min:600,dur:40,svc:'corte',svc_name:'Corte',price:50,status:'concluido',client_name:'Bruno Reis',client_phone:'11922223333',note:'',is_example:false,created_at:d.toISOString(),sinal:0,sinal_pago:false,chegou_em:null,produtos:[]});s.vendas.push({id:crypto.randomUUID(),shop_id:sh.id,barber_id:sh.config.barbers[0].id,booking_id:id,day:dd,itens:[{id:'px1',name:'Shampoo',price:30,q:1}],total:30,criado:d.toISOString()});localStorage.setItem('__mockdb',JSON.stringify(s))})()""")
    p.reload();p.wait_for_timeout(1000)
    r=p.locator('.bloco:has-text("Oferecer de novo")');assert r.count()==1 and 'Bruno Reis' in r.inner_text() and 'Shampoo' in r.inner_text(),p.inner_text('main')[:900]
    assert 'Shampoo' in r.locator('a').get_attribute('href').replace('%20',' ')
    p.screenshot(path='../s/p-hoje.png',full_page=True)
    # 8 comissão nos resultados
    p.evaluate("location.hash='resultados'");p.wait_for_timeout(500);t=N(p.inner_text('main')).lower();assert 'comissão de 10%' in t,t[-600:]
    assert not errs,errs
    print('PRODUTOS2 OK')
