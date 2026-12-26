/* ---------- gráfico de linha ----------
   Um só componente para o painel do dono e o do barbeiro. As linhas andam do valor antigo para o novo
   quando os dados mudam, e o último ponto pulsa enquanto a tela está ao vivo.
   series: [{n:'Pedidos',cor:'var(--ouro)',v:[..],traco:true}] · dias: ['2026-12-01',..] · fmt: como escrever o valor */
var GL={};
const semMov=()=>matchMedia('(prefers-reduced-motion:reduce)').matches;
const glTeto=m=>{if(m<=4)return 4;const p=10**Math.floor(Math.log10(m)),d=m/p;return[1,2,3,4,5,6,8,10].find(x=>x>=d&&(p>1||x%2==0||x==10))*p};
/* curva que nunca passa do valor real (monotônica): entre um dia 0 e outro 0 a linha não inventa barriga */
function glCaminho(v,mx){const n=v.length;if(!n)return'';const X=i=>n==1?100:i/(n-1)*100,Y=k=>100-k/mx*100;if(n==1)return`M0 ${Y(v[0])}L100 ${Y(v[0])}`;
 const h=100/(n-1),d=[],m=[];for(let i=0;i<n-1;i++)d.push((v[i+1]-v[i])/h);m[0]=d[0];m[n-1]=d[n-2];for(let i=1;i<n-1;i++)m[i]=d[i-1]*d[i]<=0?0:2*d[i-1]*d[i]/(d[i-1]+d[i]);
 let s=`M0 ${Y(v[0]).toFixed(2)}`;for(let i=0;i<n-1;i++)s+=`C${(X(i)+h/3).toFixed(2)} ${Y(v[i]+m[i]*h/3).toFixed(2)} ${(X(i+1)-h/3).toFixed(2)} ${Y(v[i+1]-m[i+1]*h/3).toFixed(2)} ${X(i+1).toFixed(2)} ${Y(v[i+1]).toFixed(2)}`;return s}
function grafLinha(id,o){const mx=glTeto(Math.max(1,...o.series.flatMap(s=>s.v))),ant=GL[id],n=o.dias.length,f=o.fmt||nB;
 const mesmo=ant&&ant.chave==o.chave&&ant.o.dias.length==n&&ant.o.series.length==o.series.length;
 const igual=mesmo&&ant.mx==mx&&JSON.stringify(ant.o.series.map(s=>s.v))==JSON.stringify(o.series.map(s=>s.v));
 const de=mesmo?ant.o.series.map(s=>s.v):null,mxDe=mesmo?ant.mx:mx;GL[id]={o,mx,chave:o.chave,sel:mesmo?ant.sel:null};
 const mostra=de&&!igual&&!semMov();if(mostra)requestAnimationFrame(()=>glAnda(id,de,mxDe));
 const V=mostra?de:o.series.map(s=>s.v),M=mostra?mxDe:mx;
 const passo=Math.max(1,Math.ceil(n/5)),d=k=>new Date(k+'T12:00'),rot=k=>`${d(k).getDate()}/${d(k).getMonth()+1}`;
 const tot=s=>s.v.reduce((a,b)=>a+b,0);
 return`<figure class="gl${mesmo||semMov()?'':' gl-novo'}" data-gl="${id}"><ul class="gl-leg">${o.series.map(s=>`<li><i class="${s.traco?'traco':''}" style="--c:${s.cor}"></i><span>${s.n}</span>${o.semTot?'':`<b class="num">${f(tot(s))}</b>`}</li>`).join('')}</ul>
 <div class="gl-corpo"><div class="gl-y num" aria-hidden="true"><span>${f(mx)}</span><span>${f(mx/2)}</span><span>${f(0)}</span></div>
 <div class="gl-area" tabindex="0" role="slider" aria-label="${esc(o.nome)}. Use as setas para ver cada dia" aria-valuemin="0" aria-valuemax="${Math.max(0,n-1)}" aria-valuenow="${n-1}" aria-valuetext="${esc(glTexto(o,n-1,f))}">
 <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path class="gl-g" d="M0 0H100M0 50H100"/><path class="gl-b" d="M0 100H100"/>${o.series.map((s,i)=>`${s.cheia?`<path class="gl-f" data-f="${i}" style="fill:${s.cor}" d="${glCaminho(V[i],M)}L100 100L0 100Z"/>`:''}<path class="gl-l${s.traco?' traco':''}" data-l="${i}" style="stroke:${s.cor}" d="${glCaminho(V[i],M)}"/>`).join('')}</svg>
 ${n?o.series.map((s,i)=>`<i class="gl-p${o.vivo&&!i?' vivo':''}" data-p="${i}" style="--c:${s.cor};left:100%;top:${100-V[i][n-1]/M*100}%"></i>`).join(''):''}<div class="gl-guia" hidden></div><div class="gl-dica" hidden></div></div></div>
 <div class="gl-x num" aria-hidden="true">${o.dias.map((k,i)=>i==n-1||(i%passo==0&&n-1-i>=passo*.7)?`<span style="left:${n==1?100:i/(n-1)*100}%">${rot(k)}</span>`:'').join('')}</div></figure>`}
const glTexto=(o,i,f)=>o.dias[i]?`${new Date(o.dias[i]+'T12:00').toLocaleDateString('pt-BR',{weekday:'long',day:'numeric',month:'long'})}: ${o.series.map(s=>`${s.n} ${f(s.v[i])}`).join(', ')}`:'Sem dados';
function glAnda(id,de,mxDe){const g=GL[id];if(!g)return;const t0=performance.now(),n=g.o.dias.length;
 const quadro=t=>{const el=document.querySelector(`[data-gl="${id}"]`);if(!el||GL[id]!==g)return;const k=Math.min(1,(t-t0)/700),e=1-(1-k)**3,m=mxDe+(g.mx-mxDe)*e;
  g.o.series.forEach((s,i)=>{const v=s.v.map((x,j)=>de[i][j]+(x-de[i][j])*e),c=glCaminho(v,m),l=el.querySelector(`[data-l="${i}"]`),a=el.querySelector(`[data-f="${i}"]`),p=el.querySelector(`[data-p="${i}"]`);if(l)l.setAttribute('d',c);if(a)a.setAttribute('d',c+'L100 100L0 100Z');if(p)p.style.top=100-v[n-1]/m*100+'%'});if(k<1)requestAnimationFrame(quadro)};requestAnimationFrame(quadro)}
function glMostra(a,i){const g=GL[a.closest('[data-gl]').dataset.gl];if(!g)return;const n=g.o.dias.length,f=g.o.fmt||nB;if(!n)return;i=Math.max(0,Math.min(n-1,i));g.sel=i;const x=n==1?100:i/(n-1)*100,gu=a.querySelector('.gl-guia'),di=a.querySelector('.gl-dica');
 gu.hidden=di.hidden=false;gu.style.left=x+'%';di.innerHTML=`<b>${esc(new Date(g.o.dias[i]+'T12:00').toLocaleDateString('pt-BR',{weekday:'short',day:'numeric',month:'short'}))}</b>${g.o.series.map(s=>`<span><i class="${s.traco?'traco':''}" style="--c:${s.cor}"></i>${s.n}<em class="num">${f(s.v[i])}</em></span>`).join('')}`;
 const w=a.clientWidth,l=di.offsetWidth,px=x/100*w;di.style.left=Math.max(0,Math.min(w-l,px+l+16>w?px-l-12:px+12))+'px';a.setAttribute('aria-valuenow',i);a.setAttribute('aria-valuetext',glTexto(g.o,i,f))}
function glEsconde(a){a.querySelector('.gl-guia').hidden=a.querySelector('.gl-dica').hidden=true}
for(const ev of['pointermove','pointerdown'])document.addEventListener(ev,e=>{const a=e.target.closest&&e.target.closest('.gl-area');if(!a)return;const r=a.getBoundingClientRect(),g=GL[a.closest('[data-gl]').dataset.gl];if(g)glMostra(a,Math.round((e.clientX-r.left)/r.width*(g.o.dias.length-1)))});
document.addEventListener('pointerout',e=>{const a=e.target.closest&&e.target.closest('.gl-area');if(a&&e.pointerType=='mouse'&&!a.contains(e.relatedTarget))glEsconde(a)});
document.addEventListener('focusout',e=>{if(e.target.matches&&e.target.matches('.gl-area'))glEsconde(e.target)});
document.addEventListener('keydown',e=>{const a=e.target;if(!a.matches||!a.matches('.gl-area'))return;const g=GL[a.closest('[data-gl]').dataset.gl];if(!g)return;const n=g.o.dias.length-1,s=g.sel==null?n:g.sel,p={ArrowLeft:s-1,ArrowRight:s+1,Home:0,End:n}[e.key];if(p==null)return;e.preventDefault();glMostra(a,p)});

/* ---------- ao vivo no painel do dono: busca de novo a cada 20 s, só com a tela aberta ---------- */
const horaViva=()=>Store.admEm?Store.admEm.toLocaleTimeString('pt-BR'):'';
const seloVivo=()=>`<p class="ao-vivo"><i aria-hidden="true"></i>Ao vivo<span class="num" id="adm-hora">atualizado às ${horaViva()}</span></p>`;
async function admVivo(){if(!REAL||Store.mode!='admin'||document.hidden||Store._vivo||!['inicio','analise'].includes(Store.admAba||'inicio')||dlg().open)return;Store._vivo=1;
 try{const dias=Store.admDias==null?30:Store.admDias,[a,l]=await Promise.all([Store.sb.rpc('admin_analise',{p_dias:dias}),Store.sb.rpc('admin_lojas')]);
  if(a.error||l.error||(Store.admDias==null?30:Store.admDias)!=dias)return;const antes=JSON.stringify([Store.analise,Store.lojas]);Store.analise=a.data;Store.lojas=l.data||[];Store.admEm=new Date();
  if(JSON.stringify([Store.analise,Store.lojas])!=antes&&!dlg().open)R();else{const h=$('#adm-hora');if(h)h.textContent='atualizado às '+horaViva()}
 }catch(e){}finally{Store._vivo=0}}
setInterval(admVivo,20000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)admVivo()});
