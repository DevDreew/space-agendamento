# Horário de início livre: qualquer minuto dentro das faixas livres; o fim sai da duração do serviço;
# o próximo cliente pode começar no minuto exato em que o anterior termina; sobreposição é recusada.
from ambiente import *
import json,datetime as dt
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
d=dt.date.today()+dt.timedelta(days=1)
while d.weekday()>4:d+=dt.timedelta(days=1)
DIA=d.isoformat()
def rota(r):
    return r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort())
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844});c.add_init_script('window._pediuAviso=1');c.route('**/*',rota);c.add_init_script(MOCK)
    def pg(u):
        p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+u);p.wait_for_timeout(1300);p.evaluate("window.open=()=>({close(){},location:{},document:{write(){}}})");return p
    q=pg('/space/painel');q.click('[data-a=acesso][data-v=cadastro]');q.fill('#l-e','s@b.com');q.fill('#l-s','senha1234');q.click('button[type=submit]');q.wait_for_timeout(600);q.fill('#c-n','Space Barbearia');q.fill('#c-s','space');q.fill('#c-w','11 91234-5678');q.click('button[type=submit]');q.wait_for_timeout(1000)
    B=q.evaluate("C().barbers[0].id");q.close()
    def ate_horas(k):
        k.click('[data-a=svc][data-v=barba]');k.click('[data-a=svc-ok]');k.wait_for_timeout(200)
        k.click(f'[data-a=barber][data-v="{B}"]');k.wait_for_timeout(150);k.click(f'[data-a=dia][data-v="{DIA}"]');k.wait_for_timeout(250)
    def pede(k,nome,tel):
        k.fill('#f-nome',nome);k.fill('#f-tel',tel)
        if k.locator('input[name=avisar]').count():k.uncheck('input[name=avisar]')
        k.click('#b-pedir');k.wait_for_timeout(1000)
    # o barbeiro controla os minutos: intervalo de 20 min e barba de 20 min
    k=pg('/space')
    k.evaluate("""(()=>{const s=JSON.parse(localStorage.getItem('__mockdb'));const sh=s.shops[0];sh.config.step=20;sh.config.services.find(x=>x.id=='barba').dur=20;localStorage.setItem('__mockdb',JSON.stringify(s))})()""")
    k.reload();k.wait_for_timeout(1300);k.evaluate("window.open=()=>({close(){},location:{},document:{write(){}}})")
    # 1) cliente A: corte (40 min) às 10:00
    k.click('[data-a=svc][data-v=corte]');k.click('[data-a=svc-ok]');k.wait_for_timeout(200);k.click(f'[data-a=barber][data-v="{B}"]');k.click(f'[data-a=dia][data-v="{DIA}"]');k.wait_for_timeout(250)
    assert k.locator('#h-livre').count()==0,'cliente não digita horário'
    h=k.locator('.hora[data-v="600"]');assert h.count()==1 and 'até 10:40' in h.inner_text(),'sem 10:00'
    h.click();k.wait_for_timeout(300);pede(k,'Ana Souza','11944443333')
    bk=[x for x in k.evaluate("__st().bookings") if x['client_name']=='Ana Souza'][-1]
    assert bk['start_min']==600 and bk['dur']==40,bk
    # 2) cliente B: barba (20 min): 9:40 cabe antes, 10:00 e 10:20 não, 10:40 logo depois
    k2=pg('/space');ate_horas(k2)
    tx=[t.split('\n')[0] for t in k2.locator('.hora:not([disabled])').all_inner_texts()]
    assert '09:40' in tx and '10:40' in tx and '10:00' not in tx and '10:20' not in tx,tx
    assert 'até 11:00' in k2.locator('.hora[data-v="640"]').inner_text()
    k2.screenshot(path='../s/flex-horas.png',full_page=True)
    k2.locator('.hora[data-v="640"]').click();k2.wait_for_timeout(300);pede(k2,'Bruno Lima','11955554444')
    bk2=[x for x in k2.evaluate("__st().bookings") if x['client_name']=='Bruno Lima'][-1]
    assert bk2['start_min']==640 and bk2['dur']==20,bk2
    # 3) barbeiro encaixa às 14:17 (minuto livre só para ele); o cliente vê 14:37 logo depois
    r=k2.evaluate(f"Store.sb.rpc('pedir_horario',{{p_slug:'space',p_barber:'{B}',p_day:'{DIA}',p_start:{14*60+17},p_svc:'barba',p_name:'Encaixe Balcao',p_phone:'11966665555',p_note:''}}).then(x=>x.error&&x.error.message)")
    assert not r,r
    k3=pg('/space');ate_horas(k3)
    tx=[t.split('\n')[0] for t in k3.locator('.hora:not([disabled])').all_inner_texts()]
    assert '14:37' in tx and '14:20' not in tx,tx
    # 4) o servidor recusa sobreposição mesmo se a tela for burlada
    r=k3.evaluate(f"Store.sb.rpc('pedir_horario',{{p_slug:'space',p_barber:'{B}',p_day:'{DIA}',p_start:{10*60+20},p_svc:'barba',p_name:'Teste Burla',p_phone:'11977776666',p_note:''}}).then(x=>x.error&&x.error.message)")
    assert r=='horario_ocupado',r
    # 5) o painel mostra o código para o barbeiro responder pelo WhatsApp
    p=pg('/space/painel')
    if p.locator('#l-e').count():p.fill('#l-e','s@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(1300)
    p.evaluate("location.hash='hoje'");p.wait_for_timeout(500)
    cod=[x for x in p.evaluate("__st().bookings") if x['client_name']=='Ana Souza'][-1]['codigo']
    assert p.locator('.pedido:has-text("Ana Souza")').count()==1,p.inner_text('main')[:400]
    p.locator('.pedido:has-text("Ana Souza") summary').click();p.wait_for_timeout(200)  # código e Serviços ficam em "Mais opções"
    p.locator('.pedido:has-text("Ana Souza")').screenshot(path='../s/pedido-codigo.png');assert 'CONFIRMAR' not in p.inner_text('.pedido:has-text("Ana Souza")'),p.inner_text('main')[:400]
    # 6) barbeiro edita o atendimento: adicionar serviço que não cabe é barrado; que cabe, salva
    p.locator('.pedido:has-text("Ana Souza") [data-a=editar]').click();p.wait_for_timeout(300)
    assert p.locator('form[data-f=editar] input[value=corte]').is_checked()
    p.check('form[data-f=editar] input[value=barba]');p.wait_for_timeout(150)
    assert 'Não cabe' in p.inner_text('#ed-err'),p.inner_text('#dlg')
    p.click('form[data-f=editar] button[type=submit]');p.wait_for_timeout(400)
    assert [x for x in p.evaluate("__st().bookings") if x['client_name']=='Ana Souza'][-1]['dur']==40,'salvou sem caber'
    p.click('#dlg [data-a=fecha]');p.wait_for_timeout(200)
    p.locator('.pedido:has-text("Bruno Lima") [data-a=aceitar]').click();p.wait_for_timeout(600);p.keyboard.press('Escape');p.wait_for_timeout(200)
    bid=[x for x in p.evaluate("__st().bookings") if x['client_name']=='Bruno Lima'][-1]['id']
    p.evaluate(f"detalhe(todos().find(i=>i.id=='{bid}').o+'|{bid}')");p.wait_for_timeout(300)
    assert p.locator('#dlg [data-a=editar]').count()==1 and 'Cancelar atendimento' in p.inner_text('#dlg'),p.inner_text('#dlg')
    p.click('#dlg [data-a=editar]');p.wait_for_timeout(300)
    p.check('form[data-f=editar] input[value=corte]');p.check('form[data-f=editar] input[value=sobrancelha]');p.wait_for_timeout(150)
    assert 'Fica' in p.inner_text('#ed-res') and not p.inner_text('#ed-err').strip(),p.inner_text('#dlg')
    p.locator('#dlg').screenshot(path='../s/editar-atendimento.png')
    p.click('form[data-f=editar] button[type=submit]');p.wait_for_timeout(700)
    bb=[x for x in p.evaluate("__st().bookings") if x['client_name']=='Bruno Lima'][-1]
    assert bb['dur']==100 and 'Sobrancelha' in bb['svc_name'] and bb['status']=='confirmado',bb
    # 7) remarcar: Bruno (10:40-12:20) vai para a 1ª opção livre; horário ocupado não aparece; 14:17 (encaixe) não aparece
    p.evaluate(f"detalhe(todos().find(i=>i.id=='{bid}').o+'|{bid}')");p.wait_for_timeout(300)
    p.screenshot(path='../s/detalhe-novo.png')
    p.click('#dlg [data-a=remarcar]');p.wait_for_timeout(300)
    hs=[int(x) for x in p.locator('#dlg [data-a=rm-t]').evaluate_all("l=>l.map(e=>e.dataset.v)")]
    assert 600 not in hs and 14*60+17 not in hs and hs,hs
    assert p.locator('#dlg [data-a=rm-ok]').is_disabled()
    alvo=[h for h in hs if h>=15*60][0];p.click(f'#dlg [data-a=rm-t][data-v="{alvo}"]');p.wait_for_timeout(200)
    p.screenshot(path='../s/remarcar.png')
    p.click('#dlg [data-a=rm-ok]');p.wait_for_timeout(700)
    bb=[x for x in p.evaluate("__st().bookings") if x['client_name']=='Bruno Lima'][-1]
    assert bb['start_min']==alvo and bb['status']=='confirmado',bb
    # qualquer minuto digitado pelo barbeiro
    p.evaluate(f"detalhe(todos().find(i=>i.id=='{bid}').o+'|{bid}')");p.wait_for_timeout(200);p.click('#dlg [data-a=remarcar]');p.wait_for_timeout(200)
    p.fill('#rm-hora','18:07');p.dispatch_event('#rm-hora','change');p.wait_for_timeout(200)
    assert '18:07' in p.inner_text('.rm-res');p.click('#dlg [data-a=rm-ok]');p.wait_for_timeout(600)
    assert [x for x in p.evaluate("__st().bookings") if x['client_name']=='Bruno Lima'][-1]['start_min']==18*60+7
    print('erros',errs);assert not errs;print('FLEXIVEL OK');b.close()
