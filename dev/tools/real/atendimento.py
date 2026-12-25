# Atendimento (celular 390x844, segunda às 11:00, banco falso):
# 1) cartão "Agora" no topo de Hoje com o cliente da vez e botões Atendido, Não veio, Remarcar e WhatsApp;
# 2) ordem de Hoje: Agora, Responder agora, Sem baixa, Fila de hoje, lembretes e só depois o resumo do dia;
#    a fila aparece até a 2a tela e os lembretes não usam botão dourado;
# 3) pedido para responder compacto: Aceitar e Recusar à vista, o resto em "Mais opções";
# 4) cliente: ao enviar com erro, o cursor vai para o campo errado.
from ambiente import *
import datetime as dt
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[];falhas=[]
SP=dt.timezone(dt.timedelta(hours=-3))
def ok(c,msg):
    if not c:falhas.append(msg)
def rota(r):
    return r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort())
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,timezone_id='America/Sao_Paulo');c.route('**/*',rota);c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1;window.open=()=>null')
    def pg(u):
        p=c.new_page();p.clock.install(time=dt.datetime(2026,12,14,11,0,tzinfo=SP));p.on('pageerror',lambda e:errs.append(str(e)));p.on('dialog',lambda d:d.accept());p.goto(U+u);p.wait_for_timeout(2000);return p
    p=pg('/space/painel');p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','dono@app.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(600)
    p.fill('#c-n','Space Barbearia');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(1500)
    hj=p.evaluate("hoje()");am=p.evaluate("soma(hoje(),1)")
    nomes=['Carlos Mendes','Diego Alves','Bruno Lima','Felipe Rocha','Gustavo Reis','Henrique Dias','Igor Souza','João Pedro','Lucas Prado','Marcos Vieira','Nicolas Melo']
    plano=[(hj,540,'confirmado'),(hj,660,'confirmado'),(hj,720,'confirmado'),(hj,840,'confirmado'),(hj,900,'confirmado'),(hj,960,'confirmado'),(hj,780,'pendente'),(hj,1020,'pendente'),(am,600,'confirmado'),(am,660,'confirmado'),(am,720,'confirmado')]
    for i,(d,h,st) in enumerate(plano):
        p.evaluate("""async([d,h,n,t])=>{const c=C();await Store.sb.rpc('pedir_horario',{p_slug:'space',p_barber:c.barbers[0].id,p_day:d,p_start:h,p_svc:c.services[0].id,p_name:n,p_phone:t,p_note:''})}""",[d,h,nomes[i],'119%08d'%(11112222+i*1111)])
    p.evaluate("""(pl)=>{for(const k of Object.keys(localStorage)){try{const s=JSON.parse(localStorage.getItem(k));if(s&&s.bookings){s.bookings.filter(x=>!x.is_example).forEach(x=>{const m=pl.find(q=>q[0]==x.day&&q[1]==x.start_min);if(m)x.status=m[2]});localStorage.setItem(k,JSON.stringify(s))}}catch(e){}}}""",plano)
    p.reload();p.wait_for_timeout(1800)
    topo=lambda sel:p.evaluate("(s)=>{const e=document.querySelector(s);return e?Math.round(e.getBoundingClientRect().top+scrollY):-1}",sel)
    # 1) cartão Agora
    ag=p.locator('section.ag-card')
    ok(ag.count()==1,'Hoje: falta o cartão "Agora"')
    if ag.count():
        t=ag.inner_text();ok('Diego Alves' in t and '11:00' in t,f'Agora: deveria mostrar 11:00 Diego Alves, mostra: {t[:120]!r}')
        ok('Bruno Lima' in t,'Agora: deveria mostrar quem vem depois (12:00 Bruno Lima)')
        for nome,sel in [('Atendido','[data-v$="|concluido"]'),('Não veio','[data-v$="|nao-veio"]'),('Remarcar','[data-a=remarcar]'),('WhatsApp','a.tel-zap, a[href*="wa.me"]')]:
            ok(ag.locator(sel).count()>=1,f'Agora: falta o botão {nome}')
        y=topo('section.ag-card [data-v$="|concluido"]');ok(0<=y and y+52<=844,f'Agora: botão Atendido fora da 1a tela (y={y})')
    # 2) ordem e tamanho
    ordem=p.evaluate("""()=>{const q=t=>{const h=[...document.querySelectorAll('main h2')].find(e=>e.innerText.toLowerCase().includes(t));return h?Math.round(h.getBoundingClientRect().top+scrollY):-1};const a=document.querySelector('section.ag-card'),k=document.querySelector('.kpis');
      return {agora:a?Math.round(a.getBoundingClientRect().top+scrollY):-1,responder:q('responder agora'),baixa:q('sem baixa'),fila:q('fila de hoje'),lembrar:q('lembrar os clientes de hoje'),resumo:k?Math.round(k.getBoundingClientRect().top+scrollY):-1}}""")
    print('posições',ordem)
    seq=['agora','responder','baixa','fila','lembrar','resumo']
    ok(all(ordem[a]>=0 for a in seq) and all(ordem[a]<ordem[b] for a,b in zip(seq,seq[1:])),f'Hoje: ordem esperada {seq}, veio {ordem}')
    ok(0<=ordem['fila']<2*844,f'Hoje: "Fila de hoje" deveria começar até a 2a tela (y={ordem["fila"]})')
    dour=p.evaluate("[...document.querySelectorAll('a[data-lembra]')].filter(a=>!a.classList.contains('sec')).length")
    ok(dour==0,f'Lembretes: {dour} botões dourados (deveriam ser discretos)')
    # 3) pedido compacto
    ped=p.locator('.pedido').first;hp=ped.bounding_box()['height']
    ok(hp<=290,f'Pedido: ocupa {round(hp)} px (meta até 290)')
    ok(ped.locator('[data-a=aceitar]').is_visible() and ped.locator('[data-a=recusar]').is_visible(),'Pedido: Aceitar e Recusar devem ficar à vista')
    mais=ped.locator('summary')
    ok(mais.count()==1 and 'Mais opções' in (mais.inner_text() if mais.count() else ''),'Pedido: falta "Mais opções"')
    if mais.count():
        mais.click();p.wait_for_timeout(200)
        ok(ped.locator('[data-a=remarcar]').is_visible() and ped.locator('[data-a=editar]').is_visible(),'Pedido: Mais opções deveria mostrar Remarcar e Serviços')
        ok('CONFIRMAR ' not in ped.inner_text() and 'Pelo WhatsApp' not in ped.inner_text(),'Pedido: o número do app não responde, então não pode pedir para responder CONFIRMAR no WhatsApp')
    p.screenshot(path=TMP+'/atendimento-hoje.png')
    # 1b) Atendido no cartão Agora dá baixa no cliente da vez e o cartão passa para o próximo
    if ag.count():
        ag.locator('[data-v$="|concluido"]').first.click();p.wait_for_timeout(900)
        p.evaluate("const d=document.querySelector('#dlg');if(d&&d.open)d.close()");p.wait_for_timeout(300)
        st=p.evaluate("(todos().find(x=>x.d==hoje()&&x.s==660)||{}).st");ok(st=='concluido',f'Atendido no Agora: status ficou {st}')
        t=p.locator('section.ag-card').inner_text() if p.locator('section.ag-card').count() else ''
        ok('Bruno Lima' in t and 'Diego Alves' not in t,f'Agora: depois do Atendido deveria mostrar 12:00 Bruno Lima, mostra {t[:100]!r}')
    # 4) cliente: cursor no campo com erro
    k=pg('/space');k.locator('.item').first.click();k.click('[data-a=svc-ok]');k.wait_for_timeout(400);k.locator('.hora:not([disabled])').first.click();k.wait_for_timeout(400)
    k.click('button[type=submit]');k.wait_for_timeout(400)
    ok(k.evaluate("document.activeElement.id")=='f-nome',f'Cliente: com erro o cursor deveria ir para o nome (foi para {k.evaluate("document.activeElement.id")!r})')
    k.fill('#f-nome','Bruno Teste');k.click('button[type=submit]');k.wait_for_timeout(400)
    ok(k.evaluate("document.activeElement.id")=='f-tel',f'Cliente: com WhatsApp vazio o cursor deveria ir para o WhatsApp (foi para {k.evaluate("document.activeElement.id")!r})')
    b.close()
if errs:falhas.append(f'erros JS: {errs[:2]}')
for f in falhas:print(' -',f)
assert not falhas,f'{len(falhas)} problemas'
print('ATENDIMENTO OK')
