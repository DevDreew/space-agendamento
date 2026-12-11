# Horário de início livre: qualquer minuto dentro das faixas livres; o fim sai da duração do serviço;
# o próximo cliente pode começar no minuto exato em que o anterior termina; sobreposição é recusada.
import json,datetime as dt
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
d=dt.date.today()+dt.timedelta(days=1)
while d.weekday()>4:d+=dt.timedelta(days=1)
DIA=d.isoformat()
def rota(r):
    return r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort())
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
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
    # 1) barba de 40 min às 14:17
    k=pg('/space');ate_horas(k)
    assert k.is_visible('#h-livre'),k.inner_text('main')[:500]
    k.locator('.h-livre').screenshot(path='../s/flex-campo.png')
    k.fill('#h-livre','14:17');k.wait_for_timeout(150)
    assert 'das 14:17 às 14:57' in k.inner_text('#h-livre-msg'),k.inner_text('#h-livre-msg')
    k.click('[data-a=hora-livre]');k.wait_for_timeout(300);pede(k,'Ana Souza','11944443333')
    bk=[x for x in k.evaluate("__st().bookings") if x['client_name']=='Ana Souza'][-1]
    assert bk['start_min']==14*60+17 and bk['dur']==40 and bk['barber_id']==B and bk['day']==DIA,bk
    # 2) outro cliente: 14:57 aparece livre (logo depois), 14:20 e 14:30 não cabem
    k2=pg('/space');ate_horas(k2)
    h=k2.locator('.hora:has-text("14:57")');assert h.count()==1 and h.is_enabled(),'14:57 não apareceu'
    t=k2.locator('.hora:has-text("14:20")')
    assert t.count()==0 or not t.is_enabled(),'14:20 deveria estar ocupado'
    k2.fill('#h-livre','14:30');k2.wait_for_timeout(150)
    assert k2.is_disabled('[data-a=hora-livre]') and 'não cabe' in k2.inner_text('#h-livre-msg')
    k2.fill('#h-livre','13:37');k2.wait_for_timeout(150)
    assert k2.is_enabled('[data-a=hora-livre]'),'13:37 (13:37-14:17) deveria caber'
    k2.screenshot(path='../s/flex-horas.png',full_page=True)
    h.click();k2.wait_for_timeout(300);pede(k2,'Bruno Lima','11955554444')
    bk2=[x for x in k2.evaluate("__st().bookings") if x['client_name']=='Bruno Lima'][-1]
    assert bk2['start_min']==14*60+57,bk2
    # 3) o servidor recusa sobreposição mesmo se a tela for burlada
    r=k2.evaluate(f"Store.sb.rpc('pedir_horario',{{p_slug:'space',p_barber:'{B}',p_day:'{DIA}',p_start:{14*60+40},p_svc:'barba',p_name:'Teste Burla',p_phone:'11966665555',p_note:''}}).then(x=>x.error&&x.error.message)")
    assert r=='horario_ocupado',r
    print('erros',errs);assert not errs;print('FLEXIVEL OK');b.close()
