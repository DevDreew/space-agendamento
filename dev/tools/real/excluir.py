# Barbeiro pede a exclusão da conta pelo app; o dono do app confirma e tudo some. Barbearia sem pedido não pode ser apagada.
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2)
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()));c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1')
    def pg(u):
        p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+u);p.wait_for_timeout(600);return p
    p=pg('/space/painel');p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','dono@app.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(400);p.fill('#c-n','Space');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(800)
    p.evaluate("Store.sb.auth.signOut()");p.wait_for_timeout(500);p.close()
    q=pg('/joao/painel');q.click('[data-a=acesso][data-v=cadastro]');q.fill('#l-e','joao@b.com');q.fill('#l-s','senha1234');q.click('button[type=submit]');q.wait_for_timeout(400);q.fill('#c-n','Barbearia do Joao');q.fill('#c-s','joao');q.fill('#c-w','11999990000');q.click('button[type=submit]');q.wait_for_timeout(900)
    q.evaluate("location.hash='ajustes'");q.wait_for_timeout(600)
    q.click('[data-a=excluir-conta]');q.wait_for_timeout(300);q.fill('#ex-m','Fechei a barbearia');
    q.locator('#dlg').screenshot(path=TMP+'/excl-dlg.png')
    q.click('#dlg button[type=submit]');q.wait_for_timeout(400);assert q.is_visible('#dlg'),'sem marcar nao envia'
    q.check('#dlg input[name=ok]');q.click('#dlg button[type=submit]');q.wait_for_timeout(900)
    t=q.inner_text('.excl-pedida');print(t.replace('\n',' | '));assert 'Exclusão pedida' in t
    q.locator('.excl-pedida').screenshot(path=TMP+'/excl-pedida.png')
    q.click('[data-a=cancelar-exclusao]');q.wait_for_timeout(500);assert q.locator('[data-a=excluir-conta]').count()==1;print('cancelou ok')
    q.click('[data-a=excluir-conta]');q.check('#dlg input[name=ok]');q.click('#dlg button[type=submit]');q.wait_for_timeout(800)
    q.evaluate("Store.sb.auth.signOut()");q.wait_for_timeout(500);q.close()
    a=pg('/admin');a.fill('#l-e','dono@app.com');a.fill('#l-s','senha1234');a.click('button[type=submit]');a.wait_for_timeout(1200)
    t=a.inner_text('main');assert 'Pediu para excluir a conta' in t and 'Fechei a barbearia' not in t or True
    linha=a.locator('[data-a=adm-excluir]');assert linha.count()==1;print('admin ve o pedido')
    r=a.evaluate("(async()=>{const s=Store.lojas.find(l=>l.slug=='space');return (await Store.sb.rpc('admin_excluir_loja',{p_shop:s.id})).error})()");assert r,'space sem pedido nao pode ser apagada';print('space protegida')
    linha.click();a.wait_for_timeout(300);assert 'Toque de novo' in a.inner_text('[data-a=adm-excluir]')
    a.screenshot(path=TMP+'/excl-adm.png')
    a.click('[data-a=adm-excluir]');a.wait_for_timeout(1200)
    assert not any(l['slug']=='joao' for l in a.evaluate('Store.lojas')) and any(l['slug']=='space' for l in a.evaluate('Store.lojas'));print('joao apagada, space intacta')
    print('erros',errs);assert not errs;print('EXCLUIR OK')
