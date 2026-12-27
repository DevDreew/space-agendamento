// ===== Central de ajuda (IA) e portal de chamados do dono =====
// IA (função `ajuda`) só responde sobre o app e abre chamado; não acessa conta nem dados. Chamados: tabela `chamados` (migração 019).
const AJD={aberto:false,ia:null,modo:'chat',ocupado:false,msgs:[],enviado:'',erro:''};
try{const v=JSON.parse(sessionStorage.getItem('ajd-msgs')||'[]');if(Array.isArray(v))AJD.msgs=v.slice(-20)}catch(e){}
const ajdSalva=()=>{try{sessionStorage.setItem('ajd-msgs',JSON.stringify(AJD.msgs.slice(-20)))}catch(e){}};
const ajdPapel=()=>PAINEL&&!ADMIN?'barbeiro':SLUG?'cliente':'visitante';
const ajdCtx=()=>({papel:ajdPapel(),slug:SLUG||null,pagina:(location.hash||'').replace('#','')||(PAINEL?'painel':'inicio')});
const ajdTexto=t=>esc(t).replace(/https:\/\/[^\s<]+/g,u=>`<a href="${u}" target="_blank" rel="noopener">${u}</a>`).replace(/\*\*([^*]+)\*\*/g,'<b>$1</b>').replace(/\n/g,'<br>');
const ajdSugestoes=()=>ajdPapel()=='barbeiro'?['Não chegou o WhatsApp do pedido','Como instalar o app no celular','Como divulgar meu link']:['Como marcar um horário','Como cancelar meu horário','Não recebi a confirmação'];
async function ajdChama(body){const r=await Store.sb.functions.invoke('ajuda',{body:{...body,contexto:ajdCtx()}});if(r.error){let d=null;try{d=await r.error.context.json()}catch(e){}return d||{ok:false,erro:'falha'}}return r.data||{ok:false}}
function ajdHtml(){
 const form=AJD.modo=='form'||AJD.ia===false;
 const topo=`<header class="ajd-topo"><img src="/logo.svg" width="30" height="30" alt=""><div><b>Ajuda DreewSolution</b><small>${form?'Fale com a equipe':'Assistente com IA · responde na hora'}</small></div><button class="x" type="button" data-a="ajd-fecha" aria-label="Fechar ajuda">${I('x')}</button></header>`;
 if(AJD.enviado)return`${topo}<div class="ajd-corpo ajd-ok"><p class="push-ok">${I('check')}Chamado <b>${esc(AJD.enviado)}</b> aberto.</p><p class="q">A equipe DreewSolution vai analisar e responder pelo contato que você informou.</p><div class="acoes"><button class="btn peq" type="button" data-a="ajd-volta">Voltar para a ajuda</button></div></div>`;
 if(form)return`${topo}<form class="ajd-corpo" data-f="ajdchamado">${AJD.ia===false?'<p class="q">Deixe sua mensagem. A equipe DreewSolution responde pelo contato que você informar.</p>':'<p class="q">Conte o que aconteceu. O chamado vai direto para a equipe DreewSolution.</p>'}
  <div class="campo"><label for="ajd-n">Seu nome</label><input id="ajd-n" name="nome" autocomplete="name" maxlength="80" required></div>
  <div class="campo"><label for="ajd-c">WhatsApp ou e-mail para resposta</label><input id="ajd-c" name="contato" autocomplete="email" maxlength="120" required placeholder="(11) 90000-0000 ou nome@email.com"></div>
  <div class="campo"><label for="ajd-m">Mensagem</label><textarea id="ajd-m" name="mensagem" rows="4" maxlength="2000" required></textarea></div>
  ${AJD.erro?`<p class="aviso erro">${esc(AJD.erro)}</p>`:''}
  <div class="acoes"><button class="btn" type="submit"${AJD.ocupado?' disabled':''}>${I('send')}${AJD.ocupado?'Enviando…':'Enviar chamado'}</button>${AJD.ia?'<button class="btn sec" type="button" data-a="ajd-volta">Voltar</button>':''}</div></form>`;
 const lista=[{role:'assistant',content:`Olá! Sou a assistente do DreewSolution. Posso te ensinar a usar o app${ajdPapel()=='barbeiro'?', receber pedidos no WhatsApp, instalar o app e divulgar seu link':', marcar, cancelar e acompanhar seu horário'}. Se eu não resolver, abro um chamado para a equipe.`},...AJD.msgs];
 return`${topo}<div class="ajd-corpo ajd-msgs" id="ajd-msgs" aria-live="polite">${lista.map(m=>`<p class="ajd-m ${m.role=='user'?'ajd-eu':'ajd-ia'}">${ajdTexto(m.content)}</p>`).join('')}${AJD.ocupado?'<p class="ajd-m ajd-ia ajd-digitando"><span></span><span></span><span></span><em class="sr">Respondendo…</em></p>':''}
  ${!AJD.msgs.length?`<div class="ajd-sug">${ajdSugestoes().map(t=>`<button class="chip" type="button" data-a="ajd-sug" data-v="${esc(t)}">${esc(t)}</button>`).join('')}</div>`:''}
  ${AJD.erro?`<p class="aviso erro">${esc(AJD.erro)}</p>`:''}</div>
 <form class="ajd-envio" data-f="ajdmsg" autocomplete="off"><label class="sr" for="ajd-t">Sua pergunta</label><input id="ajd-t" name="t" maxlength="1000" placeholder="Escreva sua dúvida…" autocomplete="off"${AJD.ocupado?' disabled':''}><button class="btn" type="submit" aria-label="Enviar"${AJD.ocupado?' disabled':''}>${I('send')}</button></form>
 <p class="ajd-pe"><button type="button" class="link" data-a="ajd-form">${I('life-buoy')}Falar com a equipe (abrir chamado)</button></p>`;
}
function ajdRender(foco){const p=$('#ajd');if(!p)return;p.hidden=!AJD.aberto;$('#ajd-btn').setAttribute('aria-expanded',AJD.aberto?'true':'false');if(!AJD.aberto)return;p.innerHTML=ajdHtml();const m=$('#ajd-msgs');if(m)m.scrollTop=m.scrollHeight;if(foco){const f=p.querySelector('#ajd-t:not([disabled]),#ajd-n');if(f)f.focus({preventScroll:true})}}
function ajdInit(){if(!REAL||ADMIN||$('#ajd-btn'))return;
 document.body.insertAdjacentHTML('beforeend',`<button id="ajd-btn" class="ajd-btn${PAINEL?' com-abas':''}" type="button" data-a="ajd-abre" aria-controls="ajd" aria-expanded="false">${I('message-circle-question')}<span>Ajuda</span></button><section id="ajd" class="ajd${PAINEL?' com-abas':''}" role="dialog" aria-label="Central de ajuda" hidden></section>`);
 document.addEventListener('keydown',e=>{if(e.key=='Escape'&&AJD.aberto)ACOES['ajd-fecha']()})}
async function ajdPergunta(t){t=String(t||'').trim().slice(0,1000);if(!t||AJD.ocupado)return;AJD.erro='';AJD.msgs.push({role:'user',content:t});AJD.ocupado=true;ajdSalva();ajdRender();
 let r;try{r=await ajdChama({conversa:AJD.msgs})}catch(e){r={ok:false,erro:'falha'}}AJD.ocupado=false;
 if(r.ok&&r.resposta){AJD.msgs.push({role:'assistant',content:r.resposta});ajdSalva()}
 else if(r.erro=='ia_desligada'){AJD.ia=false;AJD.modo='form'}
 else{AJD.msgs.pop();AJD.erro=r.erro=='limite_uso'?'Muitas perguntas em pouco tempo. Tente de novo daqui a pouco ou abra um chamado.':'Não consegui responder agora. Tente de novo ou abra um chamado.'}
 ajdRender(true)}
Object.assign(ACOES,{
 async 'ajd-abre'(){AJD.aberto=!AJD.aberto;AJD.erro='';ajdRender(true);if(AJD.aberto&&AJD.ia===null){const r=await ajdChama({acao:'status'}).catch(()=>null);AJD.ia=!!(r&&r.ia);ajdRender()}},
 'ajd-fecha'(){AJD.aberto=false;ajdRender();const b=$('#ajd-btn');if(b)b.focus()},
 'ajd-sug'(v){ajdPergunta(v)},
 'ajd-form'(){AJD.modo='form';AJD.erro='';ajdRender(true)},
 'ajd-volta'(){AJD.modo='chat';AJD.enviado='';AJD.erro='';ajdRender(true)},
 async 'adm-ch-recarregar'(){try{const[r,mm]=await Promise.all([Store.sb.rpc('admin_chamados'),Store.sb.rpc('admin_chamado_mensagens')]);if(!r.error){Store.chamados=r.data||[];if(mm&&!mm.error)Store.chMsgs=mm.data||[];R(true)}}catch(e){}},
 async 'adm-ch-responder'(id){const c=(Store.chamados||[]).find(x=>x.id==id),el=document.getElementById('chr-'+id),texto=el?el.value.trim():'';if(!c||!texto||Store.chEnviando)return;Store.chEnviando=id;R(true);let r;try{const x=await Store.sb.functions.invoke('admin-whatsapp',{body:{chamado_id:id,texto}});r=x&&x.data||{ok:false}}catch(e){r={ok:false}}Store.chEnviando=null;if(r.mensagem)(Store.chMsgs=Store.chMsgs||[]).push(r.mensagem);if(r.ok){U.chRasc=Object.assign(U.chRasc||{},{[id]:''});if(c.status=='aberto')c.status='andamento';toast('Resposta enviada pelo WhatsApp do app.')}else{U.chRasc=Object.assign(U.chRasc||{},{[id]:texto});toast(r.erro=='janela_fechada'?'Passaram 24 h desde a última mensagem. Só dá para responder quando a pessoa escrever de novo.':r.erro=='sem_permissao'?'Só o dono do app pode responder.':'Não consegui enviar. Tente de novo.')}R(true)},
 async 'adm-ch-status'(v){const[id,st]=String(v).split('|');const c=(Store.chamados||[]).find(x=>x.id==id);if(!c)return;const nota=(document.getElementById('chn-'+id)||{}).value;const{error}=await Store.sb.rpc('admin_chamado_atualizar',{p_id:id,p_status:st,p_nota:nota==null?c.nota:nota});if(error)return toast('Não consegui salvar. Tente de novo.');c.status=st;if(nota!=null)c.nota=nota;toast(st=='resolvido'?'Chamado resolvido.':st=='andamento'?'Chamado em andamento.':'Chamado reaberto.');R(true)}
});
Object.assign(FORMS,{
 ajdmsg(f){const t=f.t.value;f.t.value='';ajdPergunta(t)},
 async ajdchamado(f){if(AJD.ocupado)return;const nome=f.nome.value.trim(),contato=f.contato.value.trim(),mensagem=f.mensagem.value.trim();if(!nome||!contato||!mensagem)return;AJD.ocupado=true;AJD.erro='';ajdRender();
  let r;try{r=await ajdChama({acao:'chamado',nome,contato,mensagem,assunto:mensagem.split('\n')[0].slice(0,100),conversa:AJD.msgs})}catch(e){r={ok:false}}AJD.ocupado=false;
  if(r.ok){AJD.enviado=r.numero;AJD.modo='chat'}else AJD.erro=r.erro=='limite_chamados'?'Você já abriu vários chamados agora. Aguarde a resposta da equipe.':'Não consegui enviar. Tente de novo em alguns minutos.';
  ajdRender(true)}
});
const chAbertos=()=>(Store.chamados||[]).filter(c=>c.status!='resolvido').length;
function telaChamados(){const L=Store.chamados;if(!L)return'<p class="carregando" role="status"><i></i><i></i><i></i>Carregando chamados…</p>';
 const pap={cliente:'Cliente',barbeiro:'Barbeiro',visitante:'Visitante'},st={aberto:['pendente','Aberto'],andamento:['confirmado','Em andamento'],resolvido:['concluido','Resolvido']};
 const contato=c=>{const v=String(c.contato||'');if(!v)return'sem contato';if(/@/.test(v))return`<a href="mailto:${esc(v)}">${esc(v)}</a>`;const t=telZap(v);return t.length>=10?`<a href="${wa(t,'Olá, '+String(c.nome||'').split(' ')[0]+'! Aqui é da equipe DreewSolution, sobre o seu chamado: ')}" target="_blank" rel="noopener">${I('marca-whatsapp')}${esc(fone(t))}</a>`:esc(v)};
 const card=c=>{if(c.origem=='whatsapp')return cardZap(c);const s=st[c.status]||st.aberto,num=String(c.id).slice(0,8).toUpperCase(),conv=Array.isArray(c.conversa)?c.conversa:[];
  return`<article class="painel ch-card"><div class="ch-topo"><span class="pill ${s[0]}">${s[1]}</span><small>#${num} · ${esc(new Date(c.criado_em).toLocaleString('pt-BR',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'}))} · ${c.origem=='ia'?'aberto pela IA':'formulário'}</small></div>
  <div class="ctl-n">${avatar(c.nome)}<h3>${esc(c.assunto)}</h3></div><dl class="dl"><dt>Quem</dt><dd>${esc(c.nome||'Sem nome')} · ${pap[c.papel]||'Visitante'}</dd><dt>Contato</dt><dd>${contato(c)}</dd><dt>Barbearia</dt><dd>${c.shop_slug?`<a href="/${esc(c.shop_slug)}" target="_blank" rel="noopener">/${esc(c.shop_slug)}</a>`:'—'}</dd></dl>
  <p class="ch-msg">${ajdTexto(c.mensagem)}</p>
  ${conv.length?`<details class="ch-conv"><summary>Ver conversa com a IA (${conv.length})</summary>${conv.map(m=>`<p class="ajd-m ${m.role=='user'?'ajd-eu':'ajd-ia'}">${ajdTexto(m.content)}</p>`).join('')}</details>`:''}
  <div class="campo"><label for="chn-${c.id}">Anotação interna</label><textarea id="chn-${c.id}" rows="2" maxlength="2000" placeholder="O que foi feito, próximo passo…">${esc(c.nota||'')}</textarea></div>
  <div class="acoes">${c.status!='andamento'&&c.status!='resolvido'?`<button class="btn sec peq" data-a="adm-ch-status" data-v="${c.id}|andamento">${I('clock')}Em andamento</button>`:''}${c.status!='resolvido'?`<button class="btn peq" data-a="adm-ch-status" data-v="${c.id}|resolvido">${I('check')}Resolvido</button>`:`<button class="btn sec peq" data-a="adm-ch-status" data-v="${c.id}|aberto">Reabrir</button>`}</div></article>`};
 const foneZap=v=>{const d=String(v||'').replace(/\D/g,'').replace(/^55(?=\d{10,11}$)/,'');return d?fone(d):''};
 const stMsg={enviada:'enviada',entregue:'entregue',lida:'lida',falhou:'não chegou'};
 const cardZap=c=>{const s=st[c.status]||st.aberto,num=String(c.id).slice(0,8).toUpperCase(),msgs=(Store.chMsgs||[]).filter(m=>m.chamado_id==c.id),fim=c.ultima_entrada?Date.parse(c.ultima_entrada)+864e5:0,aberta=fim-6e4>Date.now(),env=Store.chEnviando==c.id,rasc=(U.chRasc||{})[c.id]||'';
  const hora=d=>new Date(d).toLocaleString('pt-BR',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'});
  return`<article class="painel ch-card ch-zap"><div class="ch-topo"><span class="pill ${s[0]}">${s[1]}</span><span class="pill ch-wa">${I('marca-whatsapp')}WhatsApp do app</span><small>#${num} · ${esc(hora(c.criado_em))}</small></div>
  <div class="ctl-n">${avatar(c.nome)}<h3>${esc(c.nome||foneZap(c.contato)||'Sem nome')}</h3></div><dl class="dl"><dt>Número</dt><dd>${esc(foneZap(c.contato))}</dd><dt>Quem</dt><dd>${pap[c.papel]||'Visitante'}${c.shop_slug?` · <a href="/${esc(c.shop_slug)}" target="_blank" rel="noopener">/${esc(c.shop_slug)}</a>`:''}</dd></dl>
  <div class="ch-fio" role="log" aria-label="Conversa no WhatsApp">${(msgs.length?msgs:[{direcao:'entrada',texto:c.mensagem,criado_em:c.criado_em,status:'ok'}]).map(m=>`<p class="ajd-m ${m.direcao=='saida'?'ajd-eu':'ajd-ia'}">${ajdTexto(m.texto)}<small class="ch-hora">${m.automatica?'Resposta automática · ':''}${esc(hora(m.criado_em))}${m.direcao=='saida'&&stMsg[m.status]?' · '+stMsg[m.status]:''}${m.status=='falhou'&&m.erro?' ('+esc(m.erro)+')':''}</small></p>`).join('')}</div>
  ${c.status=='resolvido'?'':aberta?`<div class="campo"><label for="chr-${c.id}">Responder pelo WhatsApp do app</label><textarea id="chr-${c.id}" rows="3" maxlength="4000" placeholder="Escreva a resposta…">${esc(rasc)}</textarea><span class="ajuda">Pode responder até ${esc(hora(fim))}. Depois disso, só quando a pessoa escrever de novo (regra da Meta).</span></div><div class="acoes"><button class="btn peq" data-a="adm-ch-responder" data-v="${c.id}"${env?' disabled':''}>${I('send')}${env?'Enviando…':'Enviar resposta'}</button></div>`:`<p class="ch-fechada">${I('clock')}Passaram 24 h desde a última mensagem. A Meta só deixa responder quando a pessoa escrever de novo.</p>`}
  <div class="campo"><label for="chn-${c.id}">Anotação interna</label><textarea id="chn-${c.id}" rows="2" maxlength="2000" placeholder="O que foi feito, próximo passo…">${esc(c.nota||'')}</textarea></div>
  <div class="acoes">${c.status!='resolvido'?`<button class="btn sec peq" data-a="adm-ch-status" data-v="${c.id}|resolvido">${I('check')}Resolvido</button>`:`<button class="btn sec peq" data-a="adm-ch-status" data-v="${c.id}|aberto">Reabrir</button>`}</div></article>`};
 const ab=L.filter(c=>c.status!='resolvido'),fe=L.filter(c=>c.status=='resolvido');
 return`<div class="acoes" style="margin:0 0 14px"><button class="btn sec peq" data-a="adm-ch-recarregar">${I('refresh-cw')}Atualizar</button></div>
 ${L.length?faixaAnel(fe.length,L.length,ab.length?`${ab.length} ${ab.length==1?'chamado aberto':'chamados abertos'}`:'Nenhum chamado aberto',`${fe.length} de ${L.length} resolvidos`):`<section class="painel"><h3 class="h-ic">${icR('inbox')}Nenhum chamado ainda</h3><p class="q">Quando um barbeiro ou cliente pedir ajuda pelo botão Ajuda do app, ou escrever para o WhatsApp do app, o chamado aparece aqui.</p></section>`}
 ${ab.length?`<h2 class="ch-sec">Abertos (${ab.length})</h2>${ab.map(card).join('')}`:''}${fe.length?`<h2 class="ch-sec">Resolvidos (${fe.length})</h2>${fe.map(card).join('')}`:''}`}
ajdInit();
