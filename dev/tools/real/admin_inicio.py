# Início do painel do dono: anéis e minigráficos batem com os dados, e as ações do + chegam na confirmação certa.
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js',encoding='utf-8').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    for w,h in((360,780),(1366,900)):
        c=b.new_context(viewport={'width':w,'height':h})
        c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
        c.add_init_script(MOCK);p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+'/space/painel');p.wait_for_timeout(600)
        p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','dono@app.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(400)
        p.fill('#c-n','Space Barbearia');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(900)
        p.goto(U+'/admin');p.wait_for_timeout(1300)
        esp=p.evaluate("()=>{const t=somaLojas(Store.analise.lojas);return [pctB(t.concluido,t.concluido+t.nao_veio)+'%',pctB(t.pedidos-t.pendente,t.pedidos)+'%']}")
        assert p.locator('.anel b').all_inner_texts()[:2]==esp,(esp,p.locator('.anel b').all_inner_texts())
        assert p.locator('.mini').count()==4 and p.locator('.colm .pico').count()==3
        assert p.evaluate('document.documentElement.scrollWidth-innerWidth')<=0
        n=p.evaluate("Store.lojas.filter(l=>l.status!='gratis').length")
        for a,txt in(('adm-cobrar','cobrar'),('adm-pago','registrar pagamento')):
            p.click('[data-a=adm-faz]');p.click(f'#dlg [data-a=adm-escolhe][data-v={a}]');p.wait_for_timeout(200)
            if n:assert p.locator(f'#dlg [data-a={a}]').count()==n;p.locator(f'#dlg [data-a={a}]').first.click();p.wait_for_timeout(300);assert txt in p.inner_text('#dlg h2').lower(),p.inner_text('#dlg')[:200]
            p.keyboard.press('Escape');p.wait_for_timeout(200)
        # sem nenhum pedido: nada de porcentagem inventada
        p.evaluate("()=>{Store.analise.lojas.forEach(l=>{for(const k of ['pedidos','pendente','concluido','nao_veio','faturado'])l[k]=0;l.semana=[];l.horas=[]});R(true)}");p.wait_for_timeout(200)
        assert p.locator('.anel b').all_inner_texts()[:2]==['–','–'] and 'ainda sem pedidos' in p.inner_text('.minis'),p.inner_text('.minis')
        c.close()
    b.close()
assert not errs,errs
print('ADMIN INICIO OK')
