from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);c=b.new_context(viewport={'width':390,'height':844})
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()));c.add_init_script(MOCK)
    def pg(u):
        p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+u);p.wait_for_timeout(600);return p
    # dono do app (primeira conta) cria Space
    p=pg('/space/painel');p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','dono@app.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(400);p.fill('#c-n','Space Barbearia');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(800)
    p.evaluate("Store.sb.auth.signOut()")
    # outro barbeiro cria a dele
    q=pg('/joao/painel');q.click('[data-a=acesso][data-v=cadastro]');q.fill('#l-e','joao@b.com');q.fill('#l-s','senha1234');q.click('button[type=submit]');q.wait_for_timeout(400);q.fill('#c-n','Barbearia do Joao');q.fill('#c-s','joao');q.fill('#c-w','11 91234-5678');q.click('button[type=submit]');q.wait_for_timeout(800)
    assert q.locator('.topo-pro').count()==1
    q.evaluate("Store.sb.auth.signOut()")
    # joao nao entra no /admin
    a=pg('/admin');a.fill('#l-e','joao@b.com');a.fill('#l-s','senha1234');a.click('button[type=submit]');a.wait_for_timeout(700);assert 'sem acesso' in a.inner_text('main').lower(),a.inner_text('main')
    a.click('[data-a=sair]');a.wait_for_timeout(800)
    # dono entra no admin
    a=pg('/admin');a.fill('#l-e','dono@app.com');a.fill('#l-s','senha1234');a.click('button[type=submit]');a.wait_for_timeout(900)
    assert 'precisa de atenção' in a.inner_text('main').lower();a.click('[data-a=adm-aba][data-v=analise]');a.wait_for_timeout(500);t=(a.inner_text('.adm-lado')+a.inner_text('main')).lower().replace('painel do dono','dono do app');assert 'dono do app' in t and 'para onde vão os pedidos' in t and 'o que eu recomendo' in t,t[:500]
    # análise: período, tabela e detalhe da barbearia
    a.set_viewport_size({'width':1366,'height':900});a.wait_for_timeout(200);a.screenshot(path=TMP+'/an-d.png',full_page=True)
    a.click('[data-a=adm-dias][data-v="7"]');a.wait_for_timeout(500);assert a.locator('.chip.on:has-text("7 dias")').count()==1
    a.locator('tr.an-linha:has-text("Space Barberia")').click();a.wait_for_timeout(700)
    dt=a.inner_text('#dlg');assert 'Vinícius' in dt and 'David' in dt and 'Clube Corte' in dt and 'Cliente cancelou' in dt and 'o que fazer' in dt.lower(), dt[:600]
    a.screenshot(path=TMP+'/an-dlg-d.png');a.locator('#dlg').screenshot(path=TMP+'/an-dlg-d-full.png')
    a.click('#dlg [data-a=fecha] >> nth=0');a.wait_for_timeout(200)
    a.set_viewport_size({'width':390,'height':844});a.wait_for_timeout(200);assert a.evaluate('document.documentElement.scrollWidth-innerWidth')<=0;a.screenshot(path=TMP+'/an-m.png',full_page=True)
    a.locator('tr.an-linha:has-text("Space Barberia")').click();a.wait_for_timeout(700);a.screenshot(path=TMP+'/an-dlg-m.png');a.click('#dlg [data-a=fecha] >> nth=0');a.wait_for_timeout(200)
    a.click('[data-a=adm-mais]');a.click('[data-a=adm-aba][data-v=contas]');a.wait_for_timeout(300);ct=a.inner_text('main');assert 'semloja@gmail.com' in ct and 'Sem barbearia' in ct, ct[:400];a.screenshot(path=TMP+'/an-contas.png',full_page=True)
    a.click('[data-a=adm-mais]');a.click('[data-a=adm-aba][data-v=financeiro]');a.wait_for_timeout(300)
    assert a.locator('h2:has-text("Assinaturas do app")').count()==1
    a.click('[data-a=adm-aba][data-v=lojas]');a.wait_for_timeout(300);assert 'barbearia do joao' in a.inner_text('main').lower()
    a.click('[data-a=adm-mais]');a.click('[data-a=adm-aba][data-v=ajustes]');a.wait_for_timeout(300)
    a.fill('#ac-l','https://link.mercadopago.com.br/space');a.fill('#ac-w','11978996199');a.click('form[data-f=admconf] button[type=submit]');a.wait_for_timeout(400)
    a.fill('#mp-t','chave-errada');a.click('form[data-f=admmp] button[type=submit]');a.wait_for_timeout(300)
    a.fill('#mp-t','APP_USR-1234567890123456789012345678-abcd');a.click('form[data-f=admmp] button[type=submit]');a.wait_for_timeout(600)
    assert 'conectado' in a.inner_text('main').lower()
    a.click('[data-a=adm-robo-ligar]');a.wait_for_timeout(600);assert len(a.input_value('#rb-k'))==48 and a.locator('a[href="/robo-whatsapp.zip"]').count()>=1
    a.click('[data-a=adm-mais]');a.click('[data-a=adm-aba][data-v=financeiro]');a.wait_for_timeout(300)
    assert a.locator('h2:has-text("Assinaturas do app")').count()==1
    a.set_viewport_size({'width':1366,'height':900});a.locator('h2:has-text("Assinaturas do app")').scroll_into_view_if_needed();a.screenshot(path=TMP+'/as-d.png')
    a.set_viewport_size({'width':390,'height':844});a.wait_for_timeout(200);assert a.evaluate('document.documentElement.scrollWidth-innerWidth')<=0;a.locator('h2:has-text("Assinaturas do app")').scroll_into_view_if_needed();a.screenshot(path=TMP+'/as-m.png')
    a.click('[data-a=adm-aba][data-v=lojas]');a.wait_for_timeout(300)
    card=a.locator('.loja:has-text("Barbearia do Joao")');
    msgs=[]
    def dl(d):
        msgs.append((d.message,d.default_value));d.accept()
    a.on('dialog',dl)
    card.locator('summary').click()  # etapa 4: ações menos usadas ficam em "Mais dados e ações"
    card.locator('[data-a=adm-senha]').click();a.wait_for_timeout(600)
    a.remove_listener('dialog',dl)
    assert len(msgs)==2 and 'abc234defg' in msgs[1][1], msgs
    card.locator('[data-a=adm-aviso]').click();a.click('[data-a=adm-modelo][data-v="1"]');a.click('#dlg button[type=submit]');a.wait_for_timeout(500)
    assert 'aviso' in a.inner_text('.loja:has-text("Barbearia do Joao")').lower()
    a.screenshot(path='../s/a-admin.png',full_page=True)
    # joao ve o aviso
    a.evaluate("Store.sb.auth.signOut()")
    j=pg('/joao/painel');j.fill('#l-e','joao@b.com');j.fill('#l-s','senha1234');j.click('button[type=submit]');j.wait_for_timeout(900)
    assert j.locator('.banner-pag').count()==1 and j.locator('.banner-pag [data-a=pagar-mp]').count()==1,j.inner_text('main')[:400]
    j.screenshot(path=TMP+'/bp-aviso.png')
    j.evaluate("location.hash='ajustes'");j.wait_for_timeout(500)  # débito automático fica em Ajustes
    (j.locator('.assin-resumo:not([open]) summary').click() if j.locator('.assin-resumo:not([open])').count() else None);j.wait_for_timeout(200)
    j.click('.banner-pag [data-a=assinar-mp]');j.wait_for_timeout(300);j.screenshot(path=TMP+'/bp-dlg.png');j.click('#dlg button[type=submit]');j.wait_for_timeout(1200)
    assert 'esperando o cartão' in j.inner_text('main').lower(), j.inner_text('main')[:300]
    j.goto(j.url.split('#')[0]+'#ajustes');j.wait_for_timeout(600);assert j.locator('.banner-pag').count()==1
    j.screenshot(path='../s/a-aviso.png')
    j.evaluate("Store.sb.auth.signOut()")
    # suspende
    a=pg('/admin');a.fill('#l-e','dono@app.com');a.fill('#l-s','senha1234');a.click('button[type=submit]');a.wait_for_timeout(900)
    a.click('[data-a=adm-aba][data-v=lojas]');a.wait_for_timeout(300)
    a.locator('.loja:has-text("Barbearia do Joao") summary').click()
    a.locator('.loja:has-text("Barbearia do Joao") [data-a=adm-status]').click();a.click('[data-a=adm-suspende]');a.wait_for_timeout(500)
    k=pg('/joao');assert 'indispon' in k.inner_text('main').lower(),k.inner_text('main')[:200]
    # dono abre painel do joao
    v=pg('/joao/painel');v.wait_for_timeout(600);assert v.locator('.banner-admin').count()==1,v.inner_text('body')[:300]
    # reativa e marca pago
    a.locator('.loja:has-text("Barbearia do Joao") [data-a=adm-status]').click();a.wait_for_timeout(500)
    a.locator('.loja:has-text("Barbearia do Joao") [data-a=adm-pago]').click();a.wait_for_timeout(300);assert 'registrar pagamento' in a.inner_text('#dlg').lower(),a.inner_text('#dlg')[:300]+'|'+a.inner_text('main')[:200];a.click('#dlg [data-a=adm-pago-ok]');a.wait_for_timeout(600)
    # cobrança fixa: valor e vencimento, aviso na hora
    a.locator('.loja:has-text("Barbearia do Joao") [data-a=adm-cobrar]').click();a.fill('#cb-m','80');a.fill('#cb-v','2026-12-15');a.click('#dlg button[type=submit]');a.wait_for_timeout(700)
    lj=[x for x in a.evaluate("__st().shops") if x['slug']=='joao'][0];assert lj['vence']=='2026-12-15' and float(lj['mensalidade'])==80 and lj['status']=='aviso' and '15/12' in (lj['aviso'] or ''),lj
    assert 'cobrança salva' in a.inner_text('#dlg').lower();a.keyboard.press('Escape')
    assert a.locator('.loja:has-text("Barbearia do Joao") [data-a=adm-cobrar]').count()==1
    k=pg('/joao');assert k.locator('.item').count()>0
    a.click('[data-a=adm-aba][data-v=inicio]');a.wait_for_timeout(400);assert a.locator('.adm-vendas').count()==1,a.inner_text('main')[:300]
    b.close()
print('errs',errs);print('ADMIN OK')
