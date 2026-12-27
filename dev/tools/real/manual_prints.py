# Prints para o manual do barbeiro (banco falso, nada real)
from ambiente import *
import datetime as dt
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[];O=TMP+'/man/'
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2)
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
    c.add_init_script("try{['instalar','push','instalar-cli','push-cli'].forEach(k=>sessionStorage.setItem('ban_'+k,'1'))}catch(e){}");c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1')
    p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+'/space/painel');p.wait_for_timeout(500);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','v@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(500);p.fill('#c-n','Barbearia Modelo');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(1200)
    p.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('__mockdb'));const sh=s.shops[0];for(const k of [0,1,2,3,4,5,6])sh.config.hours[k]=[480,1320];localStorage.setItem('__mockdb',JSON.stringify(s))})()")
    p.reload();p.wait_for_timeout(1300)
    p.evaluate("location.hash='ajustes'");p.wait_for_timeout(500);p.click('[data-a=carregar]');p.wait_for_timeout(2500)
    p.reload();p.wait_for_timeout(1500)
    B=p.evaluate("C().barbers[0].id");ag=dt.datetime.now();base=(ag.hour*60+ag.minute)//10*10+40;DIA=dt.date.today().isoformat()
    for i,(n,t,s) in enumerate([('Pedro Santos','11911119999','corte+barba')]):
        p.evaluate(f"Store.sb.rpc('pedir_horario',{{p_slug:'space',p_barber:'{B}',p_day:'{DIA}',p_start:{base},p_svc:'{s}',p_name:'{n}',p_phone:'{t}',p_note:'Quero degradê'}})")
    p.evaluate(f"""(()=>{{const s=JSON.parse(localStorage.getItem('__mockdb'));const sh=s.shops[0];[['Marcos Paulo',540,'corte','Corte',40,50],['Rodrigo Dias',600,'barba','Barba',40,40],['Thiago Costa',660,'corte','Corte',40,50]].forEach(([n,st,sv,sn,du,pr],i)=>s.bookings.push({{id:'sb'+i,shop_id:sh.id,barber_id:'{B}',day:'{DIA}',start_min:st,dur:du,svc:sv,svc_name:sn,price:pr,status:'confirmado',client_name:n,client_phone:'1197777000'+i,note:'',manage_token:'t'+i,created_at:new Date().toISOString(),is_example:false,produtos:[],sinal:0}}));localStorage.setItem('__mockdb',JSON.stringify(s))}})()""")
    p.reload();p.wait_for_timeout(1500)
    def tela(h,nome,full=True):
        p.evaluate(f"location.hash='{h}'");p.wait_for_timeout(900);p.evaluate("scrollTo(0,0)");p.screenshot(path=O+nome,full_page=full)
    def secao(sel,nome):
        l=p.locator(sel).first
        if l.count():l.scroll_into_view_if_needed();p.wait_for_timeout(200);l.screenshot(path=O+nome);return True
        print('sem',sel);return False
    tela('hoje','01-hoje.png')
    secao('section.bloco:has(.pedidos)','02-responder.png')
    secao('section.baixa','03-sem-baixa.png')
    secao('section.bloco:has-text("Hora de voltar")','04-hora-voltar.png')
    secao('section.bloco:has-text("Fila de hoje")','05-fila.png')
    secao('section.kpis','06-kpis.png')
    # detalhe, remarcar, serviços
    x=p.evaluate("todos().filter(i=>i.st=='confirmado'&&(i.d>hoje()||(i.d==hoje()&&i.s>agoraMin()))).sort((a,b)=>(a.d+a.s)>(b.d+b.s)?1:-1)[0]")
    if x:
        p.evaluate(f"detalhe('{x['o']}|{x['id']}')");p.wait_for_timeout(300);p.locator('#dlg').screenshot(path=O+'07-detalhe.png')
        p.click('#dlg [data-a=remarcar]');p.wait_for_timeout(300);p.locator('#dlg [data-a=rm-t]').first.click();p.wait_for_timeout(200);p.locator('#dlg').screenshot(path=O+'08-remarcar.png');p.keyboard.press('Escape')
        p.evaluate(f"detalhe('{x['o']}|{x['id']}')");p.wait_for_timeout(200);p.click('#dlg [data-a=editar]');p.wait_for_timeout(300);p.locator('#dlg').screenshot(path=O+'09-servicos.png');p.keyboard.press('Escape')
    # novo horário
    p.click('[data-a=manual]:visible');p.wait_for_timeout(300);p.fill('#m-nome','João Silva');p.fill('#m-tel','11988887777');p.click('[data-a=mn-svc][data-v=corte]');p.wait_for_timeout(200)
    if p.locator('.mn-h:not([disabled])').count():p.locator('.mn-h:not([disabled])').first.click();p.wait_for_timeout(200)
    p.locator('#dlg').screenshot(path=O+'10-novo-horario.png')
    p.click('[data-a=mn-modo][data-v=livre]');p.wait_for_timeout(200);p.fill('#m-hora','19:17');p.dispatch_event('#m-hora','change');p.wait_for_timeout(300);p.locator('#dlg').screenshot(path=O+'11-encaixe.png');p.keyboard.press('Escape')
    # agenda
    tela('agenda','12-agenda.png',False)
    p.locator('[data-a=livre]').first.click();p.wait_for_timeout(300);p.locator('#dlg').screenshot(path=O+'13-horario-livre.png')
    p.click('#dlg [data-a=bloq]');p.wait_for_timeout(300);p.locator('#dlg').screenshot(path=O+'14-bloquear.png');p.keyboard.press('Escape')
    if p.locator('[data-a=fechar]').count():
        p.locator('[data-a=fechar]').first.click();p.wait_for_timeout(300);p.locator('#dlg').screenshot(path=O+'15-fechar-dia.png');p.keyboard.press('Escape')
    tela('clientes','16-clientes.png',False)
    tela('resultados','17-resultados.png',True)
    tela('ajustes','18-ajustes.png',True)
    # página do cliente
    k=c.new_page();k.goto(U+'/space');k.wait_for_timeout(1500);k.screenshot(path=O+'19-cliente-inicio.png')
    k.locator('[data-a=svc]').first.click();k.wait_for_timeout(200)
    if k.locator('[data-a=svc-ok]').count():k.click('[data-a=svc-ok]');k.wait_for_timeout(400)
    k.screenshot(path=O+'20-cliente-horarios.png')
    print('erros',errs);b.close()
