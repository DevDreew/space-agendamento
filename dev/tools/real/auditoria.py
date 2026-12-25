# Auditoria: entra em cada tela, clica em cada botão e confere erros, janelas sem saída e links errados.
from ambiente import *
import datetime as dt, re, json, sys
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765'
PERIGO={'comp','sair','sair-conta','excluir-conta','adm-excluir','limpar','limpar2','carregar','cancelar-exclusao','tira','rm-bar','rm-svc','rm-plano','rm-prod','mb-rm-ok','pagar-mp','pagar-anual','pagar-destaque','assinar-mp','imprimir-qr','push','geo-gps','perto-gps','reabrir'}
achados=[];cont={'cliques':0,'janelas':0,'links':0}
def achado(tela,item,msg):
    achados.append((tela,item,msg))
def checa_links(p,tela):
    for h in p.locator('a[href]').evaluate_all("l=>l.map(a=>a.getAttribute('href'))"):
        cont['links']+=1
        if re.search(r'undefined|null|NaN|\$\{',h or ''):achado(tela,'link',f'link quebrado: {h[:80]}')
        if h.startswith('/') and not re.match(r'^/(buscar|termos|privacidade|admin|space|[a-z0-9-]+)(/|$|#|\?)',h):achado(tela,'link',f'endereço estranho: {h[:80]}')
        m=re.search(r'wa\.me/(\d*)',h or '')
        if m and len(m.group(1))<12:achado(tela,'link',f'WhatsApp sem número completo: {h[:60]}')
        if '/space' in (h or '') and tela.startswith('bryan'):achado(tela,'link',f'aponta para a Space: {h[:80]}')
def dlg_aberto(p):
    return p.evaluate("(()=>{const d=document.querySelector('#dlg');return !!(d&&d.open)})()")
def fecha_tudo(p):
    for _ in range(3):
        if not dlg_aberto(p):return True
        p.keyboard.press('Escape');p.wait_for_timeout(150)
    return not dlg_aberto(p)
def varre(p,tela,volta):
    vistos=set()
    for rodada in range(60):
        els=p.locator('main [data-a], header [data-a], nav [data-a], .barra [data-a], #app [data-a]')
        alvo=None
        for i in range(els.count()):
            e=els.nth(i)
            try:
                if not e.is_visible() or e.is_disabled():continue
                a=e.get_attribute('data-a');v=e.get_attribute('data-v') or ''
            except Exception:continue
            chave=a+'|'+v[:30]
            if chave in vistos or a in PERIGO:continue
            vistos.add(chave);alvo=(e,a,v);break
        if not alvo:break
        e,a,v=alvo;cont['cliques']+=1
        antes=len(errs)
        try:e.click(timeout=3000)
        except Exception as x:achado(tela,a,f'não deu para clicar: {str(x)[:80]}');continue
        p.wait_for_timeout(350)
        if len(errs)>antes:achado(tela,a,'erro de JavaScript: '+errs[-1][:120])
        if dlg_aberto(p):
            cont['janelas']+=1
            temx=p.locator('#dlg [data-a=fecha]').count()
            if not temx:achado(tela,a,'janela abriu sem X nem Voltar')
            checa_links(p,tela+'>janela '+a)
            # clica em tudo dentro da janela uma vez (sem enviar formulário)
            if not fecha_tudo(p):achado(tela,a,'janela não fecha com Esc')
            if dlg_aberto(p):
                try:p.locator('#dlg [data-a=fecha]').first.click();p.wait_for_timeout(200)
                except Exception:pass
                if dlg_aberto(p):achado(tela,a,'janela PRESA: não fecha');p.reload();p.wait_for_timeout(1500)
        # ainda responde? volta para a tela de origem
        volta(p)
        if p.locator('#app').inner_text().strip()=='' :achado(tela,a,'tela ficou em branco')
def janelas_internas(p,tela,abre_js):
    # abre uma janela e clica em todos os botões dela, conferindo que nada trava
    p.evaluate(abre_js);p.wait_for_timeout(400)
    if not dlg_aberto(p):achado(tela,abre_js[:40],'janela não abriu');return
    vistos=set()
    for rodada in range(40):
        if not dlg_aberto(p):p.evaluate(abre_js);p.wait_for_timeout(300)
        els=p.locator('#dlg [data-a]');alvo=None
        for i in range(els.count()):
            e=els.nth(i)
            try:
                if not e.is_visible() or e.is_disabled():continue
                a=e.get_attribute('data-a');v=e.get_attribute('data-v') or ''
            except Exception:continue
            if a in PERIGO or a=='fecha' or (a+v) in vistos:continue
            vistos.add(a+v);alvo=(e,a);break
        if not alvo:break
        e,a=alvo;cont['cliques']+=1;antes=len(errs)
        try:e.click(timeout=3000)
        except Exception as x:achado(tela,a,'não deu para clicar: '+str(x)[:60]);continue
        p.wait_for_timeout(300)
        if len(errs)>antes:achado(tela,a,'erro de JavaScript: '+errs[-1][:120])
        if dlg_aberto(p) and not p.locator('#dlg [data-a=fecha]').count():achado(tela,a,'janela sem X depois do clique')
    fecha_tudo(p)
    if dlg_aberto(p):achado(tela,'janela','PRESA no fim')

errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    for W,H,nome in [(390,844,'celular'),(820,1180,'tablet'),(1280,860,'computador')]:
        c=b.new_context(viewport={'width':W,'height':H},timezone_id='America/Sao_Paulo')
        # o aviso de instalar/notificações tem teste próprio; aqui simula que o usuário já fechou
        c.add_init_script("try{['instalar','push','instalar-cli','push-cli'].forEach(k=>sessionStorage.setItem('ban_'+k,'1'))}catch(e){}")
        c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
        c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1;window.open=()=>null')
        p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.on('dialog',lambda d:d.dismiss())
        p.clock.install(time=dt.datetime(2026,12,12,11,0))
        p.goto(U+'/barbearia-bryan/painel');p.wait_for_timeout(700);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','b@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(700);p.fill('#c-n','Barbearia Bryan');p.fill('#c-s','barbearia-bryan');p.fill('#c-w','11940004203');p.click('button[type=submit]');p.wait_for_timeout(1400)
        p.evaluate("location.hash='ajustes'");p.wait_for_timeout(500);p.click('[data-a=carregar]');p.wait_for_timeout(2500);p.reload();p.wait_for_timeout(1500)
        for aba in ['hoje','agenda','clientes','resultados','ajustes']:
            vol=lambda q,aba=aba:(fecha_tudo(q),q.evaluate(f"location.hash='{aba}'"),q.wait_for_timeout(250))
            vol(p);checa_links(p,f'bryan-painel-{nome}:{aba}')
            varre(p,f'bryan-painel-{nome}:{aba}',vol)
        # janelas principais por dentro
        x=p.evaluate("(todos().find(i=>i.st=='confirmado'&&i.d>=hoje())||{}).o")
        xid=p.evaluate("(todos().find(i=>i.st=='confirmado'&&i.d>=hoje())||{}).id")
        p.evaluate("location.hash='hoje'");p.wait_for_timeout(300)
        janelas_internas(p,f'painel-{nome}:Novo horário',"ACOES.manual()")
        janelas_internas(p,f'painel-{nome}:Atendimento',f"detalhe('{x}|{xid}')")
        janelas_internas(p,f'painel-{nome}:Remarcar',f"ACOES.remarcar('{x}|{xid}')")
        janelas_internas(p,f'painel-{nome}:Serviços',f"ACOES.editar('{x}|{xid}')")
        janelas_internas(p,f'painel-{nome}:Atendi sem horário',"ACOES.feito()")
        # página do cliente
        k=c.new_page();k.on('pageerror',lambda e:errs.append('cliente: '+str(e)));k.on('dialog',lambda d:d.dismiss())
        k.goto(U+'/barbearia-bryan');k.wait_for_timeout(1500)
        volk=lambda q:(fecha_tudo(q),q.wait_for_timeout(150))
        checa_links(k,f'bryan-cliente-{nome}')
        varre(k,f'bryan-cliente-{nome}',volk)
        # fluxo completo de agendamento do cliente
        k.goto(U+'/barbearia-bryan');k.wait_for_timeout(1500)
        try:
            k.locator('[data-a=svc]').first.click();k.wait_for_timeout(200)
            if k.locator('[data-a=svc-ok]').count():k.click('[data-a=svc-ok]');k.wait_for_timeout(400)
            k.locator('.hora:not([disabled])').first.click();k.wait_for_timeout(400)
            k.screenshot(path=TMP+f'/aud/cliente-{nome}-dados.png')
            k.fill('#f-nome','Cliente Auditoria')
            k.fill('#f-tel','11977771234');k.locator('#f-tel').evaluate('e=>e.form.requestSubmit()');k.wait_for_timeout(1200)
            # o WhatsApp do cliente abre com o pedido para o barbeiro; no teste o navegador sai do app, então volta
            if not k.url.startswith(U):cont['whatsapp']=cont.get('whatsapp',0)+1;k.goto(U+'/barbearia-bryan#meus');k.wait_for_timeout(1500)
            k.screenshot(path=TMP+f'/aud/cliente-{nome}-fim.png')
            ok=any(x['client_name']=='Cliente Auditoria' for x in k.evaluate('__st().bookings'))
            if not ok:achado(f'cliente-{nome}','agendar','pedido do cliente não foi salvo')
        except Exception as x:achado(f'cliente-{nome}','agendar','fluxo de agendamento travou: '+str(x)[:120])
        c.close()
    b.close()
print(json.dumps(cont))
print('ACHADOS',len(achados))
for t,i,m in achados:print(f'- [{t}] {i}: {m}')
print('ERROS JS',len(errs));[print('  ',e[:200]) for e in errs[:15]]
