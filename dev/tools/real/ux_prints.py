from ambiente import *
import datetime as dt,sys
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[];OUT=sys.argv[1] if len(sys.argv)>1 else TMP+'/ux'
d=dt.date.today()
DIA=d.isoformat()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2)
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
    c.add_init_script("try{['instalar','push','instalar-cli','push-cli'].forEach(k=>sessionStorage.setItem('ban_'+k,'1'))}catch(e){}");c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1')
    p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+'/space/painel');p.wait_for_timeout(500);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','v@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(500);p.fill('#c-n','Space Barbearia');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(1200)
    # abre todos os dias 8h-22h para o print não depender da hora
    p.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('__mockdb'));const sh=s.shops[0];for(const k of [0,1,2,3,4,5,6])sh.config.hours[k]=[480,1320];sh.config.lunch=null;localStorage.setItem('__mockdb',JSON.stringify(s))})()")
    p.reload();p.wait_for_timeout(1300)
    B=p.evaluate("C().barbers[0].id");agora=dt.datetime.now();base=(agora.hour*60+agora.minute)//10*10+30
    st0=base
    for i,(n,t,s) in enumerate([('Carlos Mendes','11911112222','corte'),('Diego Alves','11922223333','barba'),('Felipe Rocha','11933334444','corte+barba'),('Gustavo Lima','11944445555','sobrancelha')]):
        r=p.evaluate(f"Store.sb.rpc('pedir_horario',{{p_slug:'space',p_barber:'{B}',p_day:'{DIA}',p_start:{base+i*70},p_svc:'{s}',p_name:'{n}',p_phone:'{t}',p_note:''}}).then(x=>x.error&&x.error.message)");print(n,r)
    p.reload();p.wait_for_timeout(1300)
    ids=p.evaluate("__st().bookings.map(x=>x.id)")
    p.evaluate("location.hash='hoje'");p.wait_for_timeout(600)
    p.locator('[data-a=aceitar]').first.click();p.wait_for_timeout(500);p.keyboard.press('Escape');p.locator('[data-a=aceitar]').first.click();p.wait_for_timeout(500);p.keyboard.press('Escape');p.wait_for_timeout(300)
    p.screenshot(path=OUT+'/1-hoje.png',full_page=True)
    p.evaluate("location.hash='agenda'");p.wait_for_timeout(600);p.screenshot(path=OUT+'/2-agenda.png',full_page=True)
    x=p.evaluate("todos().find(i=>i.st=='confirmado')");p.evaluate(f"detalhe('{x['o']}|{x['id']}')");p.wait_for_timeout(300);p.locator('#dlg').screenshot(path=OUT+'/3-detalhe.png');p.keyboard.press('Escape')
    p.click('[data-a=manual]:visible');p.wait_for_timeout(400);p.locator('#dlg').screenshot(path=OUT+'/4-marcar.png')
    print('erros',errs);b.close()
