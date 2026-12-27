# Etapa 4: Ajustes no celular em lista (abre e fecha), pedido no topo de Hoje e foco do teclado.
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js',encoding='utf-8').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);c=b.new_context(viewport={'width':390,'height':844},reduced_motion='reduce')
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
    c.add_init_script("try{if(!sessionStorage.getItem('aj-abertos'))sessionStorage.setItem('aj-abertos','[]');for(const k of ['ban_instalar','ban_push','ban_app'])sessionStorage.setItem(k,'1')}catch(e){}");c.add_init_script(MOCK)
    p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+'/space/painel');p.wait_for_timeout(600)
    p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','dono@app.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(400)
    p.fill('#c-n','Space Barbearia');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(900)
    p.click('.m-topo a[href="#ajustes"]');p.wait_for_timeout(400)
    assert p.evaluate("document.activeElement.innerText")=='Ajustes','ao trocar de tela o foco vai para o título'
    assert p.locator('.m-topo a[aria-current=page]').get_attribute('aria-label')=='Ajustes'
    bt=p.locator('.aj-abre');n=bt.count();assert n>=14,n
    assert p.locator('.aj .painel:not(.fechado)').count()==0 and not p.locator('#a-nome').is_visible()
    assert p.evaluate('document.documentElement.scrollHeight')<1900,p.evaluate('document.documentElement.scrollHeight')
    # cada assunto abre, mostra o conteúdo e fecha de novo; teclado também
    for i in range(n):
        bt.nth(i).click();assert bt.nth(i).get_attribute('aria-expanded')=='true'
        s=p.locator('.aj .painel').nth(i);assert s.locator('> :not(h3)').first.is_visible(),bt.nth(i).inner_text()
        assert p.evaluate('document.documentElement.scrollWidth-innerWidth')<=0,bt.nth(i).inner_text()
        bt.nth(i).focus();p.keyboard.press('Enter');assert bt.nth(i).get_attribute('aria-expanded')=='false'
    # se a tela se redesenha sozinha, o foco do teclado continua no mesmo assunto
    bt.nth(3).focus();p.evaluate('R()');assert p.evaluate("document.activeElement.matches('.aj-abre')")
    # salvar não fecha o assunto aberto, e ele continua aberto ao recarregar
    p.click('[data-aj-abre="Barbearia"]');p.fill('#a-nome','Space Barbearia Nova');p.click('form[data-f=casa] button[type=submit]');p.wait_for_timeout(700)
    assert p.locator('#a-nome').is_visible() and p.input_value('#a-nome')=='Space Barbearia Nova'
    p.reload();p.wait_for_timeout(900);assert p.locator('#a-nome').is_visible()
    # computador: tudo aberto, sem abre e fecha
    p.set_viewport_size({'width':1366,'height':860});p.reload();p.wait_for_timeout(900);assert p.locator('.aj-abre').count()==0 and p.locator('#a-step').is_visible()
    b.close()
assert not errs,errs
print('AJUSTES CELULAR OK')
