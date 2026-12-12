# Link de barbearia que não existe: mostra o aviso e uma saída clara para a página inicial (/buscar).
# Nunca abre outra barbearia e não mostra o mapa aqui. Sem rolagem para o lado (aqui e no login do barbeiro).
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[];falhas=[]
def rota(r):
    return r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort())
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for w,h in [(390,844),(1280,800)]:
        c=b.new_context(viewport={'width':w,'height':h});c.route('**/*',rota);c.add_init_script(MOCK)
        p=c.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+'/barbearia-que-nao-existe');p.wait_for_timeout(2200)
        txt=p.inner_text('main')
        if 'não encontrada' not in txt.lower():falhas.append(f'{w}: sem o aviso de não encontrada')
        a=p.locator('main a[href="/buscar"]')
        if a.count()!=1:falhas.append(f'{w}: sem botão para procurar barbearias')
        else:
            bb=a.bounding_box()
            if bb['height']<44:falhas.append(f'{w}: botão baixo demais ({bb["height"]:.0f}px)')
            if not a.inner_text().strip():falhas.append(f'{w}: botão sem texto')
        if p.locator('.leaflet-container,#mapa').count():falhas.append(f'{w}: mapa apareceu no link de barbearia')
        p.screenshot(path=f'/tmp/claude-0/s/501507988866/scratchpad/semloja-{w}.png')
        if p.evaluate('document.documentElement.scrollWidth-innerWidth')>0:falhas.append(f'{w}: rolagem para o lado no link inexistente')
        p.goto(U+'/space/painel');p.wait_for_timeout(2200)
        if p.evaluate('document.documentElement.scrollWidth-innerWidth')>0:falhas.append(f'{w}: rolagem para o lado no login do barbeiro')
        c.close()
    b.close()
if errs:falhas.append(f'erros: {errs[:2]}')
assert not falhas,falhas
print('SEM LOJA OK')
