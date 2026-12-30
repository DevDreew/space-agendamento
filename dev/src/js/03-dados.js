/* ---------- dados de demonstração (só quando não há banco) ---------- */
const NOMES=(()=>{const a='Lucas Bruno Matheus Gabriel Pedro João André Felipe Thiago Caio Rafael Diego Vinícius Leonardo Gustavo Rodrigo Marcelo Daniel Eduardo Henrique Igor Murilo Otávio Renan Samuel Tiago Vitor Wesley Yuri Arthur Enzo Davi Heitor Bernardo Lorenzo Miguel Nicolas Pietro Ricardo Sérgio'.split(' '),b='Almeida Costa Rocha Souza Martins Ribeiro Lima Nunes Reis Freitas Alves Pereira Barbosa Teixeira Moura Cardoso Araújo Pinto Ramos Duarte'.split(' ');return a.map((n,i)=>[n+' '+b[(i*7)%b.length],'119876501'+String(i+1).padStart(2,'0')])})();
function makeExamples(c,opt){opt=opt||{};const a=opt.desde||-62,z=opt.ate||6,f=opt.f||1,lim=opt.pessoas||NOMES.length;
 let x=opt.seed||20261109;const rnd=()=>{x|=0;x=x+0x6D2B79F5|0;let t=Math.imul(x^x>>>15,1|x);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
 const fator={1:.22,2:.26,3:.3,4:.38,5:.6,6:.72};const t0=hoje(),now=agoraMin();const slots={},cli={};let pend=0;
 const pess=NOMES.slice(0,lim);
 pess.forEach(([n,p])=>{const o='ex-'+p;slots[o]={items:{}};cli[o]={me:{name:n+' (exemplo)',phone:p},items:{}}});
 const ritmo={},ult={};pess.forEach(([,t])=>{ritmo[t]=14+(rnd()*22|0)});const pesos=['corte','corte','corte','combo','combo','barba','sobrancelha','luzes'];
 for(let i=a;i<=z;i++){const k=soma(t0,i),h=c.hours[D(k).getDay()];if(!h)continue;
  for(const b of c.barbers){let s=h[0];while(s<h[1]){const lunch=c.lunch&&s<c.lunch[1]&&s+c.step>c.lunch[0];if(lunch){s=c.lunch[1];continue}
   if(rnd()<(fator[D(k).getDay()]*(i>0?.55:1)*f)){const esc1=pesos[rnd()*pesos.length|0],sv=c.services.find(v=>v.id==esc1)||c.services[0];
    if(s+sv.dur<=h[1]&&!(c.lunch&&s<c.lunch[1]&&s+sv.dur>c.lunch[0])){let st;const pass=i<0||(i==0&&s+sv.dur<now);
     if(pass)st=rnd()<.08?'nao-veio':'concluido';else if(i>=0&&pend<3&&rnd()<.3){st='pendente';pend++}else st='confirmado';
     const cand=pess.filter(([,t])=>{const l=ult[t];return!l||(D(k)-D(l))/864e5>=ritmo[t]-3});if(!cand.length){s+=c.step;continue}const [,p]=cand[rnd()*cand.length|0];ult[p]=k;const o='ex-'+p,id='e'+i.toString().replace('-','m')+b.id[0]+s;
     slots[o].items[id]={b:b.id,d:k,s,dur:sv.dur,svc:sv.id,n:sv.name,p:sv.price,st,at:Date.now()-(st=='pendente'?3600000*(1+rnd()*4):86400000)};
     s+=Math.ceil(sv.dur/c.step)*c.step;continue}}
   s+=c.step}}}
 return{slots,cli}}

/* ---------- camada de dados ---------- */
const StoreDemo={mode:'carregando',db:null,user:null,uid:null,admin:false,podeEscrever:true,ready:false,erro:'',cfg:PADRAO,slots:{},cli:{},
 _salvaLocal(){try{localStorage.setItem('barbearia-'+SLUG,JSON.stringify({cfg:this.cfg,slots:this.slots,cli:this.cli}))}catch(e){}},
 local(){this.mode='local';this.uid='cliente-demo';this.admin=true;this.ready=true;let d=null;try{d=JSON.parse(localStorage.getItem('barbearia-'+SLUG)||'null')}catch(e){}
  if(d&&d.cfg){this.cfg=d.cfg;this.slots=d.slots;this.cli=d.cli}else{const x=makeExamples(this.cfg);this.slots=x.slots;this.cli=x.cli}atualiza();},
 async conectar(){
  if(!window.claude||typeof window.claude.use!='function')return this.local();
  const [db,user]=await Promise.all([window.claude.use('db'),window.claude.use('user')]).catch(()=>[null,null]);
  if(!db)return this.local();
  this.mode='db';this.db=db;this.user=user;
  try{this.uid=user?await user.id():null}catch(e){}
  try{this.admin=user?!!(await user.canEdit()):false}catch(e){}
  try{if(user){const w=await user.can('data.write');if(w===false)this.podeEscrever=false}}catch(e){}
  const espera=setTimeout(()=>{if(!this.ready){this.erro='A agenda não respondeu. Verifique a conexão.';atualiza()}},10000);
  const pronto=s=>{if(!s.metadata||!s.metadata.fromCache){this.ready=true;clearTimeout(espera);this.erro=''}};
  const falha=e=>{this.erro=e&&e.code=='revoked'?'Seu acesso a esta agenda mudou.':'Não consegui atualizar a agenda agora.';this.ready=true;clearTimeout(espera);atualiza()};
  db.doc('config/shop').onSnapshot(s=>{if(s.exists)this.cfg=Object.assign({},PADRAO,s.data());atualiza()},falha);
  db.collection('slots').onSnapshot(s=>{const o={};s.docs.forEach(d=>o[d.id]=d.data());this.slots=o;pronto(s);atualiza()},falha);
  db.collection('clientes').onSnapshot(s=>{const o={};s.docs.forEach(d=>o[d.id]=d.data());this.cli=o;atualiza()},falha);
 },
 async _merge(col,key,patch,tem){if(this.mode=='local')return;const r=this.db.doc(col+'/'+key);if(tem)await r.update(patch);else await r.set(patch)},
 async _mesclaLocal(alvo,patch){for(const k in patch){const v=patch[k];if(v&&typeof v=='object'&&!Array.isArray(v)){alvo[k]=alvo[k]||{};await this._mesclaLocal(alvo[k],v)}else alvo[k]=v}},
 async guardar(owner,id,slot,pii,me){
  const pS={items:{[id]:slot}},pC=pii?{items:{[id]:pii}}:null;if(pC&&me)pC.me=me;
  if(this.mode=='local'){this.slots[owner]=this.slots[owner]||{items:{}};await this._mesclaLocal(this.slots[owner],pS);if(pC){this.cli[owner]=this.cli[owner]||{items:{}};await this._mesclaLocal(this.cli[owner],pC)}this._salvaLocal();atualiza();return}
  if(pC)await this._merge('clientes',owner,pC,!!this.cli[owner]);
  await this._merge('slots',owner,pS,!!this.slots[owner]);
 },
 async editar(owner,id,f){return this.mudar(owner,id,f)},
 async remarcar(owner,id,f){return this.mudar(owner,id,f)},
 async mudar(owner,id,patch){const p={items:{[id]:patch}};if(this.mode=='local'){await this._mesclaLocal(this.slots[owner],p);this._salvaLocal();atualiza();return}await this.db.doc('slots/'+owner).update(p)},
 async salvaCfg(c){if(this.mode=='local'){this.cfg=c;this._salvaLocal();atualiza();return}await this.db.doc('config/shop').set(c)},
 async travar(b,d){if(this.mode=='local')return true;const r=await this.db.doc('locks/'+b+'_'+d).acquire({holder:this.uid||'anon',ttlMs:4000});return r.acquired},
 async fresco(){if(this.mode=='local')return;const s=await this.db.collection('slots').get();const o={};s.docs.forEach(d=>o[d.id]=d.data());this.slots=o},
 async carregarExemplos(){const x=makeExamples(this.cfg,{desde:-45,ate:6,f:.7,pessoas:8,seed:Date.now()%99999});
  if(this.mode=='local'){Object.assign(this.slots,x.slots);Object.assign(this.cli,x.cli);this._salvaLocal();atualiza();return}
  for(const k of Object.keys(x.slots)){await this.db.doc('clientes/'+k).set(x.cli[k]);await this.db.doc('slots/'+k).set(x.slots[k])}
 },
 async fecharDia(d,b,motivo,ids){const f=(this.cfg.fechados||[]).filter(x=>!(x.d==d&&x.b==b));f.push({d,b,motivo});await this.salvaCfg(Object.assign({},this.cfg,{fechados:f}));for(const id of ids){const x=todos().find(i=>i.id==id);if(x)await this.mudar(x.o,id,{st:'cancelado'})}},
 async apagarExemplos(){
  if(this.mode=='local'){for(const k of Object.keys(this.slots))if(k.startsWith('ex-'))delete this.slots[k];for(const k of Object.keys(this.cli))if(k.startsWith('ex-'))delete this.cli[k];this._salvaLocal();atualiza();return}
  for(const k of Object.keys(this.slots))if(k.startsWith('ex-'))await this.db.doc('slots/'+k).delete();
  for(const k of Object.keys(this.cli))if(k.startsWith('ex-'))await this.db.doc('clientes/'+k).delete();
 }
};
const ERROS={manutencao:'O app está em manutenção agora. Tente de novo daqui a pouco.',cadastro_fechado:'O cadastro de barbearias novas está fechado no momento. Fale com a DreewSolution pelo WhatsApp.',plano_gratis:'Isso não faz parte do Grátis. Escolha um plano para liberar.',chave_zap_invalida:'Confira os códigos da Z-API: só letras e números, sem espaços.',telefone_invalido:'Coloque seu WhatsApp com DDD, por exemplo (11) 91234-5678.',horario_ocupado:'Esse horário acabou de ser pedido. Escolha outro.',fora_do_horario:'Esse horário passa do fechamento. Escolha outro.',almoco:'Esse horário cai no almoço. Escolha outro.',fechado:'A barbearia não abre nesse dia.',horario_passou:'Esse horário já passou. Escolha outro.',dia_invalido:'Escolha um dia dentro dos próximos 30.',chave_invalida:'Essa chave não parece do Mercado Pago. Ela começa com APP_USR-.',email_sem_conta:'Esse email ainda não tem conta.',dono_unico:'Só o dono do app tem acesso a esta área.',sem_pedido_do_dono:'Só dá para excluir uma barbearia que pediu a exclusão.',assinatura_ativa:'Cancele o débito automático dessa barbearia antes de excluir.',sem_chave:'A cobrança automática ainda não foi configurada.',conta_suspensa:'Esta barbearia não está recebendo agendamentos agora. Fale com ela no WhatsApp.',sem_permissao:'Só o dono do app pode fazer isso.',link_invalido:'O link precisa começar com https://',plano_solo:'O Plano Solo tem 1 barbeiro. Mude para o Plano Pro em Ajustes para cadastrar mais.',muitos_pedidos:'Você já tem 3 pedidos aguardando resposta. Espere o barbeiro responder.',loja_cheia:'Esta barbearia recebeu muitos pedidos agora. Tente de novo em alguns minutos.',telefone_invalido:'Confira o WhatsApp com DDD.',nome_invalido:'Confira seu nome.',servico_invalido:'Esse serviço mudou. Atualize a página.',barbeiro_invalido:'Esse barbeiro não está atendendo agora.',nao_pode_cancelar:'Esse horário não pode mais ser cancelado.',endereco_em_uso:'Esse endereço já é de outra barbearia. Escolha outro.',conflito:'Esse horário já está ocupado.',nao_editavel:'Esse atendimento não pode mais ser editado.',pedido_nao_encontrado:'Esse atendimento não existe mais. Atualize a página.'};
const erroAmigo=e=>{const m=String((e&&e.message)||e||'');for(const k in ERROS)if(m.includes(k))return ERROS[k];if(/exclusion|sem_conflito|conflicting/.test(m))return ERROS.conflito;if(/fetch|network|Failed/i.test(m))return'Sem conexão. Verifique a internet e tente de novo.';return''};
const StoreSB={mode:'carregando',sb:null,admin:false,ready:false,erro:'',cfg:PADRAO,slots:{},cli:{},uid:'me',shop:null,user:null,tokens:[],podeEscrever:true,
 rowToSlot(r){return{b:r.barber_id,d:r.day,s:r.start_min,dur:r.dur,svc:r.svc,n:r.svc_name,p:+r.price,pl:r.plan_name||'',st:r.status,at:Date.parse(r.created_at)||0,ex:!!r.is_example,tk:r.manage_token,sg:+r.sinal||0,sp:!!r.sinal_pago,ch:r.chegou_em||null,pr:Array.isArray(r.produtos)?r.produtos:[],cod:r.codigo||'',cpor:r.confirmado_por||''}},
 chave(){return'space-pedidos-'+SLUG},
 async conectar(){this.sb=supabase.createClient(SB_URL,SB_KEY,{auth:{persistSession:true,autoRefreshToken:true,detectSessionInUrl:true}});this.zapAuto=false;/* número do app é só âncora: nunca envia. Quem conversa é cliente e barbeiro. */return PAINEL?this.iniciaPainel():this.iniciaCliente()},
 aplicaLoja(d){setTimeout(manifesto,0);this.shop=d;const a=this.cfg.assinantes;this.cfg=Object.assign({},PADRAO,d.config||{},{name:d.name});if(a)this.cfg.assinantes=a},
 guardaConta(c){this.conta=c;this.minhas=null;try{c?localStorage.setItem('dreew-conta',JSON.stringify(c)):localStorage.removeItem('dreew-conta');localStorage.removeItem('space-conta-'+SLUG)}catch(e){}},
 async carregaMinhas(){if(!this.conta)return;try{let r=await this.sb.rpc('cliente_barbearias',{p_sessao:this.conta.sessao});if(r.error)return;let l=r.data||[];if(SLUG&&!l.some(x=>x.slug==SLUG)&&!this['vinc'+SLUG]){this['vinc'+SLUG]=1;const v=await this.sb.rpc('cliente_vincular',{p_sessao:this.conta.sessao,p_slug:SLUG,p_origem:'link'});if(!v.error){r=await this.sb.rpc('cliente_barbearias',{p_sessao:this.conta.sessao});l=(r&&r.data)||l}}this.minhas=l;R()}catch(e){}},
 async removerVinculo(slug){await this.sb.rpc('cliente_remover_vinculo',{p_sessao:this.conta.sessao,p_slug:slug});await this.carregaMinhas()},
 async criarConta(tk,senha){const{data,error}=await this.sb.rpc('cliente_criar_conta',{p_slug:SLUG,p_token:tk,p_senha:senha});if(error)throw error;this.guardaConta(data);await this.recarregaCliente();return data},
 async entrarConta(tel,senha){const{data,error}=await this.sb.rpc('cliente_entrar',{p_slug:SLUG,p_phone:tel,p_senha:senha});if(error)throw error;if(data&&data.erro)throw new Error(data.erro);this.guardaConta(data);await this.recarregaCliente();return data},
 async sairConta(){const c=this.conta;this.guardaConta(null);if(c)try{await this.sb.rpc('cliente_sair',{p_sessao:c.sessao})}catch(e){}await this.recarregaCliente()},
 async iniciaCliente(){
  const{data,error}=await this.sb.from('shops').select('id,slug,name,config,status').eq('slug',SLUG).maybeSingle();
  if(error){this.erro='Não consegui abrir a agenda. Verifique a internet e recarregue.';this.ready=true;return R(true)}
  if(!data){try{const r=await this.sb.from('shops').select('slug').limit(500);const alvo=SLUG.replace(/-/g,''),m=(r.data||[]).find(x=>x.slug.replace(/-/g,'')==alvo);if(m){location.replace('/'+m.slug+location.hash);return}}catch(e){}this.mode='sem-loja';this.ready=true;return R(true)}
  if(data&&['suspenso','gratis'].includes(data.status)){this.vitrineSo=data.status=='gratis';this.aplicaLoja(data);this.mode='suspensa';this.ready=true;return R(true)}
  this.aplicaLoja(data);this.mode='cliente';this.sb.rpc('nota_loja',{p_slug:SLUG}).then(r=>{this.nota=(r&&r.data)||null;R()}).catch(()=>{});if(BARB_LINK){const bb=this.cfg.barbers.find(b=>b.active&&(b.id==BARB_LINK||slugify(b.name)==BARB_LINK));if(bb){U.barber=bb.id;U.date=null}}
  try{this.tokens=JSON.parse(localStorage.getItem(this.chave())||'[]')}catch(e){this.tokens=[]}if(AGENDAMENTO_TOKEN&&!U.balcao){this.tokens=[AGENDAMENTO_TOKEN,...this.tokens.filter(t=>t!=AGENDAMENTO_TOKEN)].slice(0,50);try{localStorage.setItem(this.chave(),JSON.stringify(this.tokens));history.replaceState(null,'','/'+SLUG+'#meus')}catch(e){}}
  if((this.cfg.produtos||[]).length)this.carregaVit();
  await this.recarregaCliente();this.ready=true;atualiza();
  setInterval(()=>{if(!document.hidden&&!editando())this.recarregaCliente().then(atualiza)},30000);
 },
 async recarregaCliente(){
  const de=hoje(),ate=soma(de,31);
  if(this.conta===undefined){try{this.conta=JSON.parse(localStorage.getItem('dreew-conta')||localStorage.getItem('space-conta-'+SLUG)||'null')}catch(e){this.conta=null}}
  const[o,m,cm]=await Promise.all([this.sb.rpc('horarios_ocupados',{p_slug:SLUG,p_de:de,p_ate:ate}),this.tokens.length?this.sb.rpc('meus_pedidos',{p_tokens:this.tokens.slice(-50)}):Promise.resolve({data:[]}),this.conta?this.sb.rpc('cliente_meus',{p_sessao:this.conta.sessao}):Promise.resolve({data:[]})]);
  if(cm&&cm.error&&/sessao_invalida/.test(cm.error.message||'')){this.guardaConta(null)}else if(this.conta&&!this.minhas)this.carregaMinhas();
  if(m&&!m.error){const vistos=new Set((m.data||[]).map(r=>r.id));m.data=(m.data||[]).concat(((cm&&cm.data)||[]).filter(r=>!vistos.has(r.id)))}
  if(o.error){this.erro='Não consegui atualizar os horários. Verifique a internet.';return}
  this.erro='';const sl={busy:{items:{}},me:{items:{}}},cli={me:{items:{}}};
  (o.data||[]).forEach((r,i)=>sl.busy.items['o'+i]={b:r.barber_id,d:r.day,s:r.start_min,dur:r.dur,st:'confirmado',n:'',p:0});
  const meus=(m.data||[]).filter(r=>r.shop_slug==SLUG).sort((a,b)=>String(b.created_at).localeCompare(String(a.created_at)));
  meus.forEach(r=>{sl.me.items[r.id]=this.rowToSlot(r);cli.me.items[r.id]={name:r.client_name,phone:r.client_phone}});
  if(meus[0])cli.me.me={name:meus[0].client_name,phone:meus[0].client_phone};
  const tks=meus.map(r=>r.manage_token).filter(Boolean);if(tks.length)this.sb.rpc('avaliados',{p_tokens:tks.slice(0,80)}).then(r=>{const a={};((r&&r.data)||[]).forEach(x=>a[x.booking_id]=x.nota);this.avaliados=a;R()}).catch(()=>{});
  if(tks.length){try{const ex=await this.sb.rpc('meus_extras',{p_tokens:tks.slice(0,80)});((ex&&ex.data)||[]).forEach(e=>{const it=sl.me.items[e.id];if(it)Object.assign(it,{sg:+e.sinal||0,sp:!!e.sinal_pago,ch:e.chegou_em||null,pr:Array.isArray(e.produtos)?e.produtos:[]})})}catch(e){}}
  this.slots=sl;this.cli=cli;
 },
 carregaVit(){return this.sb.rpc('vitrine_info',{p_slug:SLUG}).then(r=>{if(r&&!r.error){this.vit=r.data||{};R()}}).catch(()=>{})},
 async reservar(tk,itens){const{data,error}=await this.sb.rpc('reservar_produtos',{p_token:tk,p_itens:itens});if(error)throw this.falha(error);this.carregaVit();await this.recarregaCliente();return data},
 async checkin(o){const{data,error}=await this.sb.rpc('fazer_checkin',Object.assign({p_slug:SLUG},o));if(error)throw this.falha(error);return data||{}},
 async remarcarCliente(x,day,start){const{data,error}=await this.sb.rpc('remarcar_pedido',{p_token:x.tk,p_day:day,p_start:start});if(error)throw this.falha(error);await this.recarregaCliente();return data},
 async pedirCliente(cands,o){
  for(const b of cands){const{data,error}=await this.sb.rpc('pedir_horario',{p_slug:SLUG,p_barber:b,p_day:o.d,p_start:o.s,p_svc:o.svc,p_name:o.name,p_phone:o.phone,p_note:o.note||''});
   if(!error){const r=(data||[])[0];try{await this.sb.rpc('registrar_opt_in_whatsapp',{p_token:r.manage_token,p_opt_in:!!o.whatsappOptIn})}catch(e){}this.tokens=[r.manage_token,...this.tokens.filter(t=>t!=r.manage_token)].slice(0,50);const lv=itensLevar();if(lv.length){try{await this.sb.rpc('reservar_produtos',{p_token:r.manage_token,p_itens:lv.map(i=>({id:i.id,q:1}))})}catch(e){}U.levar={}}if(!U.balcao){try{localStorage.setItem(this.chave(),JSON.stringify(this.tokens))}catch(e){}if(U.push=='ativo'&&swReg)swReg.pushManager.getSubscription().then(s=>s&&registraPush(s,'cliente')).catch(()=>{})}await this.recarregaCliente();return r}
   if(!String(error.message).includes('horario_ocupado'))throw new Error(error.message)}
  throw new Error('horario_ocupado')},
 async iniciaPainel(){
  this.mode='login';
  this.sb.auth.onAuthStateChange((ev)=>{if(ev=='PASSWORD_RECOVERY'){U.recuperar=true;this.mode='login';R(true)}});
  const{data}=await this.sb.auth.getSession();const s=data&&data.session;
  this.ready=true;if(!s||U.recuperar)return R(true);return this.entrouPainel(s.user)},
 async entrouPainel(user){
  this.user=user;
  const ad=await this.sb.rpc('eh_admin');this.ehAdmin=!ad.error&&ad.data===true;
  if(this.ehAdmin&&!ADMIN&&(!SLUG||this.vemDoLogin)){this.vemDoLogin=false;location.replace('/admin');return}
  if(ADMIN){if(!this.ehAdmin){this.mode='sem-admin';return R(true)}this.mode='admin';await this.carregaAdmin();return R(true)}
  if(this.ehAdmin&&SLUG){const o=await this.sb.from('shops').select('id,slug,name,config,status,owner').eq('slug',SLUG).maybeSingle();if(o.data&&o.data.owner!=user.id){this.adminVendo=true;this.aplicaLoja(o.data);this.admin=true;this.mode='painel';this.assin={status:o.data.status};await Promise.all([this.recarregaPainel(),this.carregaAssinantes()]);if(!PRO.includes(location.hash.slice(1)))location.hash='hoje';rota();return atualiza()}}
  const{data,error}=await this.sb.from('shops').select('id,slug,name,config,status').eq('owner',user.id).maybeSingle();
  if(error){this.erro='Não consegui abrir sua barbearia. Tente de novo.';return R(true)}
  if(!data){this.mode='criar';return R(true)}
  if(SLUG!==data.slug){SLUG=data.slug;try{history.replaceState(null,'','/'+data.slug+'/painel'+location.hash)}catch(e){}}
  this.aplicaLoja(data);this.admin=true;this.mode='painel';checaPush();setTimeout(autoGeo,1500);
  await Promise.all([this.recarregaPainel(),this.carregaAssinantes(),this.carregaAssinatura()]);
  if(!this.canal){this.canal=this.sb.channel('b-'+data.id).on('postgres_changes',{event:'*',schema:'public',table:'bookings',filter:'shop_id=eq.'+data.id},()=>{clearTimeout(this.tRt);this.tRt=setTimeout(()=>this.recarregaPainel().then(atualiza),500)}).subscribe();
   setInterval(()=>{if(!document.hidden)this.recarregaPainel().then(atualiza)},60000)}
  if(!PRO.includes(location.hash.slice(1)))location.hash='hoje';rota();atualiza()},
 async recarregaPainel(){const antes=this._pend;if(REAL&&this.sb)this.sb.rpc('clientes_com_conta').then(r=>{if(r&&r.data){const n=new Set(r.data.map(x=>x.phone));const mudou=!this.contas||n.size!=this.contas.size;this.contas=n;if(mudou)atualiza()}}).catch(()=>{});
  if(REAL&&this.sb)this.sb.rpc('zap_entrega_painel',{p_shop:this.shop.id}).then(r=>{if(r&&!r.error&&Array.isArray(r.data)){const m={};r.data.forEach(e=>m[e.booking_id]=e);const mudou=JSON.stringify(m)!=JSON.stringify(this.entrega||{});this.entrega=m;if(mudou)atualiza()}}).catch(()=>{});
  const{data,error}=await this.sb.from('bookings').select('*').eq('shop_id',this.shop.id).gte('day',soma(hoje(),-180)).order('day').limit(5000);
  if(error){this.erro='Não consegui atualizar a agenda. Verifique a internet.';return}
  this.carregaEstoque();
  this.sb.from('vendas').select('*').eq('shop_id',this.shop.id).gte('day',soma(hoje(),-180)).order('day').limit(3000).then(r=>{if(r&&!r.error){const n=(r.data||[]).length,mudou=!this.vendas||n!=this.vendas.length;this.vendas=r.data||[];if(mudou)atualiza()}}).catch(()=>{});
  this.erro='';const sl={},cli={};(data||[]).forEach(r=>{sl[r.id]={items:{[r.id]:this.rowToSlot(r)}};cli[r.id]={me:{name:r.client_name,phone:r.client_phone},items:{[r.id]:{name:r.client_name,phone:r.client_phone,note:r.note}}}});this.slots=sl;this.cli=cli;const agora=new Set((data||[]).filter(r=>r.status=='pendente').map(r=>r.id));if(antes&&[...agora].some(id=>!antes.has(id)))alertaNovo();this._pend=agora},
 async carregaAssinatura(){const{data}=await this.sb.rpc('minha_assinatura');this.assin=(data||[])[0]||null;try{const[pl,ex]=await Promise.all([this.sb.rpc('meu_plano'),this.sb.rpc('minha_exclusao')]);this.plano=pl&&pl.data||null;this.exclusao=ex&&!ex.error?ex.data:null}catch(e){this.plano=null}if(this.assin&&this.assin.mp_ativo&&!this._sinc){this._sinc=1;this.sb.functions.invoke('cobranca',{body:{acao:'sincronizar'}}).then(async r=>{if(r&&r.data&&(r.data.novos>0||this.assin.debito_auto)){const{data:d}=await this.sb.rpc('minha_assinatura');this.assin=(d||[])[0]||this.assin;R(true);if(r.data.novos>0)toast('Pagamento confirmado. Obrigado!')}}).catch(()=>{})}},
 async carregaAdmin(){if(!this._sincAdm){this._sincAdm=1;this.sb.functions.invoke('cobranca',{body:{acao:'sincronizar',todas:true}}).then(r=>{if(r&&r.data&&r.data.novos>0){this.carregaAdmin().then(()=>R(true))}}).catch(()=>{})}const[l,c,m]=await Promise.all([this.sb.rpc('admin_lojas'),this.sb.rpc('admin_config'),this.sb.rpc('admin_status_mp')]);this.mp=(m&&m.data)||{};try{const[z,rb]=await Promise.all([this.sb.rpc('admin_status_zap'),this.sb.rpc('admin_status_robo')]);this.zap=(z&&z.data)||{};this.robo=(rb&&rb.data)||{}}catch(e){this.zap={};this.robo={}}try{const[g,h,an,ct]=await Promise.all([this.sb.rpc('admin_resumo'),this.sb.rpc('admin_assinaturas'),this.sb.rpc('admin_analise',{p_dias:this.admDias==null?30:this.admDias}),this.sb.rpc('admin_contas')]);try{const chm=await this.sb.rpc('admin_chamados');this.chamados=(chm&&!chm.error&&chm.data)||[]}catch(e){this.chamados=[]}try{const mm=await this.sb.rpc('admin_chamado_mensagens');this.chMsgs=(mm&&!mm.error&&mm.data)||[]}catch(e){this.chMsgs=[]}try{const ex=await this.sb.rpc('admin_exclusoes');this.exclusoes=(ex&&ex.data)||[]}catch(e){this.exclusoes=[]}this.resumo=(g&&g.data)||null;try{const vv=await this.sb.rpc('admin_vendas');this.admVendas=(vv&&vv.data)||[]}catch(e){this.admVendas=[]}this.assins=(h&&h.data)||null;this.analise=(an&&an.data)||null;this.admEm=new Date();this.contas=(ct&&ct.data)||null}catch(e){this.resumo=null}if(l.error){this.erro=erroAmigo(l.error)||'Não consegui carregar as barbearias.';return}try{const ap=await this.sb.rpc('admin_app_ler');this.appCtl=(ap&&!ap.error&&ap.data)||null}catch(e){this.appCtl=null}this.erro='';this.lojas=l.data||[];this.pconf=c.data||{}},
 async adminAtualiza(id,patch){const x=this.lojas.find(l=>l.id==id);const v=Object.assign({status:x.status,vence:x.vence,mensalidade:x.mensalidade,aviso:x.aviso,link_pagamento:x.link_pagamento},patch);const{error}=await this.sb.rpc('admin_atualizar_loja',{p_id:id,p_status:v.status,p_vence:v.vence,p_mensalidade:v.mensalidade,p_aviso:v.aviso||'',p_link:v.link_pagamento||''});if(error)throw this.falha(error);await this.carregaAdmin();R(true)},
 async carregaAssinantes(){const{data}=await this.sb.from('subscribers').select('phone,plan_id,since').eq('shop_id',this.shop.id);const a={};(data||[]).forEach(r=>a[r.phone]={plano:r.plan_id,desde:r.since});this.cfg.assinantes=a},
 falha(e){const er=new Error(erroAmigo(e)||(e&&e.message)||'erro');er.amigo=erroAmigo(e);return er},
 async guardar(owner,id,slot,pii){
  const row={shop_id:this.shop.id,barber_id:slot.b,day:slot.d,start_min:slot.s,dur:slot.dur,svc:slot.svc||'',svc_name:slot.n||'',price:slot.p||0,plan_name:slot.pl||null,status:slot.st,client_name:(pii&&pii.name)||'',client_phone:(pii&&pii.phone)||'',note:(pii&&pii.note)||''};
  const{error}=await this.sb.from('bookings').insert(row);if(error)throw this.falha(error);await this.recarregaPainel();atualiza()},
 async remarcar(owner,id,f){const{error}=await this.sb.rpc('remarcar_atendimento',{p_id:id,p_barber:f.b,p_day:f.d,p_start:f.s});if(error)throw this.falha(error);await this.recarregaPainel();atualiza()},
 async editar(owner,id,f){const{data,error}=await this.sb.rpc('editar_atendimento',{p_id:id,p_svc:f.svc});if(error)throw this.falha(error);await this.recarregaPainel();atualiza();return data||{}},
 async mudar(owner,id,patch){
  if(this.mode=='cliente'){const x=((this.slots.me||{}).items||{})[id];if(!x)return;const{error}=await this.sb.rpc('cancelar_pedido',{p_token:x.tk});if(error)throw this.falha(error);await this.recarregaCliente();return atualiza()}
  const{error}=await this.sb.from('bookings').update(Object.assign({status:patch.st},patch.st=='cancelado'?{cancelado_por:'barbeiro'}:{})).eq('id',id);if(error)throw this.falha(error);await this.recarregaPainel();atualiza()},
 async salvaCfg(c){const cfg=Object.assign({},c);delete cfg.assinantes;delete cfg.name;const{error}=await this.sb.from('shops').update({name:c.name,config:cfg}).eq('id',this.shop.id);if(error)throw this.falha(error);const a=this.cfg.assinantes;this.cfg=Object.assign({},c,{assinantes:a});atualiza()},
 async fecharDia(d,b,motivo,ids){const f=(this.cfg.fechados||[]).filter(x=>x.d>=soma(hoje(),-1)&&!(x.d==d&&x.b==b));f.push({d,b,motivo});await this.salvaCfg(Object.assign({},this.cfg,{fechados:f}));
  if(ids.length){const{error}=await this.sb.from('bookings').update({status:'cancelado',cancelado_por:'barbeiro',motivo:String(motivo).slice(0,120)}).in('id',ids);if(error)throw this.falha(error)}await this.recarregaPainel();atualiza()},
 async salvaAssinante(tel,plano){const q=plano?this.sb.from('subscribers').upsert({shop_id:this.shop.id,phone:tel,plan_id:plano}):this.sb.from('subscribers').delete().eq('shop_id',this.shop.id).eq('phone',tel);const{error}=await q;if(error)throw this.falha(error);await this.carregaAssinantes();atualiza()},
 carregaEstoque(){return this.sb.from('produto_estoque').select('*').eq('shop_id',this.shop.id).then(r=>{if(r&&!r.error){const m={};(r.data||[]).forEach(e=>m[e.produto_id]={qtd:e.qtd,minimo:e.minimo});const mudou=JSON.stringify(m)!=JSON.stringify(this.estoque||null);this.estoque=m;if(mudou)atualiza()}}).catch(()=>{})},
 async salvaEstoque(id,qtd,minimo){const{error}=await this.sb.from('produto_estoque').upsert({shop_id:this.shop.id,produto_id:id,qtd,minimo,atualizado:new Date().toISOString()});if(error)throw this.falha(error);await this.carregaEstoque()},
 async tiraEstoque(id){const{error}=await this.sb.from('produto_estoque').delete().eq('shop_id',this.shop.id).eq('produto_id',id);if(error)throw this.falha(error);await this.carregaEstoque()},
 async sinalPago(id){const{error}=await this.sb.from('bookings').update({sinal_pago:true}).eq('id',id);if(error)throw this.falha(error);await this.recarregaPainel();atualiza()},
 async vender(v){const{error}=await this.sb.from('vendas').insert(Object.assign({shop_id:this.shop.id},v));if(error)throw this.falha(error);const r=await this.sb.from('vendas').select('*').eq('shop_id',this.shop.id).gte('day',soma(hoje(),-180)).order('day').limit(3000);if(r&&!r.error)this.vendas=r.data||[];await this.carregaEstoque();atualiza()},
 async travar(){return true},
 async fresco(){if(this.mode=='cliente')await this.recarregaCliente()},
 async carregarExemplos(){const x=makeExamples(this.cfg,{desde:-45,ate:6,f:.7,pessoas:24,seed:Date.now()%99999}),rows=[];
  for(const o in x.slots){const me=(x.cli[o]||{}).me||{};for(const id in x.slots[o].items){const t=x.slots[o].items[id];rows.push({shop_id:this.shop.id,barber_id:t.b,day:t.d,start_min:t.s,dur:t.dur,svc:t.svc,svc_name:t.n,price:t.p,status:t.st,client_name:me.name||'Cliente (exemplo)',client_phone:me.phone||'',is_example:true})}}
  for(let i=0;i<rows.length;i+=100){const lote=rows.slice(i,i+100);const{error}=await this.sb.from('bookings').insert(lote);if(error)for(const r of lote)await this.sb.from('bookings').insert(r)}
  await this.recarregaPainel();atualiza()},
 async apagarExemplos(){const{error}=await this.sb.from('bookings').delete().eq('shop_id',this.shop.id).eq('is_example',true);if(error)throw this.falha(error);await this.recarregaPainel();atualiza()}
};
const Store=REAL?StoreSB:StoreDemo;
const C=()=>Store.cfg;
const todos=()=>{const r=[];for(const o in Store.slots){const it=(Store.slots[o]||{}).items||{};for(const id in it)r.push(Object.assign({id,o},it[id]))}return r};
const pii=x=>{const c=Store.cli[x.o]||{};return Object.assign({},c.me||{},(c.items||{})[x.id]||{})};
const barbeiro=id=>C().barbers.find(b=>b.id==id)||{name:'Barbeiro',id};
const ativos=()=>C().barbers.filter(b=>b.active);

