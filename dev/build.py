import re,json,pathlib,sys,subprocess
SUPA='--real' in sys.argv
b=pathlib.Path(__file__).resolve().parent
SAIDA=b/'deploy' if (b/'deploy').is_dir() else b.parent
names="mail eye-off scissors qr-code printer shopping-bag circle-check calendar-days clock users check x message-circle chevron-left chevron-right plus trending-up trending-down settings chart-column ban map-pin search trash-2 pencil lock hourglass user-x arrow-right repeat store bell wallet triangle-alert lightbulb activity crown user-check eye star badge-check minus circle house log-out external-link copy".split()
ic={}
for n in names:
    s=(b/f'tools/node_modules/lucide-static/icons/{n}.svg').read_text()
    ic[n]=re.sub(r'\s+',' ',re.search(r'<svg[^>]*>(.*)</svg>',s,re.S).group(1)).strip()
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
<style>{(b/'src/app.css').read_text()}</style></head>
<body><div id="splash" aria-hidden="true"><div class="sp-in"><img src="/logo.svg" width="72" height="72" alt=""><b>DreewSolution</b><i></i></div></div><div id="app"></div><dialog id="dlg"></dialog><div id="toast" role="status" aria-live="polite"></div><div id="tip" role="tooltip" aria-hidden="true"></div>
''' + ('<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.45.4/dist/umd/supabase.js"></script>\n' if SUPA else '') + f'''<script>const ICONS={json.dumps(ic,ensure_ascii=False)};
{js}</script></body></html>
'''
(b/('index-real.html' if SUPA else 'index.html')).write_text(html)
if SUPA:
    (SAIDA/'versao.txt').write_text(VER);(SAIDA/'index.html').write_text(html)
print(len(html))
