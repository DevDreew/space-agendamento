import re,json,pathlib,sys,subprocess
SUPA='--real' in sys.argv
GA="<script>(function(){var p=location.pathname,h=location.hostname;if(/painel|admin/.test(p)||!/dreewsolution\\.(com\\.br|vercel\\.app)$/.test(h))return;var s=document.createElement(\"script\");s.async=1;s.src=\"https://www.googletagmanager.com/gtag/js?id=G-NZRKWW8KV1\";document.head.appendChild(s);window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};gtag(\"js\",new Date());gtag(\"config\",\"G-NZRKWW8KV1\")})();</script>"
b=pathlib.Path(__file__).resolve().parent
SAIDA=b/'deploy' if (b/'deploy').is_dir() else b.parent
names="refresh-cw life-buoy send bot inbox message-circle-question mail share-2 share eye-off scissors qr-code printer shopping-bag circle-check calendar-days clock users check x message-circle chevron-left chevron-right plus trending-up trending-down settings chart-column ban map-pin search trash-2 pencil lock hourglass user-x arrow-right repeat store bell wallet triangle-alert lightbulb activity crown user-check eye star badge-check minus circle house log-out external-link copy calendar-clock moon check-check circle-alert".split()
ic={}
for n in names:
    s=(b/f'tools/node_modules/lucide-static/icons/{n}.svg').read_text()
    ic[n]=re.sub(r'\s+',' ',re.search(r'<svg[^>]*>(.*)</svg>',s,re.S).group(1)).strip()
# Logos de marca (Simple Icons, CC0), em uma cor só (dourado do app): marca-whatsapp, marca-instagram, marca-facebook
for n in ['whatsapp','instagram','facebook']:
    sv=(b/f'tools/node_modules/simple-icons/icons/{n}.svg').read_text()
    ic['marca-'+n]='<path fill="currentColor" stroke="none" d="'+re.search(r' d="([^"]+)"',sv).group(1)+'"/>'
import time
VER=time.strftime('%Y%m%d%H%M%S')
js=(b/'src/app.js').read_text().replace('__VERSAO__',VER)
try:
    # Converte para JavaScript que celulares e navegadores mais antigos entendem (Android 7+, iPhone iOS 11+).
    r=subprocess.run(['npx','-y','esbuild@0.24.0','--target=es2017','--loader=js','--log-level=error'],input=js,capture_output=True,text=True,timeout=120,cwd='/tmp')
    if r.returncode==0 and len(r.stdout)>len(js)*0.6: js=r.stdout
    else: print('esbuild falhou, usando o original:',r.stderr[:300])
except Exception as e: print('esbuild indisponivel:',e)
html=f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0b0b0c">
<title>DreewSolution · Agendamento online</title>
<meta name="description" content="Agende seu corte e barba pelo celular, sem cadastro.">
<meta property="og:type" content="website"><meta property="og:site_name" content="DreewSolution"><meta property="og:description" content="Escolha o serviço, veja o próximo horário livre e marque pelo celular, sem cadastro."><meta property="og:image" content="https://dreewsolution.vercel.app/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="pt_BR"><meta name="twitter:card" content="summary_large_image">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" href="/icon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="DreewSolution">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800;900&family=Figtree:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>{(b/'src/app.css').read_text()}</style>'''+(GA if SUPA else '')+f'''</head>
<body>@@SPLASH@@<div id="app"></div><dialog id="dlg"></dialog><div id="toast" role="status" aria-live="polite"></div><div id="tip" role="tooltip" aria-hidden="true"></div>
''' + ('<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.45.4/dist/umd/supabase.js"></script>\n' if SUPA else '') + f'''<script>const ICONS={json.dumps(ic,ensure_ascii=False)};
{js}</script></body></html>
'''
import re as _re
SPL=(b/'src/splash.html').read_text();SPC=(b/'src/splash.css').read_text()
html=html.replace('@@SPLASH@@',SPL).replace('</style></head>',SPC+'</style></head>',1)
# a mesma abertura na página inicial (buscar.html), entre os marcadores
_bp=SAIDA/'buscar.html'
if _bp.exists():
    _t=_bp.read_text()
    _bloco='<!--abertura-->'+SPL+'<style>'+SPC+'</style><script>'+(b/'src/splash.js').read_text()+'</script><!--/abertura-->'
    if '<!--abertura-->' in _t:_t=_re.sub(r'<!--abertura-->.*?<!--/abertura-->',lambda m:_bloco,_t,flags=_re.S)
    else:_t=_t.replace('<body>','<body>'+_bloco,1) if '<body>' in _t else _re.sub(r'(<body[^>]*>)',lambda m:m.group(1)+_bloco,_t,count=1)
    _bp.write_text(_t)
(b/('index-real.html' if SUPA else 'index.html')).write_text(html)
if SUPA:
    (SAIDA/'versao.txt').write_text(VER);(SAIDA/'index.html').write_text(html)
print(len(html))
