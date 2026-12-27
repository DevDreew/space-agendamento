# Caixa de entrada do WhatsApp do app no /admin > Chamados (migração 023). Banco falso (mock.js), nada real.
# Confere: conversa aparece, resposta sai pela função admin-whatsapp, janela de 24 h fechada bloqueia,
# e o card do WhatsApp não tem link para o WhatsApp pessoal de ninguém.
from ambiente import *
import json, datetime as dt
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read();U='http://127.0.0.1:8765';errs=[]
agora=dt.datetime.now(dt.timezone.utc)
iso=lambda m:(agora-dt.timedelta(minutes=m)).isoformat()
CH=[
 {'id':'aaaaaaaa-0000-4000-8000-000000000001','criado_em':iso(40),'atualizado_em':iso(5),'papel':'visitante','shop_slug':None,'nome':'Carlos','contato':'5511912345678','assunto':'Boa tarde, quero saber do plano para minha barbearia','mensagem':'Boa tarde, quero saber do plano para minha barbearia','conversa':[],'origem':'whatsapp','status':'aberto','nota':None,'ultima_entrada':iso(5)},
 {'id':'aaaaaaaa-0000-4000-8000-000000000002','criado_em':iso(60*30),'atualizado_em':iso(60*30),'papel':'barbeiro','shop_slug':'space','nome':'Rafa','contato':'5511987654321','assunto':'Não achei onde muda o horário de almoço','mensagem':'Não achei onde muda o horário de almoço','conversa':[],'origem':'whatsapp','status':'aberto','nota':None,'ultima_entrada':iso(60*30)},
]
MS=[
 {'id':'m1','chamado_id':CH[0]['id'],'criado_em':iso(40),'direcao':'entrada','automatica':False,'texto':'Boa tarde, quero saber do plano para minha barbearia','status':'ok','erro':None},
 {'id':'m2','chamado_id':CH[0]['id'],'criado_em':iso(39),'direcao':'saida','automatica':True,'texto':'Olá! Aqui é a DreewSolution. Recebemos sua mensagem e vamos responder por aqui o quanto antes. Se for sobre um horário, fale direto com a sua barbearia pelo link de agendamento.','status':'lida','erro':None},
 {'id':'m3','chamado_id':CH[0]['id'],'criado_em':iso(5),'direcao':'entrada','automatica':False,'texto':'Somos 3 barbeiros. Qual plano serve?','status':'ok','erro':None},
 {'id':'m4','chamado_id':CH[1]['id'],'criado_em':iso(60*30),'direcao':'entrada','automatica':False,'texto':'Não achei onde muda o horário de almoço','status':'ok','erro':None},
]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    def ctx(w,h,mob=False):
        c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2 if mob else 1,is_mobile=mob,has_touch=mob)
        c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(U) else (r.fulfill(body='',content_type='application/javascript') if 'jsdelivr' in r.request.url else r.abort()))
        c.add_init_script(MOCK);return c
    for w,h,mob,nome in [(1366,900,False,'pc'),(390,844,True,'cel')]:
        c=ctx(w,h,mob);a=c.new_page();a.on('pageerror',lambda e:errs.append(str(e)))
        a.goto(U+'/admin');a.wait_for_timeout(500)
        a.evaluate("async()=>{await Store.sb.auth.signUp({email:'dono@teste.com',password:'senha1234'})}")
        a.evaluate("([ch,ms])=>{const s=JSON.parse(localStorage.getItem('__mockdb'));s.chamados=ch;s.chMsgs=ms;localStorage.setItem('__mockdb',JSON.stringify(s))}",[CH,MS])
        a.goto(U+'/admin');a.wait_for_timeout(1200)
        if mob:a.click('[data-a=adm-mais]')  # no celular, Chamados fica em Mais (o + ocupou o centro da barra)
        a.click('[data-a=adm-aba][data-v=chamados]');a.wait_for_timeout(700)
        t=a.inner_text('main')
        assert 'WhatsApp do app' in t and 'Somos 3 barbeiros' in t and 'Resposta automática' in t,t[:600]
        assert a.locator('.ch-zap').count()==2
        # card com a janela aberta tem caixa de resposta; o fechado não
        z1=a.locator('.ch-zap').filter(has_text='Carlos');z2=a.locator('.ch-zap').filter(has_text='Rafa')
        assert z1.locator('textarea[id^=chr-]').count()==1 and z2.locator('textarea[id^=chr-]').count()==0
        assert 'Passaram 24 h' in z2.inner_text()
        # nenhum link para abrir WhatsApp pessoal nos cards do WhatsApp do app
        assert a.locator('.ch-zap a[href*="wa.me"],.ch-zap a[href*="api.whatsapp.com"],.ch-zap a[href^="whatsapp:"],.ch-zap a[href^="intent:"]').count()==0
        a.screenshot(path=TMP+f'/chzap-{nome}-antes.png',full_page=True)
        # responde
        a.fill('#chr-'+CH[0]['id'],'Oi, Carlos! Para 3 barbeiros o certo é o Plano Barbearia, R$ 89,90 por mês. Quer que eu te mande o link do cadastro?')
        a.click(f'[data-a=adm-ch-responder][data-v="{CH[0]["id"]}"]');a.wait_for_timeout(900)
        env=a.evaluate("window.__adminZap||[]")
        assert len(env)==1 and env[0]['chamado_id']==CH[0]['id'] and 'Plano Barbearia' in env[0]['texto'],env
        z1=a.locator('.ch-zap').filter(has_text='Carlos')
        assert 'Quer que eu te mande o link' in z1.inner_text() and 'Em andamento' in z1.inner_text()
        assert a.input_value('#chr-'+CH[0]['id'])==''
        a.locator('.ch-zap').filter(has_text='Carlos').scroll_into_view_if_needed()
        a.screenshot(path=TMP+f'/chzap-{nome}-depois.png',full_page=True)
        c.close()
    b.close()
assert not errs,errs
print('CHAMADOS ZAP OK')
