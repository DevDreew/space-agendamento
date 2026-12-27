import pathlib as _pl;RAIZ=str(_pl.Path(__file__).resolve().parents[1])
import sys as _s;_s.path.insert(0,RAIZ+'/tools/real')
from ambiente import *
import subprocess as _sp;_sp.run([_s.executable,RAIZ+'/build.py'],check=True,capture_output=True) # sempre testa a versão atual
import base64,pathlib,sys,json
from playwright.sync_api import sync_playwright
T=pathlib.Path(RAIZ+'/tools/node_modules/@fontsource')
def face(fam,dir,w):
    d=base64.b64encode((T/f'{dir}/files/{dir}-latin-{w}-normal.woff2').read_bytes()).decode()
    return f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/woff2;base64,{d})}}"
css=''.join(face('Big Shoulders Display','big-shoulders-display',w) for w in (700,800,900))+''.join(face('Figtree','figtree',w) for w in (400,500,600,700))
MOCK=r'''
(()=>{const store={};const subs=new Set();const merge=(a,b)=>{for(const k in b){if(b[k]&&typeof b[k]=='object'&&!Array.isArray(b[k])){a[k]=a[k]&&typeof a[k]=='object'?a[k]:{};merge(a[k],b[k])}else a[k]=b[k]}};
const parity=(p,ev)=>{const n=p.split('/').length;if((n%2==0)!==ev)throw new TypeError('parity '+p);if(!/^[\w\-.~:@+\/]+$/.test(p))throw new TypeError('grammar '+p)};
const snapD=(p)=>({id:p.split('/').pop(),exists:p in store,data:()=>store[p]?JSON.parse(JSON.stringify(store[p])):undefined,metadata:{fromCache:false,hasPendingWrites:false}});
const notify=()=>queueMicrotask(()=>subs.forEach(f=>f()));
const coll=p=>{parity(p,false);const docs=()=>Object.keys(store).filter(k=>k.startsWith(p+'/')&&k.split('/').length==p.split('/').length+1).sort().map(snapD);const qs=()=>{const d=docs();return{docs:d,size:d.length,empty:!d.length,docChanges:()=>[],metadata:{fromCache:false,hasPendingWrites:false}}};return{path:p,get:async()=>qs(),onSnapshot(n){const f=()=>n(qs());subs.add(f);setTimeout(f,0);return()=>subs.delete(f)},doc:id=>doc(p+'/'+id)}};
const doc=p=>{parity(p,true);return{id:p.split('/').pop(),path:p,get:async()=>snapD(p),set:async d=>{store[p]=JSON.parse(JSON.stringify(d));notify()},update:async d=>{if(!(p in store))throw{code:'invalid_argument'};merge(store[p],JSON.parse(JSON.stringify(d)));notify()},delete:async()=>{delete store[p];notify()},acquire:async()=>({acquired:true}),onSnapshot(n){const f=()=>n(snapD(p));subs.add(f);setTimeout(f,0);return()=>subs.delete(f)}}};
window.__store=store;const db={doc,collection:coll};const user={id:async()=>'uidCLIENTE1',canEdit:async()=>true,isOwner:async()=>true,can:async()=>true};
window.claude={use:async n=>n=='db'?db:n=='user'?user:null}})();
'''
errs=[]
def nova(b,w,h,mock=False):
    c=b.new_context(viewport={'width':w,'height':h},has_touch=w<500);c.add_init_script("try{sessionStorage.setItem('aj-abertos','[\"*\"]')}catch(e){}") # Ajustes com todos os assuntos abertos
    c.route('**/*',lambda r: r.continue_() if r.request.url.startswith('file:') else (r.fulfill(body=css,content_type='text/css') if 'fonts.googleapis' in r.request.url else r.abort()))
    if mock:c.add_init_script(MOCK)
    p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)+' @ '+str(e.stack)[:400]));p.on('console',lambda m:errs.append(m.text) if m.type=='error' and 'ERR_FAILED' not in m.text else None)
    p.goto('file://'+RAIZ+'/index.html');p.wait_for_timeout(500);return p
O=RAIZ+'/tools/s'
pathlib.Path(O).mkdir(exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    # fluxo no modo local
    p=nova(b,390,844)
    p.screenshot(path=f'{O}/1-inicio.png')
    assert p.locator('.item').count()==5
    p.click('.item:has-text("Corte e barba")');p.click('[data-a=svc-ok]');p.wait_for_timeout(100)
    assert p.locator('.hora').count()>0
    # dia seguinte aberto
    p.locator('.dia:not([disabled])').nth(1).click()
    p.locator('.hora:not([disabled])').first.click();p.wait_for_timeout(100)
    p.click('button[type=submit]');p.wait_for_timeout(100)
    assert p.locator('.err').count()==2,'validacao'
    p.screenshot(path=f'{O}/2-comanda-erro.png')
    p.fill('#f-nome','Carlos Teste');p.fill('#f-tel','11912345678')
    assert p.input_value('#f-tel')=='(11) 91234-5678'
    p.click('button[type=submit]');p.wait_for_timeout(200)
    assert p.locator('.carimbo.pendente').count()==1,'pendente'
    p.screenshot(path=f'{O}/3-enviado.png',full_page=True)
    # horário do pedido fica ocupado
    r=p.evaluate("(()=>{const x=todos().find(i=>i.o==Store.uid);return {ok:cabe(x.b,x.d,x.s,x.dur),x}})()")
    assert r['ok'] is False,'horario devia ocupar'
    # barbeiro aceita
    p.evaluate("location.hash='hoje'");p.wait_for_timeout(150)
    p.screenshot(path=f'{O}/4-hoje-mobile.png',full_page=True)
    c=p.locator('.pedido:has-text("Carlos Teste")');assert c.count()==1
    c.locator('[data-a=aceitar]').click();p.wait_for_timeout(200)
    assert p.locator('#dlg[open] a[href*="phone=5511912345678"]').count()==1,'wa'
    p.click('#dlg button[data-a=fecha]')
    p.evaluate("location.hash='meus'");p.wait_for_timeout(150)
    assert p.locator('.etiqueta:has-text("Corte e barba") .pill.confirmado').count()>=1,'cliente ve confirmado'
    # cliente cancela e horário volta
    p.locator('[data-a=cli-cancela]').first.click();p.locator('[data-a=cli-cancela2]').click();p.wait_for_timeout(150)
    assert p.evaluate("(()=>{const x=todos().find(i=>i.o==Store.uid);return cabe(x.b,x.d,x.s,x.dur)&&x.st})()")=='cancelado','libera'
    # ajustes muda preço e aparece pro cliente
    p.evaluate("location.hash='ajustes'");p.wait_for_timeout(150)
    p.locator('[data-a=ed-svc]:has-text("Corte e barba")').click();p.fill('#s-p','95');p.click('#dlg button[type=submit]');p.wait_for_timeout(150)
    p.evaluate("location.hash='agendar'");p.wait_for_timeout(150)
    assert 'R$ 95' in p.locator('.item:has-text("Corte e barba")').inner_text().replace('\xa0',' '),'preco'
    # sem scroll horizontal
    for h in ['agendar','meus','hoje','agenda','clientes','resultados','ajustes']:
        p.evaluate(f"location.hash='{h}'");p.wait_for_timeout(100)
        o=p.evaluate("document.documentElement.scrollWidth-innerWidth");assert o<=0,(h,o)
    # desktop
    d=nova(b,1366,860)
    d.screenshot(path=f'{d and O}/5-cli-desk.png')
    for h in ['hoje','agenda','resultados']:
        d.evaluate(f"location.hash='{h}'");d.wait_for_timeout(150);d.screenshot(path=f'{O}/6-{h}.png')
        assert d.evaluate("document.documentElement.scrollWidth-innerWidth")<=0,h
    # manual e conflito
    d.evaluate("location.hash='agenda'");d.wait_for_timeout(100)
    # modo banco simulado
    m=nova(b,390,844,mock=True);m.wait_for_timeout(300)
    assert m.evaluate("Store.mode")=='db'
    m.click('.item:has-text("Corte")');m.click('[data-a=svc-ok]');m.wait_for_timeout(100)
    m.locator('.dia:not([disabled])').nth(1).click();m.locator('.hora:not([disabled])').first.click();m.wait_for_timeout(50)
    m.fill('#f-nome','Ana');m.fill('#f-tel','11955554444');m.click('button[type=submit]');m.wait_for_timeout(300)
    keys=m.evaluate("Object.keys(__store)");print(keys)
    assert 'slots/uidCLIENTE1' in keys and 'clientes/uidCLIENTE1' in keys
    s=json.dumps(m.evaluate("__store['slots/uidCLIENTE1']"));assert 'Ana' not in s and '5555' not in s,'PII em slots'
    m.evaluate("location.hash='hoje'");m.wait_for_timeout(200)
    m.locator('[data-a=aceitar]').first.click();m.wait_for_timeout(200)
    assert '"confirmado"' in json.dumps(m.evaluate("__store['slots/uidCLIENTE1']")),'status db'
    m.click('#dlg button[data-a=fecha]')
    m.evaluate("location.hash='ajustes'");m.wait_for_timeout(200)
    m.locator('[data-a=ed-svc]:has-text("Barba")').first.click();m.fill('#s-p','44');m.click('#dlg button[type=submit]');m.wait_for_timeout(200)
    assert 'config/shop' in m.evaluate("Object.keys(__store)")
    m.locator('[data-a=carregar]').click();m.wait_for_timeout(500)
    assert 'slots/ex-11987650101' in m.evaluate('Object.keys(__store)'),'exemplos'
    assert m.locator('[data-a=limpar]').count()==1
    m.locator('[data-a=limpar]').click();m.locator('[data-a=limpar2]').click();m.wait_for_timeout(400)
    assert 'slots/ex-11987650101' not in m.evaluate('Object.keys(__store)'),'apagar'
    b.close()
print('errs',errs);print('TUDO OK')
