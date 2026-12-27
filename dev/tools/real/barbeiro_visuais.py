# Painel do barbeiro: anéis, blocos e botões redondos batem com os dados, e a loja vazia não mostra número inventado.
from ambiente import *
from playwright.sync_api import sync_playwright
MOCK=open('mock.js',encoding='utf-8').read();U='http://127.0.0.1:8765';errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    for w,h in((360,780),(1366,900)):
        c=b.new_context(viewport={'width':w,'height':h})
        c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
        c.add_init_script(MOCK);c.add_init_script("window._pediuAviso=1;for(const k of ['ban_push','ban_instalar','ban_app'])sessionStorage.setItem(k,'1')");p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+'/space/painel');p.wait_for_timeout(600)
        p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','dono@app.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(400)
        p.fill('#c-n','Space Barbearia');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(1200)
        def tela(r):
            p.evaluate('h=>location.hash=h',r);p.wait_for_timeout(450);assert p.evaluate('document.documentElement.scrollWidth-innerWidth')<=0,(w,r)
        an=lambda:p.locator('main .aneis .anel b').all_inner_texts()
        # loja vazia: nada de taxa sem dado
        tela('clientes');assert p.locator('.aneis').count()==0
        tela('resultados');assert p.locator('.aneis').count()==0 and p.locator('.heroi .colm').count()==0 and p.locator('.pn-horas').count()==0
        p.evaluate("Store.carregarExemplos()");p.wait_for_timeout(1500)
        tela('hoje');e=p.evaluate("()=>{const d=todos().filter(x=>x.d==hoje()),f=d.filter(x=>x.st=='concluido').length,t=d.filter(x=>['confirmado','concluido'].includes(x.st)).length,c=cheioDia(hoje(),'todos');return[t?pctV(f,t)+'%':'–',c.t?pctV(c.o,c.t)+'%':'–']}")
        assert an()[:2]==e,(an(),e)
        for a in('feito','fechar','copiar'):assert p.locator(f'main [data-a={a}]:visible').count()==1,(w,a)
        assert p.locator('main .heroi').count()+p.locator('main .ag-card').count()==1,'um bloco amarelo por tela'
        p.click('main [data-a=fechar]');p.wait_for_timeout(250);assert p.locator('#dlg[open]').count()==1;p.keyboard.press('Escape');p.wait_for_timeout(200)
        tela('clientes');e=p.evaluate("()=>{const l=clientesDados(),v=l.filter(c=>c.vis);return[pctV(v.filter(c=>c.vis>1).length,v.length)+'%',pctV(l.filter(c=>c.fut).length,l.length)+'%']}");assert an()[:2]==e,(an(),e)
        assert p.locator('#lista-cli .av-l').count()==p.locator('#lista-cli .cli-l').count()>0
        tela('resultados')
        for per,n in((7,7),(30,6),(90,6)):
            p.click(f'[data-a=per][data-v="{per}"]');p.wait_for_timeout(250)
            fat,som=p.evaluate("d=>{const i=soma(hoje(),1-d),l=todos().filter(x=>x.st=='concluido'&&x.d>=i&&x.d<=hoje());return[l.reduce((t,x)=>t+x.p,0),l.length]}",per)
            if fat:
                assert p.locator('.heroi .colm>div').count()==n
                v=sum(float(t.split('R$')[1].replace('\xa0','').replace('.','').replace(',','.')) for t in p.locator('.heroi .colm>div').evaluate_all("l=>l.map(e=>e.title)"));assert abs(v-fat)<.01,(per,v,fat)
                assert sum(int(t.split(' ')[1]) for t in p.locator('.pn-horas .colm>div').evaluate_all("l=>l.map(e=>e.title)"))==som
        tela('agenda');assert p.locator('.dia-res').count()==p.evaluate("cheioDia(U.ad,U.pb).t?1:0")
        c.close()
    b.close()
assert not errs,errs
print('BARBEIRO VISUAIS OK')
