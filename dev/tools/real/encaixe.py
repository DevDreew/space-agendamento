from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2)
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
    c.add_init_script("try{['instalar','push','instalar-cli','push-cli'].forEach(k=>sessionStorage.setItem('ban_'+k,'1'))}catch(e){}");c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1')
    p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+'/space/painel');p.wait_for_timeout(500);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','v@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(500);p.fill('#c-n','Space Barbearia');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(1200)
    sv=p.evaluate("C().services.map(s=>({id:s.id,n:s.name,d:s.dur,p:s.price}))");corte=[x for x in sv if x['id']=='corte'][0];barba=[x for x in sv if x['id']=='barba'][0]
    p.click('[data-a=manual]:visible');p.wait_for_timeout(300)
    p.fill('#m-nome','João Pai');p.fill('#m-tel','11988887777')
    p.click('[data-a=mn-svc][data-v=corte]');p.click('[data-a=mn-mais][data-v=corte]');p.click('[data-a=mn-svc][data-v=barba]');p.wait_for_timeout(200)
    tot=p.inner_text('.mn-tot');print(tot);assert '2× Corte + Barba' in tot
    assert p.input_value('#m-nome')=='João Pai' and p.input_value('#m-tel')
    # primeiro dia à frente com horário livre (amanhã pode ser domingo, fechado)
    import datetime as dt
    p.click('[data-a=mn-dia]:has-text("Amanhã")');p.wait_for_timeout(200);DIA=None
    for i in range(2,8):
        if p.locator('.mn-h:not([disabled])').count():break
        DIA=(dt.date.today()+dt.timedelta(days=i)).isoformat();p.fill('#m-d2',DIA);p.dispatch_event('#m-d2','change');p.wait_for_timeout(250)
    p.locator('.mn-h:not([disabled])').first.click();p.wait_for_timeout(200)
    p.locator('#dlg').screenshot(path=TMP+'/mn-1.png')
    p.uncheck('#dlg input[name=zap]');p.click('#dlg button[type=submit]');p.wait_for_timeout(900)
    bk=p.evaluate("__st().bookings.find(x=>x.client_name=='João Pai')");print(bk['svc'],bk['dur'],bk['price'],bk['start_min'])
    assert bk['svc']=='corte+corte+barba' and bk['dur']==2*corte['d']+barba['d'] and bk['price']==2*corte['p']+barba['p']
    # encaixe no mesmo horário do João -> sugere
    p.click('[data-a=manual]:visible');p.wait_for_timeout(300);p.fill('#m-nome','Cliente Balcão')
    p.click('[data-a=mn-svc][data-v=corte]');p.click('[data-a=mn-dia]:has-text("Amanhã")')
    if DIA:p.fill('#m-d2',DIA);p.dispatch_event('#m-d2','change');p.wait_for_timeout(250)
    p.click('[data-a=mn-modo][data-v=livre]');p.wait_for_timeout(200)
    p.fill('#m-hora',f"{bk['start_min']//60:02d}:{bk['start_min']%60:02d}");p.dispatch_event('#m-hora','change');p.wait_for_timeout(300)
    t=p.inner_text('#dlg');assert 'já tem cliente nesse horário' in t,t
    p.locator('#dlg').screenshot(path=TMP+'/mn-2.png')
    p.locator('[data-a=mn-hora]').first.click();p.wait_for_timeout(200)
    p.uncheck('#dlg input[name=zap]');p.click('#dlg button[type=submit]');p.wait_for_timeout(900)
    bk2=p.evaluate("__st().bookings.find(x=>x.client_name=='Cliente Balcão')");print('encaixe',bk2['start_min'],bk2['dur']);assert bk2['start_min']==bk['start_min']+bk['dur']
    # encaixe fora do horário (21:30)
    p.click('[data-a=manual]:visible');p.wait_for_timeout(300);p.fill('#m-nome','Tarde da Noite')
    p.click('[data-a=mn-svc][data-v=corte]');p.click('[data-a=mn-modo][data-v=livre]');p.fill('#m-hora','21:30');p.dispatch_event('#m-hora','change');p.wait_for_timeout(200)
    assert 'fora do horário normal' in p.inner_text('#dlg')
    p.fill('#m-valor','40');p.uncheck('#dlg input[name=zap]');p.click('#dlg button[type=submit]');p.wait_for_timeout(900)
    bk3=p.evaluate("__st().bookings.find(x=>x.client_name=='Tarde da Noite')");assert bk3['start_min']==1290 and bk3['price']==40,bk3
    # cliente: 2 cortes
    k=c.new_page();k.on('pageerror',lambda e:errs.append(str(e)));k.goto(U+'/space');k.wait_for_timeout(900)
    k.click('.item-b[data-v=corte]');k.click('[data-a=svc-mais][data-v=corte]');k.wait_for_timeout(200)
    bar=k.inner_text('.svc-barra');print(bar);assert '2× Corte' in bar
    k.screenshot(path=TMP+'/cli-qtd.png')
    print('erros',errs);assert not errs
