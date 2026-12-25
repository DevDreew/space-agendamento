# WhatsApp automático ligado (robô só fala com o barbeiro): o cliente toca em Pedir e não abre WhatsApp nenhum;
# ao aceitar, abre o WhatsApp DO BARBEIRO com a confirmação pronta para o cliente (o número do app nunca manda mensagem ao cliente).
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765'
SPY="window._abriu=0;window.open=function(){window._abriu++;return {close(){},location:{},document:{write(){}}}};0"
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    for ua in [None,'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36']:
        c=b.new_context(viewport={'width':390,'height':844},**({'user_agent':ua,'is_mobile':True} if ua else {}));c.add_init_script('window._pediuAviso=1;localStorage.setItem("mock-zap","1")')
        c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='/*cdn*/',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
        c.add_init_script(MOCK);errs=[]
        p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+'/space/painel');p.wait_for_timeout(500);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','v@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(500);p.fill('#c-n','Space');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(900)
        k=c.new_page();k.on('pageerror',lambda e:errs.append(str(e)));k.goto(U+'/space');k.wait_for_timeout(700);k.evaluate(SPY)
        assert k.evaluate('Store.zapAuto')==False # o robô antigo foi desligado: quem avisa é a Meta, pelo servidor
        k.click('.item >> nth=0');k.click('[data-a=svc-ok]');k.locator('.dia:not([disabled])').nth(1).click();k.locator('.hora:not([disabled])').first.click()
        k.fill('#f-nome','Ana Souza');k.fill('#f-tel','11955554444')
        if k.locator('input[name=avisar]').count():k.uncheck('input[name=avisar]')
        url0=k.url;k.click('#b-pedir');k.wait_for_timeout(1000)
        t=k.inner_text('main');assert 'não precisa enviar nada' in t and k.evaluate('_abriu')==0 and k.url==url0 and 'Enviar no WhatsApp' not in t, (t[:300],k.evaluate('_abriu'),k.url)
        p.reload();p.wait_for_timeout(1200);p.evaluate(SPY);u1=p.url
        ped=p.inner_text('.pedido >> nth=0');assert '(11) 95555-4444' in ped, ped
        assert p.locator('.pedido >> nth=0').locator('a.tel-zap').count()==1
        p.evaluate("window.open=function(u){window._url=u;window._abriu++;return {close(){}}};0")
        nav=[];p.on('request',lambda r:nav.append(r.url) if ('wa.me' in r.url or 'whatsapp.com' in r.url) else None)
        p.locator('[data-a=aceitar]').first.click();p.wait_for_timeout(900)
        u=p.evaluate('window._url') or '';tt=p.inner_text('#toast') if p.locator('#toast').count() else ''
        # mesmo com o robô ligado, a confirmação vai do WhatsApp do barbeiro para o cliente (um toque)
        alvo=(u or '')+' '.join(nav)
        assert 'No WhatsApp que abriu' in tt, tt
        if not ua: assert ('wa.me/5511955554444' in alvo or 'phone=5511955554444' in alvo) and 'confirmad' in __import__('urllib.parse').parse.unquote(alvo).lower(), (u,nav,tt)
        assert 'WhatsApp dele' not in tt, tt
        print('aceitar com zap automático ->', tt[:90])
        assert not errs, errs
        c.close()
    print('ZAPAUTO OK');b.close()
