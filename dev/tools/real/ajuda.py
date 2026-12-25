# Central de ajuda (IA) e portal de chamados do dono. Usa o banco falso (mock.js), nada real.
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    def ctx(w=390,h=844,extra=''):
        c=b.new_context(viewport={'width':w,'height':h})
        c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
        c.add_init_script(MOCK+"\ntry{sessionStorage.setItem('ban_instalar-cli','1');sessionStorage.setItem('ban_push-cli','1')}catch(e){}"+extra);return c
    def pg(c,u):
        p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+u);p.wait_for_timeout(700);return p
    c=ctx();p=pg(c,'/space')
    # 1) cliente: botão visível, abre, sugestão responde com link clicável
    bt=p.locator('#ajd-btn');assert bt.is_visible();bb=bt.bounding_box();assert bb['width']>=44 and bb['height']>=44,bb
    bt.click();p.wait_for_selector('#ajd:not([hidden])');p.wait_for_timeout(300)
    assert 'Ajuda DreewSolution' in p.inner_text('#ajd');assert p.locator('.ajd-sug .chip').count()==3
    p.screenshot(path=TMP+'/ajd-cli-aberto.png')
    p.locator('.ajd-sug .chip').first.click();p.wait_for_selector('.ajd-m.ajd-ia >> nth=1')
    assert p.locator('.ajd-m.ajd-eu').count()==1 and p.locator('.ajd-m.ajd-ia a[href^="https://dreewsolution.vercel.app/buscar"]').count()==1
    ctxs=p.evaluate('window.__ajuda');last=[x for x in ctxs if x.get('conversa') and not x.get('acao')][-1]
    assert last['contexto']['papel']=='cliente' and last['contexto']['slug']=='space' and last['conversa'][-1]['role']=='user',last
    # digitar e enviar; conversa continua após fechar e abrir
    p.fill('#ajd-t','Como cancelo?');p.press('#ajd-t','Enter');p.wait_for_selector('.ajd-m.ajd-ia >> nth=2')
    p.keyboard.press('Escape');p.wait_for_timeout(200);assert p.locator('#ajd').is_hidden()
    p.click('#ajd-btn');p.wait_for_timeout(300);assert p.locator('.ajd-m.ajd-eu').count()==2
    p.screenshot(path=TMP+'/ajd-cli-conversa.png')
    # 2) abrir chamado pelo formulário
    p.click('[data-a=ajd-form]');p.fill('#ajd-n','Ana Souza');p.fill('#ajd-c','11988887777');p.fill('#ajd-m','Não recebi a confirmação do meu horário.')
    p.click('#ajd button[type=submit]');p.wait_for_selector('#ajd .ajd-ok');assert 'aberto' in p.inner_text('#ajd').lower()
    p.screenshot(path=TMP+'/ajd-cli-chamado.png')
    # 3) IA desligada: vai direto ao formulário (contexto separado)
    c2=ctx(extra="\nwindow.__ajudaIA=false;");q=pg(c2,'/space');q.click('#ajd-btn');q.wait_for_timeout(500)
    assert q.locator('#ajd form[data-f=ajdchamado]').count()==1,'sem IA deveria mostrar formulário';c2.close()
    # 4) painel do barbeiro (primeira conta = dono do app no banco falso)
    p=pg(c,'/space/painel');p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','v@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(500)
    p.fill('#c-n','Barbearia Bryan');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(1500)
    if p.locator('#ban.on').count():p.click('#ban [data-a=ban-nao]');p.wait_for_timeout(300)
    tb=p.locator('.tabbar').bounding_box();bb=p.locator('#ajd-btn').bounding_box()
    assert bb['y']+bb['height']<=tb['y'],(bb,tb)
    p.click('#ajd-btn');p.wait_for_timeout(300);assert 'Não chegou o WhatsApp do pedido' in p.inner_text('.ajd-sug')
    p.screenshot(path=TMP+'/ajd-barbeiro.png');p.evaluate("Store.sb.auth.signOut()");p.close()
    # 5) dono: aba Chamados lista o chamado, muda status e salva anotação
    a=pg(c,'/admin');a.set_viewport_size({'width':1366,'height':900})
    a.fill('#l-e','v@b.com');a.fill('#l-s','senha1234');a.click('button[type=submit]');a.wait_for_timeout(1200)
    assert a.locator('#ajd-btn').count()==0,'dono não vê o botão de ajuda'
    a.click('[data-a=adm-aba][data-v=chamados]');a.wait_for_timeout(600)
    t=a.inner_text('main');assert 'Não recebi a confirmação' in t and 'Ana Souza' in t,t[:500]
    assert a.locator('.adm-abas [data-v=chamados] .adm-badge').inner_text()=='1'
    assert a.locator('.ch-card a[href*="api.whatsapp.com"],.ch-card a[href^="whatsapp:"],.ch-card a[href^="intent:"]').count()==1
    a.screenshot(path=TMP+'/ajd-dono.png',full_page=True)
    cid=a.locator('.ch-card textarea').first.get_attribute('id');a.fill('#'+cid,'Liguei para a cliente.')
    a.click('.ch-card [data-a=adm-ch-status][data-v$="|resolvido"]');a.wait_for_timeout(500)
    assert 'resolvidos (1)' in a.inner_text('main').lower() and a.locator('.adm-abas [data-v=chamados] .adm-badge').count()==0
    assert a.input_value('#'+cid)=='Liguei para a cliente.'
    c.close();b.close()
assert not errs,errs
print('AJUDA OK')
