/* ---------- visuais comuns ao painel do barbeiro e ao do dono: anel, colunas e ícone redondo ---------- */
/* taxa de a em b; o anel vazio quer dizer que ainda não houve o que medir */
const pctV=(a,b)=>b?Math.min(100,Math.round(a/b*100)):0;
const anelV=(a,b)=>{const p=pctV(a,b);return`<span class="anel"><svg viewBox="0 0 36 36" aria-hidden="true"><circle class="an-f" cx="18" cy="18" r="15.5"/>${p?`<circle class="an-v" cx="18" cy="18" r="15.5" pathLength="100" stroke-dasharray="${p} 100"/>`:''}</svg><b class="num">${b?p+'%':'–'}</b></span>`};
/* aba: no painel do dono o anel leva para a aba com os detalhes */
const itemAnel=(rot,a,b,sub,aba)=>{const m=`${anelV(a,b)}<span class="an-r">${rot}</span><small>${b?sub:'ainda sem dados'}</small>`;return`<li>${aba?`<button class="an-i" data-a="adm-aba" data-v="${aba}">${m}</button>`:`<div class="an-i">${m}</div>`}</li>`};
const painelAneis=(tit,itens)=>`<section class="painel aneis"><h2>${tit}</h2><ul>${itens.join('')}</ul></section>`;
/* faixa com um anel e uma frase */
const faixaAnel=(a,b,tit,sub)=>`<section class="painel dia-res">${anelV(a,b)}<div><b>${tit}</b><small>${sub}</small></div></section>`;
/* colunas: [{r:'seg',n:3,t:'texto por extenso'}]; a maior fica em destaque */
function colunasMini(it,desc,todos){const mx=Math.max(0,...it.map(x=>+x.n||0)),m=it.findIndex(x=>+x.n==mx);return`<div class="colm" role="img" aria-label="${esc(desc)}: ${esc(it.filter(x=>+x.n).map(x=>x.t).join(', ')||'nenhum')}">${it.map((x,i)=>`<div title="${esc(x.t)}"><i class="${mx&&i==m?'pico':''}" style="height:${+x.n?Math.max(6,Math.round(+x.n/mx*100)):0}%"></i><small>${todos||i%5==0?esc(x.r):''}</small></div>`).join('')}</div>`}
const icR=ic=>`<span class="ic-r" aria-hidden="true">${I(ic)}</span>`;
const AJ_IC={'Divulgue seu link':'share-2','Link para os clientes':'share-2','Seu acesso':'lock','Barbearia':'store','Horário da casa':'clock','Serviços e preços':'scissors','Barbeiros':'users','Dias fechados e folgas':'ban','Sinal no Pix':'wallet','Produtos da casa':'shopping-bag','QR do balcão':'qr-code','Lembrete de retorno':'repeat','Clube de assinatura':'crown','Aparecer para clientes perto':'map-pin','Avaliações dos clientes':'star','Tablet no balcão':'user-check','Aparência':'eye'};
/* minutos marcados e minutos de trabalho no dia, somando os barbeiros que atendem */
function cheioDia(k,pb){const h=horario(k);if(!h)return{o:0,t:0};const l=C().lunch,alm=l?Math.max(0,Math.min(l[1],h[1])-Math.max(l[0],h[0])):0;
 return C().barbers.filter(b=>(pb=='todos'||b.id==pb)&&atende(b.id,k)).reduce((s,b)=>{const t=h[1]-h[0]-alm,o=todos().filter(x=>x.b==b.id&&x.d==k&&ATIVOS.includes(x.st)).reduce((a,x)=>a+x.dur,0);return{o:s.o+Math.min(o,t),t:s.t+t}},{o:0,t:0})}
const horasTxt=m=>{const h=Math.floor(m/60),r=Math.round(m%60);return h?`${h}h${r?pad2(r):''}`:`${r} min`};
const pad2=n=>String(n).padStart(2,'0');
/* quantos dos clientes atendidos já voltaram, têm horário marcado e estão no clube */
function aneisCli(){const l=clientesDados(),v=l.filter(c=>c.vis),f=l.filter(c=>c.fut).length,p=l.filter(c=>c.plano).length,r=v.filter(c=>c.vis>1).length;return l.length?painelAneis('Seus clientes em números',[itemAnel('Voltaram',r,v.length,`${r} de ${v.length} atendidos`),itemAnel('Com horário marcado',f,l.length,`${f} de ${l.length} clientes`),itemAnel('No clube',p,l.length,`${p} de ${l.length} clientes`)]):''}
