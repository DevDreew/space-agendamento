import re,json,pathlib,sys,subprocess,shutil,tempfile
# Junta dev/src/js/*.js e dev/src/css/*.css na ordem do número do arquivo e gera o app.
SUPA='--real' in sys.argv
def junta(tipo):
    a=sorted((b/'src'/tipo).glob('*.'+tipo))
    if not a:sys.exit(f'Nenhum arquivo em dev/src/{tipo}')
    return ''.join(f.read_text(encoding='utf-8') for f in a)
GA="<script>(function(){var p=location.pathname,h=location.hostname;if(/painel|admin/.test(p)||!/dreewsolution\\.(com\\.br|vercel\\.app)$/.test(h))return;var s=document.createElement(\"script\");s.async=1;s.src=\"https://www.googletagmanager.com/gtag/js?id=G-NZRKWW8KV1\";document.head.appendChild(s);window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};gtag(\"js\",new Date());gtag(\"config\",\"G-NZRKWW8KV1\")})();</script>"
b=pathlib.Path(__file__).resolve().parent
SAIDA=b/'deploy' if (b/'deploy').is_dir() else b.parent
names="refresh-cw life-buoy send bot inbox message-circle-question mail share-2 share eye-off scissors qr-code printer shopping-bag circle-check calendar-days clock users check x message-circle chevron-left chevron-right plus trending-up trending-down settings chart-column ban map-pin search trash-2 pencil lock hourglass user-x arrow-right repeat store bell wallet triangle-alert lightbulb activity crown user-check eye star badge-check minus circle house log-out external-link copy calendar-clock moon check-check circle-alert play menu".split()
ic={}
for n in names:
    s=(b/f'tools/node_modules/lucide-static/icons/{n}.svg').read_text(encoding='utf-8')
    ic[n]=re.sub(r'\s+',' ',re.search(r'<svg[^>]*>(.*)</svg>',s,re.S).group(1)).strip()
# Logos de marca (Simple Icons, CC0), em uma cor só (dourado do app): marca-whatsapp, marca-instagram, marca-facebook
for n in ['whatsapp','instagram','facebook']:
    sv=(b/f'tools/node_modules/simple-icons/icons/{n}.svg').read_text(encoding='utf-8')
    ic['marca-'+n]='<path fill="currentColor" stroke="none" d="'+re.search(r' d="([^"]+)"',sv).group(1)+'"/>'
import time
VER=time.strftime('%Y%m%d%H%M%S')
js=junta('js').replace('__VERSAO__',VER)
try:
    # Converte para JavaScript que celulares e navegadores mais antigos entendem (Android 7+, iPhone iOS 11+).
    r=subprocess.run([shutil.which('npx') or 'npx','-y','esbuild@0.24.0','--target=es2017','--loader=js','--log-level=error'],input=js,capture_output=True,text=True,encoding='utf-8',timeout=120,cwd=tempfile.gettempdir())
    erro='' if r.returncode==0 and len(r.stdout)>len(js)*0.6 else (r.stderr or 'saída incompleta')[:300]
    if not erro: js=r.stdout
except Exception as e: erro=str(e)
if erro:
    # Sem a conversão o app quebra em celulares antigos: nunca gerar a versão de publicar assim.
    if SUPA: sys.exit('esbuild falhou, nada foi gerado: '+erro)
    print('esbuild falhou, usando o original (só para teste):',erro)
html=f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0b0b0c">
<title>DreewSolution · Agendamento online</title>
<meta name="description" content="Agende seu corte e barba pelo celular, sem cadastro.">
<meta property="og:type" content="website"><meta property="og:site_name" content="DreewSolution"><meta property="og:description" content="Escolha o serviço, veja o próximo horário livre e marque pelo celular, sem cadastro."><meta property="og:image" content="https://www.dreewsolution.com.br/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="pt_BR"><meta name="twitter:card" content="summary_large_image">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" href="/favicon.ico?v=2" sizes="48x48"><link rel="icon" href="/favicon-96.png?v=2" type="image/png" sizes="96x96">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=2">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="DreewSolution">
<link rel="preload" href="/letra-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/letreiro.woff2" as="font" type="font/woff2" crossorigin>
<style>{junta('css')}</style>'''+(GA if SUPA else '')+f'''</head>
<body>@@SPLASH@@<a class="pula" href="#conteudo">Pular para o conteúdo</a><div id="app"></div><dialog id="dlg"></dialog><div id="toast" role="status" aria-live="polite"></div><div id="tip" role="tooltip" aria-hidden="true"></div>
''' + ('<script>window.supabase||document.write("<script src=/lib/supabase-2.45.4.js><\\/script>")</script>\n' if SUPA else '') + f'''<script>const ICONS={json.dumps(ic,ensure_ascii=False)};
{js}</script></body></html>
'''
import re as _re
SPL=(b/'src/splash.html').read_text(encoding='utf-8');SPC=(b/'src/splash.css').read_text(encoding='utf-8')
html=html.replace('@@SPLASH@@',SPL).replace('</style>',SPC+'</style>',1)
# a mesma abertura na página inicial (buscar.html), entre os marcadores
_bp=SAIDA/'buscar.html'
if _bp.exists():
    _t=_bp.read_text(encoding='utf-8')
    _bloco='<!--abertura-->'+SPL+'<style>'+SPC+'</style><script>'+(b/'src/splash.js').read_text(encoding='utf-8')+'</script><!--/abertura-->'
    if '<!--abertura-->' in _t:_t=_re.sub(r'<!--abertura-->.*?<!--/abertura-->',lambda m:_bloco,_t,flags=_re.S)
    else:_t=_t.replace('<body>','<body>'+_bloco,1) if '<body>' in _t else _re.sub(r'(<body[^>]*>)',lambda m:m.group(1)+_bloco,_t,count=1)
    if SUPA:_t=_re.sub(r'(<meta name="versao" content=")\d*',lambda m:m.group(1)+VER,_t,count=1)
    _bp.write_text(_t,encoding='utf-8')
(b/('index-real.html' if SUPA else 'index.html')).write_text(html,encoding='utf-8')
if SUPA:
    (SAIDA/'versao.txt').write_text(VER);(SAIDA/'index.html').write_text(html,encoding='utf-8')
print(len(html))
