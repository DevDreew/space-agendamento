from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765'
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);c=b.new_context(viewport={'width':390,'height':844})
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()));c.add_init_script(MOCK)
    p=c.new_page();p.goto(U+'/space/painel');p.wait_for_timeout(400);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','a@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(400);p.fill('#c-n','Space Barbearia');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(800)
    k=c.new_page();k.goto(U+'/space/diego');k.wait_for_timeout(700);k.click('.item >> nth=0');k.click('[data-a=svc-ok]');k.wait_for_timeout(200)
    print('barbeiro escolhido:',k.inner_text('.bb.on'));assert 'Diego' in k.inner_text('.bb.on')
    can=lambda g:g.eval_on_selector_all('link[rel=canonical]','e=>e.map(x=>x.href)')
    assert can(k)==['https://www.dreewsolution.com.br/space'],can(k)
    for u,esp in [('/space',['https://www.dreewsolution.com.br/space']),('/space/painel',[]),('/naoexiste-x',[])]:
        g=c.new_page();g.goto(U+u);g.wait_for_timeout(900);assert can(g)==esp,(u,can(g));g.close()
    print('canonical ok')
    b.close()
print('LINK OK')
