# Gráfico de linha ao vivo: painel do dono (busca sozinho e a linha anda) e Resultados do barbeiro. Banco falso.
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js',encoding='utf-8').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);c=b.new_context(viewport={'width':1366,'height':900})
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
    c.add_init_script(MOCK);p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+'/space/painel');p.wait_for_timeout(600)
    p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','dono@app.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(400)
    p.fill('#c-n','Space Barbearia');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(900)
    p.evaluate("Store.carregarExemplos()");p.wait_for_timeout(1500)
    # barbeiro: os números grandes batem com a agenda
    p.evaluate("location.hash='resultados'");p.wait_for_timeout(500)
    v=p.evaluate("()=>{const i=soma(hoje(),-(U.per-1)),n=s=>todos().filter(x=>x.st==s&&x.d>=i&&x.d<=hoje()).length;return [n('concluido'),n('nao-veio'),n('cancelado')].map(String)}")
    assert p.locator('.mov-n b').all_inner_texts()[:3]==v,(v,p.inner_text('.mov-n'));assert p.locator('[data-gl=pro-mov] .gl-l').count()==2
    # dono: gráfico, leitura por toque e por teclado
    p.goto(U+'/admin');p.wait_for_timeout(1300);g=p.locator('[data-gl=adm-mov]');assert g.locator('.gl-l').count()==3 and 'Ao vivo' in p.inner_text('.ao-vivo')
    a=g.locator('.gl-area');a.hover(position={'x':200,'y':80});assert a.locator('.gl-dica').is_visible() and 'Pedidos' in a.inner_text()
    a.focus();p.keyboard.press('End');fim=a.get_attribute('aria-valuetext');p.keyboard.press('ArrowLeft');assert a.get_attribute('aria-valuetext')!=fim and 'Pedidos' in fim
    # chega um dado novo: a linha anda até ele sem recarregar a página
    p.evaluate("""()=>{window.__m=1;const r=Store.sb.rpc;Store.sb.rpc=async(n,x)=>{const d=await r(n,x);if(n=='admin_analise'){const l=d.data.por_dia;l[l.length-1].pedidos=9}return d}}""")
    antes=g.locator('[data-l="0"]').get_attribute('d');p.evaluate('admVivo()');p.wait_for_timeout(250);meio=p.locator('[data-gl=adm-mov] [data-l="0"]').get_attribute('d');p.wait_for_timeout(1000);dep=p.locator('[data-gl=adm-mov] [data-l="0"]').get_attribute('d')
    assert len({antes,meio,dep})==3,'a linha precisa passar pelo caminho';assert p.evaluate('window.__m')==1
    assert p.evaluate("GL['adm-mov'].o.series[0].v.at(-1)")==9
    # Configurar abre o painel da barbearia; período troca o gráfico
    assert p.locator('.ctl a[href="/space/painel#ajustes"]').count()==1
    p.click('[data-a=adm-dias][data-v="7"]');p.wait_for_timeout(500);assert p.evaluate("GL['adm-mov'].o.dias.length")==7
    # celular: barra embaixo e menu Mais
    p.set_viewport_size({'width':390,'height':844});p.wait_for_timeout(200);assert p.evaluate('document.documentElement.scrollWidth-innerWidth')<=0
    assert not p.locator('[data-a=adm-aba][data-v=contas]').is_visible();p.click('[data-a=adm-mais]');p.click('[data-a=adm-aba][data-v=contas]');p.wait_for_timeout(300);assert p.locator('h1').inner_text()=='Contas'
    b.close()
assert not errs,errs
print('AO VIVO OK')
