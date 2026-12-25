# Barbeiro vê os clientes de amanhã e lembra com um toque (WhatsApp do próprio barbeiro).
from ambiente import *
from playwright.sync_api import sync_playwright
import urllib.parse
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844})
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
    c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1')
    p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)))
    p.goto(U+'/space/painel');p.wait_for_timeout(500);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','v@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(500);p.fill('#c-n','Space');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(900)
    am=p.evaluate("soma(hoje(),1)")
    r=p.evaluate("""async(am)=>{const c=C();const r=await Store.sb.rpc('pedir_horario',{p_slug:'space',p_barber:c.barbers[0].id,p_day:am,p_start:600,p_svc:c.services[0].id,p_name:'Carlos Lima',p_phone:'11999998888',p_note:''});return r.error&&r.error.message}""",am)
    print('pedido',r)
    k=p.evaluate("Object.keys(localStorage)")
    p.evaluate("""()=>{for(const k of Object.keys(localStorage)){try{const s=JSON.parse(localStorage.getItem(k));if(s&&s.bookings){s.bookings.forEach(x=>x.status='confirmado');localStorage.setItem(k,JSON.stringify(s))}}catch(e){}}}""")
    p.reload();p.wait_for_timeout(1200)
    print(p.evaluate("todos().map(x=>[x.d,x.st,!!pii(x).phone])"),am)
    t=p.inner_text('body');print(p.evaluate('location.href'),p.locator('h1').all_inner_texts())
    assert 'lembrar os clientes de amanhã' in t.lower(), t[:800]
    h=p.locator('section.bloco:has-text("de amanhã") a[data-lembra]').first.get_attribute('href')
    m=urllib.parse.unquote(h);print(m[:200])
    assert 'amanhã' in m and 'Carlos' in m and '5511999998888' in h
    p.locator('section.bloco:has-text("de amanhã")').screenshot(path=TMP+'/lembrete.png')
    print('erros',errs);assert not errs
    print('LEMBRETE OK')
