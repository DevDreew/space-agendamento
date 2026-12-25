# Lista de horários do cliente sem horários "quase repetidos" (15:20 e 15:23, 16:00 e 16:03...).
# Regra: a grade do barbeiro + o encaixe logo depois de cada atendimento + o primeiro horário possível de hoje.
# Dois horários oferecidos nunca ficam a menos de 10 minutos um do outro, a não ser que um deles seja encaixe.
# Os atalhos "Horários livres" do início mostram os mesmos primeiros horários da tela de horários.
from ambiente import *
import datetime as dt
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
AGORA=dt.datetime.combine(dt.date.today(),dt.time(14,33))   # relógio fixo: 14:33
HOJE=AGORA.date().isoformat()
def rota(r):
    return r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort())
hm=lambda m:f'{m//60:02d}:{m%60:02d}'
falhas=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844});c.route('**/*',rota);c.add_init_script(MOCK);c.add_init_script('window._pediuAviso=1')
    def pg(u):
        p=c.new_page();p.clock.set_fixed_time(AGORA);p.on('pageerror',lambda e:errs.append(str(e)));p.goto(U+u);p.wait_for_timeout(1300);return p
    q=pg('/space/painel');q.click('[data-a=acesso][data-v=cadastro]');q.fill('#l-e','h@b.com');q.fill('#l-s','senha1234');q.click('button[type=submit]');q.wait_for_timeout(600)
    q.fill('#c-n','Space Barbearia');q.fill('#c-s','space');q.fill('#c-w','11 91234-5678');q.click('button[type=submit]');q.wait_for_timeout(1000)
    # todos os dias 8h-22h, grade de 20 min, sem almoço
    q.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('__mockdb'));const sh=s.shops[0];for(const k of [0,1,2,3,4,5,6])sh.config.hours[k]=[480,1320];sh.config.lunch=null;sh.config.step=20;localStorage.setItem('__mockdb',JSON.stringify(s))})()")
    q.reload();q.wait_for_timeout(1300)
    bs=q.evaluate("ativos().map(b=>b.id)");B=bs[0]
    # encaixe do barbeiro às 16:17 (barba 40 min, termina 16:57), em todos os barbeiros para o "Qualquer um" também ter encaixe
    for x in bs:
        r=q.evaluate(f"Store.sb.rpc('pedir_horario',{{p_slug:'space',p_barber:'{x}',p_day:'{HOJE}',p_start:{16*60+17},p_svc:'barba',p_name:'Encaixe {x}',p_phone:'1196666{bs.index(x):04d}',p_note:''}}).then(x=>x.error&&x.error.message)")
        assert not r,r
    q.close()
    k=pg('/space')
    for quem in ['any',B]:
        L=k.evaluate(f"horariosServico(hoje(),40,'{quem}')")
        fins=set(k.evaluate(f"todos().filter(x=>x.d==hoje()&&ATIVOS.includes(x.st)).map(x=>x.s+x.dur)"))
        perto=[(hm(a),hm(b)) for a,b in zip(L,L[1:]) if b-a<10 and not (a in fins or b in fins)]
        print(quem,'horários:',' '.join(hm(t) for t in L[:14]),'...')
        if perto:falhas.append(f'{quem}: horários quase repetidos {perto[:5]}')
        if 16*60+57 not in L:falhas.append(f'{quem}: perdeu o encaixe das 16:57')
        if not L or L[0]>14*60+45:falhas.append(f'{quem}: primeiro horário de hoje devia ser até 14:45, veio {hm(L[0]) if L else None}')
    # atalhos do início = primeiros horários da lista
    chips=k.evaluate("proximosLivres(3).filter(o=>o.k==hoje()).map(o=>o.s)")
    L=k.evaluate(f"horariosServico(hoje(),C().step,'any')")
    print('atalhos:',[hm(t) for t in chips],'| lista:',[hm(t) for t in L[:3]])
    if chips!=L[:len(chips)]:falhas.append(f'atalhos {[hm(t) for t in chips]} diferentes da lista {[hm(t) for t in L[:3]]}')
    b.close()
if errs:falhas.append(f'erros na página: {errs[:2]}')
assert not falhas,falhas
print('HORARIOS UNICOS OK')
