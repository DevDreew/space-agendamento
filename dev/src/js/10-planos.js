/* ---------- planos do app: Grátis, Solo e Pro ----------
   No banco o Pro se chama 'barbearia' (nome antigo, mantido para não mexer em quem já assina).
   Barbearia nova nasce com status 'gratis' (supabase/024_modo_gratis.sql); as que já existiam não mudam. */
const PLANOS_APP=[
 {id:'gratis',nome:'Grátis',preco:'R$ 0',tem:['Página da barbearia','1 barbeiro','Agenda marcada por você'],falta:['Cliente marcando sozinho','WhatsApp automático']},
 {id:'solo',nome:'Solo',preco:'R$ 69,90',tem:['1 barbeiro','Cliente marca pelo link','Aviso no WhatsApp','Barbearia no mapa','Gráficos e clube']},
 {id:'barbearia',nome:'Pro',preco:'R$ 89,90',tem:['Até 4 barbeiros','Tudo do Solo','Um link por barbeiro','30 dias em destaque no mapa']}];
const nomePlano=id=>(PLANOS_APP.find(p=>p.id==id)||{}).nome||'';
const ehGratis=()=>!!(REAL&&Store.assin&&Store.assin.status=='gratis');
const itensPlano=p=>`<ul>${p.tem.map(t=>`<li>${I('check')}<span>${t}</span></li>`).join('')}${(p.falta||[]).map(t=>`<li class="nao">${I('x')}<span><span class="sr">Não tem: </span>${t}</span></li>`).join('')}</ul>`;
function quadrosPlanos(){return`<div class="quadros">${PLANOS_APP.map(p=>`<article class="quadro${p.id=='barbearia'?' dest':''}"><h3>${p.nome}</h3><p class="qd-p"><b class="num">${p.preco.replace(' ','&nbsp;')}</b>${p.id=='gratis'?'':'<span>/mês</span>'}</p>${itensPlano(p)}${p.id=='gratis'?`<p class="qd-atual">${ehGratis()?'Seu plano hoje':''}</p>`:`<button class="btn${p.id=='barbearia'?'':' sec'} larga" data-a="quer-plano" data-v="${p.id}" aria-label="Testar o plano ${p.nome} por 10 dias grátis">Testar 10 dias</button>`}</article>`).join('')}</div><p class="dica">Você cadastra o cartão e só paga depois dos 10 dias. Cancele antes e não paga nada.</p>`}
const bannerGratis=()=>U.rota=='resultados'?'':U.rota=='ajustes'?`<section class="gratis-aj"><h2>Escolha seu plano</h2>${quadrosPlanos()}</section>`:`<section class="gratis-b"><div><b>Você está no Grátis</b><p>Seus clientes ainda não conseguem marcar pelo link.</p></div><button class="btn" data-a="ver-planos">Testar 10 dias grátis</button></section>`;
const trancado=(t,d)=>`<div class="trancado"><span>${I('lock')}</span><h2>${t}</h2><p>${d}</p><button class="btn" data-a="ver-planos">Ver planos</button></div>`;
/* Ajustes que só servem com o cliente marcando sozinho: no Grátis somem da lista e viram um convite só. */
const SO_PLANO=['Clube de assinatura','Sinal no Pix','Produtos da casa','QR do balcão','Aparecer para clientes perto','Avaliações dos clientes','Tablet no balcão','Lembrete de retorno'];
function ajustesGratis(h){let n=0;const r=h.replace(/<section class="painel"[^>]*><h3>([^<]+)<\/h3>[\s\S]*?<\/section>/g,(m,t)=>SO_PLANO.includes(t.trim())?(n++,''):m);return n?r+trancado('Mais ferramentas nos planos','Mapa, clube de assinatura, produtos, sinal no Pix e QR do balcão.'):r}
