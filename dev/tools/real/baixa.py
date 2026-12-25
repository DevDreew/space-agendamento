# Horários que já passaram como Confirmado aparecem no topo de Hoje para o barbeiro dar baixa.
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2)
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
    c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1')
    p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)))
    p.goto(U+'/space/painel');p.wait_for_timeout(500);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','v@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(500);p.fill('#c-n','Space');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(900)
    am=p.evaluate("soma(hoje(),1)")
    for h in [600,700]:
        p.evaluate("""async([am,h])=>{const c=C();await Store.sb.rpc('pedir_horario',{p_slug:'space',p_barber:c.barbers[0].id,p_day:am,p_start:h,p_svc:c.services[0].id,p_name:'Carlos Lima',p_phone:'11999998888',p_note:''})}""",[am,h])
    ontem=p.evaluate("soma(hoje(),-1)")
    p.evaluate("""(ontem)=>{for(const k of Object.keys(localStorage)){try{const s=JSON.parse(localStorage.getItem(k));if(s&&s.bookings){s.bookings.filter(x=>!x.is_example).forEach(x=>{x.status='confirmado';x.day=ontem});localStorage.setItem(k,JSON.stringify(s))}}catch(e){}}}""",ontem)
    p.reload();p.wait_for_timeout(1300)
    t=p.inner_text('.bloco.baixa');print(t.replace('\n',' | '));assert 'sem baixa' in t.lower() and 'Carlos' in t
    n0=p.locator('.bx-l').count();p.locator('.bloco.baixa').screenshot(path=TMP+'/baixa.png')
    p.locator('.bx-l [data-v$="|concluido"]').first.click();p.wait_for_timeout(800);p.evaluate("if(document.querySelector('#dlg')&&document.querySelector('#dlg').open&&/Atendimento registrado/i.test(document.querySelector('#dlg').innerText))document.querySelector('#dlg').close()")
    n1=p.locator('.bx-l').count();print('antes',n0,'depois',n1);assert n1==n0-1
    p.locator('.bx-l [data-v$="|nao-veio"]').first.click();p.wait_for_timeout(800)
    assert p.locator('.bloco.baixa').count()==0;print('bloco some quando tudo tem baixa')
    print('erros',errs);assert not errs;print('BAIXA OK')
