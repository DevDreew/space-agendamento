# Navegação e botões (celular 390 px):
# - toda tela de entrar tem caminho de volta (página da barbearia ou página inicial);
# - botões, links soltos e caixas de marcar com pelo menos 44 px (links dentro de uma frase ficam de fora);
# - nenhum botão só de ícone sem nome; campo escondido fora da ordem do Tab.
from ambiente import *
import datetime as dt
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[];falhas=[]
MEDE='''(raiz)=>{const R=raiz?document.querySelector(raiz):document;const vis=e=>{const r=e.getBoundingClientRect();const s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!='hidden'&&s.display!='none'&&!e.closest('#splash')&&s.opacity!='0'&&!e.classList.contains('sr')&&(e.tagName=='SUMMARY'||!e.closest('details:not([open])'))};
const o={peq:[],semNome:[]};
for(const e of [...R.querySelectorAll('button,a[href],input:not([type=hidden]),select,textarea,summary,label.btn')].filter(vis).filter(e=>raiz||!e.closest('#dlg'))){
 let nome=(e.getAttribute('aria-label')||e.getAttribute('title')||e.innerText||e.value||e.placeholder||'').trim();
 if(!nome&&e.id){const l=document.querySelector('label[for="'+e.id+'"]');if(l)nome=l.innerText.trim()}
 if(!nome&&e.closest('label'))nome=e.closest('label').innerText.trim();
 if(!nome)o.semNome.push(e.outerHTML.slice(0,80));
 const emFrase=e.tagName=='A'&&getComputedStyle(e).display=='inline'&&e.parentElement&&e.parentElement.innerText.trim().length>e.innerText.trim().length+8;
 const alvo=e.tagName=='INPUT'&&/checkbox|radio/.test(e.type)?(e.closest('label')||e):e;const r=alvo.getBoundingClientRect();
 if(!emFrase&&(r.height<43.5||r.width<43.5)&&!e.closest('.leaflet-control-attribution'))o.peq.push((e.className&&typeof e.className=='string'?e.className.split(' ')[0]:e.tagName)+' "'+nome.slice(0,24)+'" '+Math.round(r.width)+'x'+Math.round(r.height))}
return o}'''
def confere(p,tela,raiz=None):
    p.wait_for_timeout(300);r=p.evaluate(MEDE,raiz)
    for x in r['peq']:falhas.append(f'{tela}: pequeno para o dedo: {x}')
    for x in r['semNome']:falhas.append(f'{tela}: sem nome: {x}')
def saida(p,tela,href):
    a=p.locator(f'main a[href="{href}"]')
    if not a.count() or not a.first.is_visible():falhas.append(f'{tela}: sem caminho de volta para {href}')
def rota(r):
    return r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort())
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,timezone_id='America/Sao_Paulo');c.route('**/*',rota);c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1;window.open=()=>null')
    def pg(u):
        p=c.new_page();p.clock.install(time=dt.datetime(2026,12,14,11,0));p.on('pageerror',lambda e:errs.append(str(e)));p.on('dialog',lambda d:d.dismiss());p.goto(U+u);p.wait_for_timeout(2000);return p
    # entrar (barbeiro): volta para a página da barbearia, nos 3 modos
    p=pg('/space/painel');saida(p,'entrar do barbeiro','/space');confere(p,'entrar do barbeiro')
    for m in ['cadastro','esqueci']:
        p.click('[data-a=acesso][data-v=login]') if p.locator('[data-a=acesso][data-v=login]').count() else None
        p.click(f'[data-a=acesso][data-v={m}]');p.wait_for_timeout(300);saida(p,f'{m} do barbeiro','/space');confere(p,f'{m} do barbeiro')
    # entrar do dono do app: volta para a página inicial
    a=pg('/admin');saida(a,'entrar do dono','/buscar');a.close()
    # cria a barbearia e dois pedidos
    p.click('[data-a=acesso][data-v=cadastro]') if p.locator('#l-e').count()==0 else None
    p.goto(U+'/space/painel');p.wait_for_timeout(1500);p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','dono@app.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(600)
    p.fill('#c-n','Space Barbearia');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(1500)
    B=p.evaluate("C().barbers[0].id")
    for i,(n,t) in enumerate([('Carlos Mendes','11911112222'),('Diego Alves','11922223333')]):
        p.evaluate(f"Store.sb.rpc('pedir_horario',{{p_slug:'space',p_barber:'{B}',p_day:'2026-12-14',p_start:{720+i*60},p_svc:'corte',p_name:'{n}',p_phone:'{t}',p_note:''}})")
    p.reload();p.wait_for_timeout(1500)
    for h in ['hoje','agenda','clientes','resultados','ajustes']:
        p.evaluate(f"location.hash='{h}'");p.wait_for_timeout(500);confere(p,'painel '+h)
    # cliente
    k=pg('/space');confere(k,'cliente início')
    k.locator('.item').first.click();k.click('[data-a=svc-ok]');k.wait_for_timeout(400);confere(k,'cliente horários')
    k.locator('.hora:not([disabled])').first.click();k.wait_for_timeout(400);confere(k,'cliente comanda')
    k.fill('#f-nome','Bruno Teste');k.fill('#f-tel','11955556666')
    if k.locator('input[name=avisar]').count():k.uncheck('input[name=avisar]')
    k.click('button[type=submit]');k.wait_for_timeout(1200);confere(k,'cliente pedido enviado')
    t=k.locator('.conta-tel')
    if t.count() and t.get_attribute('tabindex')!='-1':falhas.append('pedido enviado: campo escondido entra na ordem do Tab')
    k.evaluate("location.hash='meus'");k.wait_for_timeout(500);confere(k,'cliente meus horários')
    # dono do app
    p.evaluate("Store.sb.auth.signOut()");p.wait_for_timeout(300)
    a=pg('/admin');a.fill('#l-e','dono@app.com');a.fill('#l-s','senha1234');a.click('button[type=submit]');a.wait_for_timeout(1500);confere(a,'dono início')
    for v in ['lojas','analise','financeiro','ajustes']:
        (a.locator(f'[data-a=adm-aba][data-v={v}]').first.is_visible() or a.click('[data-a=adm-mais]'));a.click(f'[data-a=adm-aba][data-v={v}]');a.wait_for_timeout(600);confere(a,'dono '+v)
    b.close()
if errs:falhas.append(f'erros: {errs[:2]}')
for f in falhas:print(' -',f)
assert not falhas,f'{len(falhas)} problemas'
print('NAVEGACAO OK')
