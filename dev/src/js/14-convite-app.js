/* ---------- convite para instalar o app e ativar as notificações (aviso no estilo do iPhone) ----------
   Barbeiro: aparece toda vez que abre o painel, até instalar e ativar (a notificação é a rede de segurança
   caso o cliente marque e esqueça de enviar o WhatsApp). Cliente: salvar na tela inicial (1 vez por visita)
   e ativar o aviso depois de marcar. "Agora não" esconde só até a próxima vez que abrir o app. */
let pedidoInstalar=null;
addEventListener('beforeinstallprompt',e=>{e.preventDefault();pedidoInstalar=e});
addEventListener('appinstalled',()=>{pedidoInstalar=null;fechaBan();toast('App instalado. Abra pelo ícone na tela inicial.')});
const banVisto=k=>{try{return sessionStorage.getItem('ban_'+k)=='1'}catch(e){return false}};
const banMarca=k=>{try{sessionStorage.setItem('ban_'+k,'1')}catch(e){}};
function fechaBan(){const b=$('#ban');if(!b)return;b.classList.remove('on');setTimeout(()=>b.remove(),260)}
function mostraBan(k,titulo,texto,botao,acao){if($('#ban')||(dlg()&&dlg().open))return;
 const b=document.createElement('div');b.id='ban';b.dataset.k=k;b.setAttribute('role','dialog');b.setAttribute('aria-label',titulo);
 b.innerHTML=`<div class="ban-top"><img src="/icon-192.png" alt="" width="20" height="20"><span>${esc(PAINEL?'DreewSolution':C().name||'DreewSolution')}</span><small>agora</small><button class="ban-x" data-a="ban-nao" aria-label="Fechar">${I('x')}</button></div><b>${esc(titulo)}</b><p>${esc(texto)}</p><div class="ban-acoes"><button class="btn peq" data-a="${acao}">${esc(botao)}</button><button class="btn sec peq" data-a="ban-nao">Agora não</button></div><div class="ban-barra"><i></i></div>`;
 document.body.appendChild(b);requestAnimationFrame(()=>requestAnimationFrame(()=>b.classList.add('on')));
 /* arrastar para cima fecha, como a notificação do iPhone */
 let y0=null;b.addEventListener('touchstart',e=>{y0=e.touches[0].clientY},{passive:true});b.addEventListener('touchmove',e=>{if(y0==null)return;const d=Math.min(0,e.touches[0].clientY-y0);b.style.transform=`translate(-50%,${d}px)`},{passive:true});b.addEventListener('touchend',e=>{if(y0==null)return;const d=e.changedTouches[0].clientY-y0;y0=null;b.style.transform='';if(d<-30)ACOES['ban-nao']()});
 b.addEventListener('keydown',e=>{if(e.key=='Escape')ACOES['ban-nao']()})}
function oferecerApp(tentativa=0){if(!REAL||U.balcao)return;
 const pronto=PAINEL?(Store.admin&&Store.mode!='login'):(Store.ready&&C().name);
 if(!pronto||U.push==null){if(tentativa<10)setTimeout(()=>oferecerApp(tentativa+1),2000);return}
 if($('#ban')||(dlg()&&dlg().open)){setTimeout(()=>oferecerApp(tentativa),4000);return}
 const nome=C().name||'a barbearia',podeInstalar=!instalado()&&(pedidoInstalar||(ehIOS&&CEL));
 if(PAINEL){
  if(podeInstalar&&!banVisto('instalar'))return mostraBan('instalar','Instale o app do painel','Abra a agenda em 1 toque e receba cada pedido novo na tela do celular.',pedidoInstalar?'Instalar app':'Como instalar','ban-instalar');
  if(temPush()&&U.push=='off'&&!banVisto('push'))return mostraBan('push','Ative as notificações','O celular avisa cada pedido novo na hora, mesmo se o cliente esquecer de enviar no WhatsApp.','Ativar notificações','ban-push');
  return}
 if(U.step>=4&&U.enviado&&temPush()&&U.push=='off'&&!banVisto('push-cli'))return mostraBan('push-cli','Quer saber quando confirmar?',`Ative o aviso e o celular te avisa quando ${nome} confirmar, e lembra na véspera.`,'Ativar aviso','ban-push');
 if(podeInstalar&&!banVisto('instalar-cli')&&(U.step||1)<=1)return mostraBan('instalar-cli',`Salve ${nome} na tela inicial`,'Marque o próximo corte em 1 toque, sem procurar o link.',pedidoInstalar?'Adicionar':'Como adicionar','ban-instalar')}
Object.assign(ACOES,{
 'ban-nao'(){const b=$('#ban');if(b)banMarca(b.dataset.k);fechaBan();setTimeout(()=>oferecerApp(),6000)},
 async 'ban-instalar'(){const b=$('#ban');if(b)banMarca(b.dataset.k);fechaBan();
  if(pedidoInstalar){const e=pedidoInstalar;pedidoInstalar=null;try{e.prompt();await e.userChoice}catch(x){}setTimeout(()=>oferecerApp(),4000);return}
  abre(`<h2>Adicionar à Tela de Início</h2><ol class="passos-ios"><li>Toque no botão Compartilhar ${I('share')} na barra do Safari.</li><li>Role e toque em <b>Adicionar à Tela de Início</b>.</li><li>Toque em <b>Adicionar</b>. Depois, abra ${PAINEL?'o painel':esc(C().name||'a barbearia')} pelo ícone que apareceu.</li></ol>${PAINEL?'<p class="dica">Pelo ícone, o iPhone também consegue receber as notificações de cada pedido.</p>':''}<div class="fim"><button class="btn" data-a="fecha">Entendi</button></div>`)},
 'ban-push'(){const b=$('#ban');if(b)banMarca(b.dataset.k);fechaBan();ACOES.push(PAINEL?'barbeiro':'cliente')}
});
setTimeout(()=>oferecerApp(),3500);

