from ambiente import *
import json
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();errs=[];U='http://127.0.0.1:8765'
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844})
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='text/css') if 'fonts.googleapis' in r.request.url else (r.fulfill(body='/*cdn*/',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort())))
    c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1')
    def pg(u):
        p=c.new_page();p.on('pageerror',lambda e:errs.append(u+': '+str(e)));p.goto(U+u);p.wait_for_timeout(500);return p
    # 1 barbeiro cria conta e barbearia
    p=pg('/space/painel');assert 'Acesso exclusivo do barbeiro' in p.inner_text('main'),p.inner_text('body')[:300]
    p.screenshot(path='../s/r-login.png')
    p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','dono@space.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(400)
    assert 'sua barbearia' in p.inner_text('main').lower();p.fill('#c-n','Space');assert p.input_value('#c-s')=='space';p.fill('#c-w','11955550000');p.click('button[type=submit]');p.wait_for_timeout(700)
    assert p.locator('.topo-pro h1:has-text("Hoje")').count()==1,p.inner_text('body')[:300];p.screenshot(path='../s/r-painel.png')
    p.evaluate("location.hash='ajustes'");p.wait_for_timeout(200);p.click('[data-a=carregar]');p.wait_for_timeout(1500)
    n=len(p.evaluate("__st().bookings"));print('exemplos',n);assert n>20
    # 2 cliente agenda
    k=pg('/space');t=k.inner_text('body');assert 'Barbeiro' not in k.inner_text('nav.tabbar') and 'painel' not in k.inner_html('#app').lower() and '#hoje' not in k.inner_html('#app'),'link painel vazou'
    k.click('.item >> nth=0');k.click('[data-a=svc-ok]');k.locator('.dia:not([disabled])').nth(2).click();k.locator('.hora:not([disabled])').first.click()
    k.fill('#f-nome','Cliente Real');k.fill('#f-tel','11977776666');k.uncheck('input[name=avisar]') if k.locator('input[name=avisar]').count() else None;k.click('button[type=submit]');k.wait_for_timeout(800)
    assert k.locator('.carimbo.pendente').count()==1,k.inner_text('main')[:300];k.screenshot(path='../s/r-cliente.png')
    tokens=k.evaluate("JSON.parse(localStorage.getItem('space-pedidos-space'))");assert len(tokens)==1
    # rotas do painel no link do cliente não abrem
    k.evaluate("location.hash='hoje'");k.wait_for_timeout(200);assert k.locator('.topo-pro').count()==0
    # 3 barbeiro aceita
    p.evaluate("location.hash='hoje'");p.reload();p.wait_for_timeout(900)
    card=p.locator('.pedido:has-text("Cliente Real")');assert card.count()==1
    p.evaluate("window._ab=[];window.open=function(u){_ab.push(typeof u=='string'?u:('T:'+typeof u+' '+String(u)+' '+new Error().stack.slice(0,400)));return {}}");card.locator('[data-a=aceitar]').click();p.wait_for_timeout(500)
    ab=p.evaluate("window._ab");print('ZAP',ab);zap=[u for u in ab if u and u.startswith('https://api.whatsapp.com')];assert len(zap)==1 and '5511977776666' in zap[0] and 'confirmado' in zap[0], ab
    st=[x['status'] for x in p.evaluate("__st().bookings") if x['client_name']=='Cliente Real'];assert st==['confirmado'],st
    k.reload();k.wait_for_timeout(700);k.evaluate("location.hash='meus'");k.wait_for_timeout(300)
    assert k.locator('.etiqueta .pill.confirmado').count()>=1,k.inner_text('main')[:400]
    # 4 conflito: outro cliente tenta mesmo horario via rpc
    r=k.evaluate("""(async()=>{const b=__st().bookings.find(x=>x.client_name=='Cliente Real');const c=supabase.createClient();return (await c.rpc('pedir_horario',{p_slug:'space',p_barber:b.barber_id,p_day:b.day,p_start:b.start_min,p_svc:b.svc,p_name:'Outro',p_phone:'11911112222'})).error})()""");assert r and 'ocupado' in r['message']
    # 5 cliente cancela
    k.locator('[data-a=cli-cancela]').first.click();k.click('[data-a=cli-cancela2]');k.wait_for_timeout(500)
    assert [x['status'] for x in k.evaluate("__st().bookings") if x['client_name']=='Cliente Real']==['cancelado']
    # 6 assinante paga zero
    p.evaluate("location.hash='clientes'");p.wait_for_timeout(300);p.locator('[data-a=assin]').first.click();p.select_option('#as-p','clube-corte');p.click('#dlg button[type=submit]');p.wait_for_timeout(400)
    assert len(p.evaluate("__st().subscribers"))==1
    # 7 sair e acesso bloqueado
    p.evaluate("location.hash='ajustes'");p.wait_for_timeout(200);p.locator('.painel [data-a=sair]').click();p.wait_for_timeout(800)
    assert 'Acesso exclusivo do barbeiro' in p.inner_text('main');p.evaluate("location.hash='clientes'");p.wait_for_timeout(200);assert p.locator('.cli-l').count()==0
    # anon não lê agendamentos direto
    r=p.evaluate("(async()=>(await supabase.createClient().from('bookings').select('*')).error)()");assert r
    # entrar de novo
    p.fill('#l-e','dono@space.com');p.fill('#l-s','errada');p.click('button[type=submit]');p.wait_for_timeout(300);assert 'errados' in p.inner_text('main')
    p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(1200)
    if '/admin' in p.url: p.goto(U+'/space/painel#hoje');p.wait_for_timeout(1200)  # dono do app entra pelo painel do dono
    assert p.locator('.topo-pro').count()==1
    # 8 painel em tablet/desktop
    d=c.new_page();d.set_viewport_size({'width':1366,'height':860});d.goto(U+'/space/painel#agenda');d.wait_for_timeout(900);d.screenshot(path='../s/r-desk.png');assert d.evaluate("document.documentElement.scrollWidth-innerWidth")<=0
    # 10 fechar um dia avisa clientes
    k2=pg('/space');k2.click('.item >> nth=0');k2.click('[data-a=svc-ok]');dias=k2.locator('.dia:not([disabled])');dia=dias.nth(3).get_attribute('data-v');dias.nth(3).click();k2.locator('.hora:not([disabled])').first.click()
    k2.fill('#f-nome','Cliente Fechado');k2.fill('#f-tel','944443333')
    if k2.locator('input[name=avisar]').count():k2.uncheck('input[name=avisar]')
    k2.click('button[type=submit]');k2.wait_for_timeout(800)
    assert k2.locator('a:has-text("Avisar o barbeiro")').count()==0 and 'Seu pedido já chegou para' in k2.inner_text('main'), k2.inner_text('main')[:300]
    # notificação é padrão: o app pede a permissão sozinho ao enviar (o navegador de teste nega, então aparece o aviso de bloqueado)
    assert k2.locator('[data-a=push]').count()==1 or 'Notificações bloqueadas' in k2.inner_text('main'), k2.inner_text('main')[:400]
    d.evaluate(f"U.ad='{dia}';location.hash='agenda'");d.wait_for_timeout(300);d.evaluate("Store.recarregaPainel().then(atualiza)");d.wait_for_timeout(400)
    d.click('[data-a=fechar]');d.fill('#fz-m','Feriado municipal');d.click('#dlg button[type=submit]');d.wait_for_timeout(200)
    assert 'Cliente Fechado' in d.inner_text('#dlg'),d.inner_text('#dlg');d.click('#dlg button[type=submit]');d.wait_for_timeout(900)
    bk=[x for x in d.evaluate("__st().bookings") if x['client_name']=='Cliente Fechado'][0];assert bk['status']=='cancelado' and bk['cancelado_por']=='barbeiro' and bk['motivo']=='Feriado municipal',bk
    d.screenshot(path='../s/r-fechado.png')
    k2.reload();k2.wait_for_timeout(700);k2.click('.item >> nth=0');k2.click('[data-a=svc-ok]');k2.wait_for_timeout(200)
    assert k2.locator(f'.dia[data-v="{dia}"][disabled]').count()==1,'dia fechado ainda aberto para cliente'
    r=k2.evaluate(f"(async()=>(await supabase.createClient().rpc('pedir_horario',{{p_slug:'space',p_barber:'rafael',p_day:'{dia}',p_start:600,p_svc:'corte',p_name:'X',p_phone:'11900001111'}})).error)()");assert r and 'fechado' in r['message']
    # reabrir
    d.evaluate("location.hash='ajustes'");d.wait_for_timeout(300);d.locator('.painel [data-a=reabrir]').first.click();d.wait_for_timeout(500)
    assert not d.evaluate("C().fechados||[]")
    # 11 folga semanal do barbeiro
    d.locator('[data-a=ed-bar][data-v=rafael]').click();d.uncheck('#dlg input[name=dia][value="6"]');d.click('#dlg button[type=submit]');d.wait_for_timeout(500)
    assert 6 not in [b for b in d.evaluate("C().barbers.find(b=>b.id=='rafael').dias")]
    assert d.evaluate("(()=>{let k=hoje();while(D(k).getDay()!=6)k=soma(k,1);return atende('rafael',k)})()")==False
    # 12 cartão de notificação do barbeiro
    # cliente e barbeiro estão no mesmo navegador de teste: a permissão negada ao cliente vale para o site todo
    d.evaluate("location.hash='hoje'");d.wait_for_timeout(300);assert d.locator('[data-a=push][data-v=barbeiro]').count()==1 or (d.evaluate("Notification.permission")=='denied' and 'Notificações bloqueadas' in d.inner_text('main'))
    # 9 barbearia inexistente
    x=pg('/nao-existe');assert 'não encontrada' in x.inner_text('body').lower()
    b.close()
print('errs',errs);print('REAL OK')
