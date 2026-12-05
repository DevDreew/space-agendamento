# Isolamento: a página de cada barbearia não mostra mapa nem outras barbearias (o mapa é da página inicial, testado em busca.py).
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';LF='/tmp/lf/node_modules/leaflet/dist/';errs=[]
def rota(r):
    u=r.request.url
    if u.startswith(U):return r.continue_()
    if 'jsdelivr' in u:return r.fulfill(body='',content_type='application/javascript')
    if 'unpkg.com/leaflet' in u:return r.fulfill(path=LF+u.split('/dist/')[1])
    return r.abort()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);c=b.new_context(viewport={'width':390,'height':844},geolocation={'latitude':-23.523,'longitude':-46.864},permissions=['geolocation'],device_scale_factor=2)
    c.route('**/*',rota);c.add_init_script(MOCK)
    def pg(u):
        p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+u);p.wait_for_timeout(700);return p
    for sl,nm in [('space','Space Barbearia'),('seu-ze','Barbearia do Seu Ze'),('tio','Tio Januario')]:
        q=pg('/'+sl+'/painel');q.click('[data-a=acesso][data-v=cadastro]');q.fill('#l-e',sl+'@b.com');q.fill('#l-s','senha1234');q.click('button[type=submit]');q.wait_for_timeout(400);q.fill('#c-n',nm);q.fill('#c-s',sl);q.fill('#c-w','11 91234-5678');q.click('button[type=submit]');q.wait_for_timeout(900);q.evaluate("Store.sb.auth.signOut()");q.wait_for_timeout(300);q.close()
    # regra: o mapa fica só na página inicial; quem entra pelo link de uma barbearia não vê as outras
    for sl,outras in [('space',['Barbearia do Seu Ze','Tio Januario']),('tio',['Space Barbearia','Barbearia do Seu Ze'])]:
        p=pg('/'+sl);p.wait_for_timeout(600);t=p.inner_text('body')
        assert p.locator('.perto-fab,#mapa-perto,.leaflet-container').count()==0,('mapa na página da barbearia',sl)
        assert not [o for o in outras if o in t],('outra barbearia aparece em /'+sl,[o for o in outras if o in t])
        p.close()
    print('erros',errs);assert not errs;print('PERTO OK');b.close()
