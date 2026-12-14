# Regra atual (14/12/2026): o número do app nunca envia. Quem conversa é cliente e barbeiro:
# ao marcar, o WhatsApp do cliente abre com o pedido pronto para o barbeiro (com o link do painel);
# o barbeiro aceita ou recusa no painel e manda a confirmação ao cliente com um toque.
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765'
SPY="""window._zap=[];window.open=function(){const j={closed:false,close(){this.closed=true;_zap.push('FECHOU')},document:{write(){}},location:{}};Object.defineProperty(j.location,'href',{set(v){_zap.push(v)}});return j}"""
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844})
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='/*cdn*/',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
    c.add_init_script(MOCK)
    p=c.new_page();p.goto(U+'/space/painel');p.wait_for_timeout(500);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','v@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(500)
    p.fill('#c-n','Space');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(900)
    # dá WhatsApp próprio ao primeiro barbeiro
    p.evaluate("location.hash='ajustes'");p.wait_for_timeout(500)
    p.locator('[data-a=ed-bar]').first.click();p.wait_for_timeout(300)
    nome=p.input_value('#t-n');p.fill('#t-w','21 98888-7777');p.click('#dlg button[type=submit]');p.wait_for_timeout(600)
    bid=p.evaluate(f"C().barbers.find(b=>b.name=={nome!r}).id");print('barbeiro',nome,bid,p.evaluate(f"C().barbers.find(b=>b.id=={bid!r}).whatsapp"))
    def pede(path):
        k=c.new_page();k.goto(U+path);k.wait_for_timeout(700);k.evaluate(SPY)
        k.click('.item >> nth=0');k.click('[data-a=svc-ok]');k.locator('.dia:not([disabled])').nth(2).click();k.locator('.hora:not([disabled])').first.click()
        k.fill('#f-nome','Ana Souza');k.fill('#f-tel','940039508')
        if k.locator('input[name=avisar]').count():k.uncheck('input[name=avisar]')
        k.click('#b-pedir');k.wait_for_timeout(1000);z=k.evaluate('_zap');t=k.inner_text('main');k.close();return z,t
    import urllib.parse as up
    slug=p.evaluate("slugify(C().barbers[0].name)") if False else None
    z,t=pede('/space/'+p.evaluate(f"(function(n){{return n.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')}})({nome!r})"))
    # regra: o WhatsApp do cliente abre com o pedido para o barbeiro do link, com o link do painel
    w=[up.unquote(x) for x in z if 'wa.me' in x or 'whatsapp' in x];assert w,z
    assert '5521988887777' in w[0],w[0]
    assert 'Novo agendamento' in w[0] and 'Ana Souza' in w[0] and '/space/painel' in w[0] and 'aceitar ou recusar' in w[0],w[0]
    assert 'Falta só um passo' in t and 'Enviar no WhatsApp' in t,t[:500]
    print('MENSAGEM AO BARBEIRO:\n'+w[0].split('text=')[-1])
    bk=[x for x in p.evaluate("__st().bookings") if x['client_name']=='Ana Souza'];assert bk and bk[-1]['barber_id']==bid and bk[-1]['status']=='pendente',bk[-1:]
    assert p.evaluate("C().barbers.find(b=>b.id=="+repr(bid)+").whatsapp").replace(' ','').replace('-','').endswith('988887777')
    print('pedido pelo link do barbeiro: WhatsApp aberto para',nome)
    z,t=pede('/space')
    assert [x for x in z if 'wa.me' in x or 'whatsapp' in x],z
    assert len([x for x in p.evaluate("__st().bookings") if x['client_name']=='Ana Souza'])==2
    p.reload();p.wait_for_timeout(900);p.evaluate("location.hash='hoje'");p.wait_for_timeout(400)
    assert p.locator('.pedido:has-text("Ana Souza")').count()>=1,p.inner_text('main')[:400]
    # cliente cancela pelo Meus horários: o WhatsApp dele abre com o aviso para o barbeiro
    k=c.new_page();k.goto(U+'/space#meus');k.wait_for_timeout(800);k.evaluate(SPY)
    k.locator('[data-a=cli-cancela]').first.click();k.wait_for_timeout(300);k.click('[data-a=cli-cancela2]');k.wait_for_timeout(900)
    z=k.evaluate('_zap');w=[up.unquote(x) for x in z if 'wa.me' in x or 'whatsapp' in x];assert w,z;print('CANCELAMENTO AO BARBEIRO:\n'+w[0].split('text=')[-1])
    assert [x for x in p.evaluate("__st().bookings") if x['client_name']=='Ana Souza' and x['status']=='cancelado'],'cancelamento não registrou'
    print('ZAP OK');b.close()
