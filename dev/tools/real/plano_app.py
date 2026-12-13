# Plano do app: Solo (1 barbeiro) ou Barbearia (até 4).
# 1) página inicial: os cartões dos planos levam ao cadastro com o plano escolhido;
# 2) cadastro no Solo: nasce com 1 barbeiro e não deixa adicionar outro; mostra o botão de mudar para o Barbearia;
# 3) mudar para o Barbearia libera "Adicionar barbeiro"; 4) cadastro sem escolha continua no Barbearia.
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[];falhas=[]
S='/tmp/claude-0/s/501507988866/scratchpad/'
def ok(c,m):
    if not c:falhas.append(m)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def ctx():
        c=b.new_context(viewport={'width':390,'height':844});c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else r.abort())
        # no banco falso a 1a conta vira dona do app: aqui a dona é outra conta
        c.add_init_script("if(!localStorage.getItem('__mockdb'))localStorage.setItem('__mockdb',JSON.stringify({shops:[],bookings:[],subscribers:[],vendas:[],users:{},cur:null,adminId:'outra-conta'}))")
        c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1;window.open=()=>null');return c
    def pg(c,u):
        p=c.new_page();p.on('pageerror',lambda e:errs.append(u+': '+str(e)));p.on('dialog',lambda d:d.accept());p.goto(U+u);p.wait_for_timeout(900);return p
    c=ctx()
    # 1 página inicial
    h=pg(c,'/buscar.html#adicionar');h.wait_for_timeout(2500)
    ok(h.locator('a.plano[href="/painel?plano=solo#cadastro"]').count()==1,'cartão Solo sem link de escolha')
    ok(h.locator('a.plano[href="/painel?plano=barbearia#cadastro"]').count()==1,'cartão Barbearia sem link de escolha')
    h.locator('a.plano.dest').scroll_into_view_if_needed();h.wait_for_timeout(300);h.locator('.add .pl').screenshot(path=S+'plano-inicial.png')
    # 2 cadastro no Solo
    p=pg(c,'/painel?plano=solo#cadastro')
    if p.locator('#l-e').count()==0:p.click('[data-a=acesso][data-v=cadastro]')
    p.fill('#l-e','dono@solo.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(500)
    ok(p.locator('input[name=plano][value=solo]').is_checked(),'cadastro não veio com o Solo marcado')
    p.fill('#c-n','Barbearia Solo');p.fill('#c-s','solo1');p.fill('#c-w','11955551111')
    p.wait_for_timeout(1500);p.locator('.plano-esc').scroll_into_view_if_needed();p.screenshot(path=S+'plano-cadastro.png')
    p.click('form[data-f=criar] button[type=submit]');p.wait_for_timeout(1500)
    ok(p.evaluate("C().barbers.length")==1 and p.evaluate("C().plano_app")=='solo','Solo não nasceu com 1 barbeiro: '+str(p.evaluate("[C().barbers.length,C().plano_app]")))
    p.evaluate("location.hash='ajustes'");p.wait_for_timeout(800)
    ok(p.locator('.plano-limite').count()==1,'Solo sem o aviso de limite')
    ok(p.locator('[data-a=ed-bar][data-v=""]').count()==0,'Solo ainda mostra Adicionar barbeiro')
    p.locator('.plano-limite').scroll_into_view_if_needed();p.wait_for_timeout(300);p.screenshot(path=S+'plano-solo-ajustes.png')
    # 3 muda para o Barbearia
    p.click('.plano-limite [data-a=plano-app]');p.wait_for_timeout(900)
    ok(p.evaluate("C().plano_app")=='barbearia','não mudou para o Barbearia')
    ok(p.locator('[data-a=ed-bar][data-v=""]').count()==1,'Barbearia sem Adicionar barbeiro')
    ok(p.locator('[data-a=plano-app][data-v=solo]').count()==1,'Barbearia com 1 barbeiro sem a volta para o Solo')
    p.locator('[data-a=ed-bar][data-v=""]').scroll_into_view_if_needed();p.wait_for_timeout(300);p.screenshot(path=S+'plano-barbearia-ajustes.png')
    # 4 cadastro sem escolha: Barbearia com os 3 barbeiros de exemplo
    c2=ctx();q=pg(c2,'/modelo/painel')
    q.click('[data-a=acesso][data-v=cadastro]');q.fill('#l-e','dono@modelo.com');q.fill('#l-s','senha1234');q.click('button[type=submit]');q.wait_for_timeout(500)
    ok(q.locator('input[name=plano][value=barbearia]').is_checked(),'cadastro sem escolha não veio no Barbearia')
    q.fill('#c-n','Barbearia Modelo');q.fill('#c-s','modelo');q.fill('#c-w','11955550000');q.click('form[data-f=criar] button[type=submit]');q.wait_for_timeout(1200)
    ok(q.evaluate("C().barbers.length")==3 and q.evaluate("C().plano_app")=='barbearia','Barbearia sem os 3 barbeiros')
    b.close()
for f in falhas+errs:print(' -',f)
assert not falhas and not errs
print('PLANO_APP OK')
