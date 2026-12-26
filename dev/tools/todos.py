# Roda todos os testes do app em paralelo e mostra o resumo.
#   python dev/tools/todos.py                  tudo, 3 por vez
#   python dev/tools/todos.py xss.py plano.py  só esses
#   python dev/tools/todos.py -n 2             2 por vez (computador mais fraco)
import concurrent.futures as cf,os,pathlib,subprocess,sys,tempfile,time,urllib.request
AQUI=pathlib.Path(__file__).resolve().parent;REAL=AQUI/'real'
LOG=pathlib.Path(tempfile.gettempdir())/'dreew-testes'/'log';LOG.mkdir(parents=True,exist_ok=True)
FORA={'serve.py','ambiente.py','tiles.py'};AMB=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8')
def um(n):
    t=time.time();limite=900 if n=='auditoria.py' else 240
    p=subprocess.Popen([sys.executable,n],cwd=AQUI if n=='test.py' else REAL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',env=AMB,start_new_session=os.name!='nt')
    try:o=p.communicate(timeout=limite)[0];rc=p.returncode
    except subprocess.TimeoutExpired:
        # fecha também o navegador que o roteiro abriu; sem isso o Windows fica esperando para sempre
        if os.name=='nt':subprocess.run(['taskkill','/F','/T','/PID',str(p.pid)],capture_output=True)
        else:os.killpg(p.pid,9)
        rc,o='tempo',(p.communicate()[0] or '')+f'\npassou de {limite}s'
    (LOG/(n+'.log')).write_text(o,encoding='utf-8');u=[l for l in o.splitlines() if l.strip()]
    print(f"{'ok   ' if rc==0 else 'FALHA'} {n:22}{time.time()-t:5.0f}s  {(u or [''])[-1][:140]}",flush=True);return n,rc
a=sys.argv[1:];n=3
if '-n' in a:i=a.index('-n');n=int(a[i+1]);del a[i:i+2]
testes=a or ['test.py']+sorted((p.name for p in REAL.glob('*.py') if p.name not in FORA),key=lambda x:x!='auditoria.py')
srv=None
try:urllib.request.urlopen('http://127.0.0.1:8765/qr.js',timeout=3)
except Exception:srv=subprocess.Popen([sys.executable,'serve.py'],cwd=REAL);time.sleep(1)
try:
    with cf.ThreadPoolExecutor(n) as ex:res=list(ex.map(um,testes))
finally:
    if srv:srv.kill()
f=[x for x,rc in res if rc!=0]
print(f'\n{len(res)-len(f)} de {len(res)} passaram.','Falharam: '+', '.join(f) if f else 'TUDO OK','\nRegistros em',LOG);sys.exit(bool(f))
