# Recusa e cancelamento: a mensagem pronta (que o barbeiro manda do WhatsApp dele) leva o link
# para o cliente marcar de novo já com o mesmo barbeiro: o link do barbeiro que já existe (/<barbearia>/<barbeiro>).
# O link abre o agendamento com o barbeiro marcado; barbeiro que não existe vira "Qualquer um".
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[];falhas=[]
def ok(c,m):
    if not c:falhas.append(m)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844})
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else r.abort())
    c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1;window.open=()=>null')
    def pg(u):
        p=c.new_page();p.on('pageerror',lambda e:errs.append(u+': '+str(e)));p.goto(U+u);p.wait_for_timeout(700);return p
    p=pg('/modelo/painel')
    p.click('[data-a=acesso][data-v=cadastro]');p.fill('#l-e','dono@modelo.com');p.fill('#l-s','senha1234');p.click('button[type=submit]');p.wait_for_timeout(400)
    p.fill('#c-n','Barbearia Modelo');p.fill('#c-s','modelo');p.fill('#c-w','11955550000');p.click('button[type=submit]');p.wait_for_timeout(900)
    bs=p.evaluate("C().barbers.map(b=>[b.id,b.name])");bar,nome=bs[-1]
    dia=p.evaluate("soma(hoje(),1)")
    r=p.evaluate(f"(async()=>(await supabase.createClient().rpc('pedir_horario',{{p_slug:'modelo',p_barber:'{bar}',p_day:'{dia}',p_start:600,p_svc:'corte',p_name:'Lucas Prado',p_phone:'11966661111'}})).error)()");assert not r,r
    p.evaluate("location.hash='hoje'");p.reload();p.wait_for_timeout(900)
    p.locator('.pedido:has-text("Lucas Prado") [data-a=recusar]').click();p.wait_for_timeout(600)
    msg=p.locator('dialog textarea, .modal textarea, textarea[readonly]').first.input_value()
    link=f'{U}/modelo/{nome.lower()}'
    ok(link in msg,'recusa sem link do barbeiro: '+msg)
    ok(f'com {nome}' in msg and msg.startswith('Oi, Lucas!'),'recusa sem nome do barbeiro ou do cliente: '+msg)
    href=p.locator('a:has-text("Abrir WhatsApp")').first.get_attribute('href') or ''
    ok('modelo%2F'+nome.lower() in href or 'modelo/'+nome.lower() in href,'botão Abrir WhatsApp sem o link: '+href[:200])
    p.evaluate("document.querySelectorAll('textarea[readonly]').forEach(e=>e.style.height=e.scrollHeight+4+'px')");p.screenshot(path='/tmp/claude-0/s/501507988866/scratchpad/reagendar-recusa.png')
    # cliente abre o link: barbeiro já vem marcado
    k=pg(f'/modelo/{nome.lower()}')
    k.locator('.item').first.click();k.click('[data-a=svc-ok]');k.wait_for_timeout(500)
    ok(k.locator(f'[data-a=barber][data-v="{bar}"][aria-pressed=true]').count()==1,'link não marcou o barbeiro')
    ok('barbearia modelo' in k.inner_text('body').lower() and 'buscar' not in k.url,'link não abriu a barbearia certa '+k.url+' '+k.inner_text('body')[:150].replace(chr(10),' | '))
    k.wait_for_timeout(2500);k.screenshot(path='/tmp/claude-0/s/501507988866/scratchpad/reagendar-link.png')
    # barbeiro que não existe: Qualquer um
    k2=pg('/modelo/naoexiste')
    k2.locator('.item').first.click();k2.click('[data-a=svc-ok]');k2.wait_for_timeout(500)
    ok(k2.locator('[data-a=barber][data-v=any][aria-pressed=true]').count()==1,'barbeiro inexistente não voltou para Qualquer um')
    b.close()
for f in falhas+errs:print(' -',f)
assert not falhas and not errs
print('REAGENDAR OK')
