# Modo gratuito (banco falso): cadastro com três planos, painel com convite e cadeado, 1 barbeiro, página pública sem pedido,
# início do teste de 10 dias pelo cartão e controle no painel do dono.
from ambiente import *
import re
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
def rota(r):
    return r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort())
MUDA="""(m)=>{for(const k of Object.keys(localStorage)){try{const s=JSON.parse(localStorage.getItem(k));if(s&&s.shops){if(m.mp!=null)s.mp=m.mp;s.shops.forEach(x=>Object.assign(x,m.loja||{}));if(m.um)s.shops.forEach(x=>x.config.barbers=x.config.barbers.slice(0,1));localStorage.setItem(k,JSON.stringify(s))}}catch(e){}}}"""
def sem_rolagem(p,onde):
    s=p.evaluate("document.documentElement.scrollWidth-innerWidth");assert s<=0,(onde,s)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True);c.route('**/*',rota);c.add_init_script(MOCK);c.add_init_script("try{sessionStorage.setItem('dreew-abertura','1')}catch(e){}");c.add_init_script('window._pediuAviso=1;window.open=()=>null')
    p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.on('dialog',lambda d:d.accept())
    # 1) cadastro: três planos, o do endereço já marcado
    p.goto(U+'/space/painel?plano=gratis#cadastro');p.wait_for_timeout(700);p.fill('#l-e','v@b.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_selector('#c-n')
    assert p.locator('input[name=plano]').count()==3 and p.locator('input[name=plano]:checked').get_attribute('value')=='gratis'
    t=p.inner_text('.plano-esc');assert '69,90' in t and '89,90' in t and '10 dias' in t and '15 dias' not in t,t
    p.screenshot(path=TMP+'/gratis-cadastro.png',full_page=True);sem_rolagem(p,'cadastro')
    p.fill('#c-n','Space');p.fill('#c-s','space');p.fill('#c-w','11978996199');p.click('button[type=submit]');p.wait_for_timeout(900)
    # 2) painel no Grátis
    p.evaluate(MUDA,{'mp':True,'um':True,'loja':{'status':'gratis','mensalidade':69.9,'preco_auto':True}});p.goto(U+'/space/painel#hoje');p.reload();p.wait_for_timeout(1500)
    assert 'Você está no Grátis' in p.inner_text('.gratis-b');assert p.locator('.banner-pag').count()==0
    assert p.locator('[data-a=manual]').count()>=1,'marcar à mão tem de continuar'
    p.screenshot(path=TMP+'/gratis-hoje.png');sem_rolagem(p,'hoje')
    p.evaluate("location.hash='resultados'");p.wait_for_timeout(400);assert p.locator('.trancado').count()==1 and p.locator('.kpis').count()==0
    p.screenshot(path=TMP+'/gratis-resultados.png')
    p.evaluate("location.hash='ajustes'");p.wait_for_timeout(500);t=p.inner_text('#conteudo')
    assert p.locator('.quadro').count()==3 and 'Seu plano hoje' in t and 'Mais ferramentas nos planos' in t
    nomes=[x.strip() for x in p.locator('section.painel h3').all_inner_texts()]
    assert 'Serviços e preços' in nomes and 'Horário da casa' in nomes and 'Clube de assinatura' not in nomes and 'Sinal no Pix' not in nomes,nomes
    p.screenshot(path=TMP+'/gratis-ajustes.png',full_page=True);sem_rolagem(p,'ajustes')
    p.evaluate("ACOES['ver-planos']()");p.wait_for_timeout(200);assert p.locator('dialog .quadro').count()==3;p.screenshot(path=TMP+'/gratis-planos.png');p.keyboard.press('Escape')
    # 3) segundo barbeiro abre os planos, não o cadastro
    p.evaluate("()=>{const d=document.createElement('div');ACOES['ed-bar']('')}");p.wait_for_timeout(200)
    p.fill('dialog input[name=name]','Outro');p.locator('dialog button[type=submit]').click();p.wait_for_timeout(300)
    assert p.locator('dialog .quadro').count()==3 and p.evaluate("C().barbers.length")==1
    # 4) testar 10 dias no Pro: guarda o plano e pede o cartão com a data da primeira cobrança
    p.locator('dialog [data-a=quer-plano][data-v=barbearia]').click();p.wait_for_timeout(600)
    t=p.inner_text('dialog');assert '10 dias grátis no Pro' in t and 'depois de 10 dias' in t and '89,90' in t and '69,90' not in t,t
    assert p.evaluate("C().plano_app")=='barbearia';p.screenshot(path=TMP+'/gratis-cartao.png')
    # 5) página pública: informa, não deixa pedir
    k=c.new_page();k.on('pageerror',lambda e:errs.append(str(e)));k.goto(U+'/space');k.wait_for_timeout(1300)
    t=k.inner_text('#app');assert 'ainda não recebe pedidos pelo app' in t and 'R$' in t;assert k.locator('.item,.hora,.hl-c,[data-a=rapido]').count()==0
    k.screenshot(path=TMP+'/gratis-publica.png',full_page=True);sem_rolagem(k,'pública')
    # 6) liberada: painel e página voltam ao normal
    p.evaluate(MUDA,{'loja':{'status':'ativo'}});p.goto(U+'/space/painel#hoje');p.reload();p.wait_for_timeout(1300);assert p.locator('.gratis-b,.trancado').count()==0
    k.reload();k.wait_for_timeout(1300);assert k.locator('.item').count()>0
    # 7) dono do app: Grátis não entra na mensalidade nem como vencida, e dá para liberar
    r=p.evaluate("""()=>{const h=hoje(),L=[{id:'1',name:'A',slug:'a',status:'gratis',vence:'2020-01-01',mensalidade:69.9},{id:'2',name:'B',slug:'b',status:'ativo',vence:soma(h,20),mensalidade:89.9}];
      Store.assins={lista:L.map(l=>({...l,valor:l.mensalidade})),por_mes:[]};return{caixa:caixaMes(),ctl:controleLojas(L),fora:foraTxt(L),f:L.filter(FILTRA_ADM.vencidas).length,g:L.filter(FILTRA_ADM.gratis).length}}""")
    assert '89,90' in r['caixa'] and '159' not in r['caixa'];assert 'Grátis' in r['ctl'] and 'Vencida' not in r['ctl'] and 'sem cobrança' in r['ctl'];assert r['f']==0 and r['g']==1 and '1 no Grátis' in r['fora']
    # 8) quadros também nas páginas do site
    for pag in ['/barbearias.html','/buscar.html#adicionar']:
        k.goto(U+pag);k.wait_for_timeout(700);q=k.locator('.quadro');assert q.count()==3,(pag,q.count());t=k.inner_text('.quadros');assert '69,90' in t and '89,90' in t
        assert '15 dias' not in k.content(),pag;assert [re.search('plano=(\\w+)',a.get_attribute('href')).group(1) for a in k.locator('a.quadro,.quadro a[href*="plano="]').all()]==['gratis','solo','barbearia'];sem_rolagem(k,pag)
    print('erros',errs);assert not errs;b.close();print('GRATIS OK')
