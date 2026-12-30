# Design (banco falso): para cada uma das 8 cores da barbearia (Azul incluída) e os temas escuro e claro,
# nas telas do cliente e do painel:
# 1) contraste de todo texto visível pelo menos 4.5:1 (3:1 para texto grande: 24 px, ou 18.66 px em negrito);
# 2) "cor total": com uma cor diferente do ouro, nenhum elemento fica dourado (o ouro fixo não acompanha a loja).
from ambiente import *
import datetime as dt, sys
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[];falhas=[]
SP=dt.timezone(dt.timedelta(hours=-3))
CORES=[('Ouro','#d4ab5f'),('Prata','#c9cdd3'),('Cobre','#c8794a'),('Vermelho','#e0533d'),('Azul','#4f9be8'),('Verde','#4fbf86'),('Roxo','#a685f0'),('Rosa','#ec6fa5')]
MEDE=r'''()=>{
const rgba=s=>{const q=String(s).match(/color\(srgb ([^)]+)\)/);if(q){const p=q[1].split(/[ \/]+/).filter(Boolean).map(Number);return [p[0]*255,p[1]*255,p[2]*255,p.length>3?p[3]:1]}const m=String(s).match(/rgba?\(([^)]+)\)/);if(!m)return null;const p=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);return [p[0],p[1],p[2],p.length>3?p[3]:1]};
const lum=c=>{const f=c.slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*f[0]+.7152*f[1]+.0722*f[2]};
const sobre=(a,b)=>[0,1,2].map(i=>a[i]*a[3]+b[i]*(1-a[3])).concat(1);
const fundo=e=>{const camadas=[];for(let x=e;x;x=x.parentElement){const s=getComputedStyle(x);if(s.backgroundImage&&s.backgroundImage!='none'&&!/^url/.test(s.backgroundImage))return null;const c=rgba(s.backgroundColor);if(c&&c[3]>0){camadas.push(c);if(c[3]>=1)break}}
  let b=rgba(getComputedStyle(document.body).backgroundColor)||[0,0,0,1];if(b[3]<1)b=[11,11,12,1];for(let i=camadas.length-1;i>=0;i--)b=sobre(camadas[i],b);return b};
const vis=e=>{const r=e.getBoundingClientRect();if(!r.width||!r.height)return false;for(let x=e;x;x=x.parentElement){const s=getComputedStyle(x);if(s.visibility=='hidden'||s.display=='none'||+s.opacity<.99)return false}return !e.closest('#splash,.sr,[aria-hidden=true],details:not([open])>:not(summary),[disabled],.leaflet-container')};
const out=[];const vistos=new Set();
for(const e of document.querySelectorAll('#app *')){
  if(!e.childNodes.length||![...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim()))continue;
  if(!vis(e))continue;const s=getComputedStyle(e);const c=rgba(s.color);if(!c)continue;const b=fundo(e);if(!b)continue;
  const cc=sobre(c,b),l1=lum(cc),l2=lum(b),r=(Math.max(l1,l2)+.05)/(Math.min(l1,l2)+.05);
  const px=parseFloat(s.fontSize),bold=+s.fontWeight>=700,grande=px>=24||(bold&&px>=18.66),min=grande?3:4.5;
  if(r<min){const k=(e.className&&typeof e.className=='string'?e.className.split(' ')[0]:e.tagName)+':'+e.textContent.trim().slice(0,22);if(!vistos.has(k)){vistos.add(k);out.push(k+' '+r.toFixed(2)+' (mín '+min+')')}}}
return out}'''
OURO=r'''()=>{const g=/212, ?171, ?95|244, ?201, ?93(?!.*\))|229, ?205, ?159/;const o=[];
for(const e of document.querySelectorAll('#app *')){const r=e.getBoundingClientRect();if(!r.width||!r.height||e.closest('#splash,.leaflet-container,button.cor'))continue;
 for(const p of ['color','backgroundColor','borderTopColor','borderLeftColor','boxShadow','backgroundImage','outlineColor']){const v=getComputedStyle(e)[p];if(v&&/212, ?171, ?95/.test(v)){o.push((e.className&&typeof e.className=='string'?e.className.split(' ')[0]:e.tagName)+'.'+p);break}}
 for(const ps of ['::before','::after']){const s=getComputedStyle(e,ps);if(s.content&&s.content!='none'&&/212, ?171, ?95/.test(s.backgroundImage+s.backgroundColor+s.boxShadow))o.push((e.className&&typeof e.className=='string'?e.className.split(' ')[0]:e.tagName)+ps)}}
return [...new Set(o)].slice(0,12)}'''
def rota(r):
    return r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort())
def varre(p,tela):
    for tema in ['escuro','claro']:
        for nome,h in CORES:
            p.evaluate("([h,t])=>{U.corPrevia=h;U.temaPrevia=t;R(true)}",[h,tema]);p.wait_for_timeout(120)
            for f in p.evaluate(MEDE):falhas.append(f'contraste · {tela} · {tema} · {nome}: {f}')
            if nome=='Azul':
                for f in p.evaluate(OURO):falhas.append(f'cor total · {tela} · {tema} · Azul: ainda dourado em {f}')
    p.evaluate("()=>{U.corPrevia=null;U.temaPrevia=null;R(true)}")
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,timezone_id='America/Sao_Paulo');c.route('**/*',rota);c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1;window.open=()=>null')
    def pg(u):
        p=c.new_page();p.clock.install(time=dt.datetime(2026,12,14,11,0,tzinfo=SP));p.on('pageerror',lambda e:errs.append(str(e)));p.on('dialog',lambda d:d.accept());p.goto(U+u);p.wait_for_timeout(2000);return p
    p=pg('/space/painel');varre(p,'entrar do barbeiro')
    p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','dono@app.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(600)
    p.fill('#c-n','Space Barbearia');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(1500)
    hj=p.evaluate("hoje()")
    plano=[(hj,540,'confirmado','Carlos Mendes'),(hj,660,'confirmado','Diego Alves'),(hj,720,'confirmado','Bruno Lima'),(hj,780,'pendente','Igor Souza')]
    for i,(d,h,st,n) in enumerate(plano):
        p.evaluate("""async([d,h,n,t])=>{const c=C();await Store.sb.rpc('pedir_horario',{p_slug:'space',p_barber:c.barbers[0].id,p_day:d,p_start:h,p_svc:c.services[0].id,p_name:n,p_phone:t,p_note:''})}""",[d,h,n,'119%08d'%(11112222+i*1111)])
    p.evaluate("""(pl)=>{for(const k of Object.keys(localStorage)){try{const s=JSON.parse(localStorage.getItem(k));if(s&&s.bookings){s.bookings.filter(x=>!x.is_example).forEach(x=>{const m=pl.find(q=>q[0]==x.day&&q[1]==x.start_min);if(m)x.status=m[2]});localStorage.setItem(k,JSON.stringify(s))}}catch(e){}}}""",plano)
    p.reload();p.wait_for_timeout(1800)
    for h in ['hoje','agenda','clientes','resultados','ajustes']:
        p.evaluate(f"location.hash='{h}'");p.wait_for_timeout(500);varre(p,'painel '+h)
    k=pg('/space');varre(k,'cliente início')
    k.locator('.item').first.click();k.click('[data-a=svc-ok]');k.wait_for_timeout(400);varre(k,'cliente horários')
    k.locator('.hora:not([disabled])').first.click();k.wait_for_timeout(400);varre(k,'cliente comanda')
    k.click('button[type=submit]');k.wait_for_timeout(300);varre(k,'cliente comanda com erro')
    k.fill('#f-nome','Bruno Teste');k.fill('#f-tel','11955556666')
    if k.locator('input[name=avisar]').count():k.uncheck('input[name=avisar]')
    k.click('button[type=submit]');k.wait_for_timeout(1200);varre(k,'cliente pedido enviado')
    k.evaluate("location.hash='meus'");k.wait_for_timeout(500);varre(k,'cliente meus horários')
    # 3) animações: só transform/opacity (e translate/scale/rotate), e nada anima com "movimento reduzido"
    VARRE="""()=>{const ok=new Set(['transform','opacity','translate','scale','rotate','none']);const o=[];
      const vai=rs=>{for(const r of rs){if(r.cssRules&&!(r instanceof CSSKeyframesRule))vai(r.cssRules);
        if(r instanceof CSSKeyframesRule){for(const f of r.cssRules)for(let i=0;i<f.style.length;i++){const q=f.style[i];if(!ok.has(q)&&!/^animation-timing/.test(q))o.push('@keyframes '+r.name+': '+q)}}
        else if(r.style&&r.style.transitionProperty){for(const q of r.style.transitionProperty.split(',').map(x=>x.trim()))if(!ok.has(q))o.push(r.selectorText+' transition: '+q)}}};
      for(const sh of document.styleSheets){try{vai(sh.cssRules)}catch(e){}}return [...new Set(o)]}"""
    ruins=k.evaluate(VARRE)
    for r in ruins:falhas.append('animação fora de transform/opacity: '+r)
    h=c.new_page();h.goto(U+'/buscar');h.wait_for_timeout(1500)
    for r in h.evaluate(VARRE):falhas.append('página inicial: animação fora de transform/opacity: '+r)
    h2=c.new_page();h2.emulate_media(reduced_motion='reduce');h2.goto(U+'/buscar');h2.wait_for_timeout(300)
    if h2.locator('#splash .sp-nome span').count() and h2.evaluate("()=>getComputedStyle(document.querySelector('#splash .sp-nome span')).opacity")!='1':falhas.append('página inicial com movimento reduzido: letras da abertura invisíveis')
    q=c.new_page();q.emulate_media(reduced_motion='reduce');q.goto(U+'/space');q.wait_for_timeout(2500);q.locator('.item').first.click();q.wait_for_timeout(50)
    vivas=q.evaluate("()=>document.getAnimations().filter(a=>!(a.effect&&a.effect.target&&a.effect.target.closest&&a.effect.target.closest('#splash'))).map(a=>(a.animationName||a.transitionProperty||'?')+' em '+((a.effect&&a.effect.target&&a.effect.target.className)||''))")
    for v in vivas:falhas.append('movimento reduzido ainda anima: '+str(v))
    nome=q.evaluate("()=>{const s=document.querySelector('.sp-nome span');return s?getComputedStyle(s).opacity:'1'}")
    if q.locator('#splash').count() and nome!='1':falhas.append('abertura com movimento reduzido: letras invisíveis')
    b.close()
if errs:falhas.append(f'erros JS: {errs[:2]}')
for f in falhas:print(' -',f)
print(len(falhas),'problemas')
assert not falhas,f'{len(falhas)} problemas'
print('DESIGN OK')
