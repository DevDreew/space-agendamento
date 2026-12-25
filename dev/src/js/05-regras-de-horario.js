/* ---------- regras de horário ---------- */
const horarioBase=k=>C().hours[D(k).getDay()]||null;
const fechado=(k,b)=>(C().fechados||[]).find(f=>f.d==k&&(f.b=='todos'||(b&&f.b==b)));
const horario=k=>{const f=fechado(k);return f&&f.b=='todos'?null:horarioBase(k)};
const DSEM=['Dom','Seg','Ter','Qua','Qui','Sex','Sáb'];
const atende=(b,k)=>{const x=C().barbers.find(y=>y.id==b);if(x&&Array.isArray(x.dias)&&!x.dias.includes(D(k).getDay()))return false;return!fechado(k,b)};
const ocupado=(b,k)=>{const r=todos().filter(x=>x.b==b&&x.d==k&&ATIVOS.includes(x.st)).map(x=>[x.s,x.s+x.dur]);if(C().lunch)r.push(C().lunch);return r};
const noturno=()=>{const n=C().noturno||{};return{ativo:!!n.ativo,ate:+n.ate||1320,extra:+n.extra||0}};
// Horário noturno: depois do fechamento, só o barbeiro marca, com adicional no valor.
const ehNoturno=(k,t)=>{const n=noturno(),h=horario(k);return n.ativo&&!!h&&t>=h[1]};
const cabeNoturno=(b,k,s,m)=>{const n=noturno(),h=horario(k);if(!n.ativo||!h||!atende(b,k)||s<h[1]||s+m>n.ate)return false;if(k==hoje()&&s<agoraMin()+5)return false;return vagoEm(b,k,s,m)};
const cabe=(b,k,s,m)=>{const h=horario(k);if(!h||!atende(b,k)||s+m>h[1]||s<h[0])return false;if(k==hoje()&&s<agoraMin()+10)return false;return!ocupado(b,k).some(i=>s<i[1]&&s+m>i[0])};
const grade=k=>{const h=horario(k),r=[];if(!h)return r;for(let s=h[0];s<h[1];s+=C().step)r.push(s);return r};
const candidatos=(k,escolha)=>{const h=horario(k);if(!h)return[];const bs=escolha=='any'||!escolha?ativos():ativos().filter(b=>b.id==escolha),c=new Set(grade(k));bs.forEach(b=>ocupado(b.id,k).forEach(i=>{if(i[1]>=h[0]&&i[1]<h[1])c.add(i[1])}));return[...c].sort((a,b)=>a-b)};
// Janelas livres (início mais cedo e mais tarde possíveis) para um serviço de m minutos
const janelas=(k,m,escolha)=>{const h=horario(k);if(!h)return[];const bs=escolha=='any'||!escolha?ativos():ativos().filter(b=>b.id==escolha),o=[];const ini0=k==hoje()?Math.max(h[0],agoraMin()+10):h[0];
 bs.forEach(b=>{if(!atende(b.id,k))return;const oc=ocupado(b.id,k).slice().sort((x,y)=>x[0]-y[0]);let c=ini0;for(const i of oc.concat([[h[1],h[1]]])){const a=Math.max(c,ini0),f=Math.min(i[0],h[1]);if(f-a>=m)o.push({b:b.id,ini:a,ult:f-m,fim:f});c=Math.max(c,i[1])}});
 o.sort((x,y)=>x.ini-y.ini);const u=[];for(const j of o){const l=u[u.length-1];if(l&&j.ini<=l.ult+1){l.ult=Math.max(l.ult,j.ult);l.fim=Math.max(l.fim,j.fim)}else u.push({ini:j.ini,ult:j.ult,fim:j.fim})}return u};
// Horários oferecidos ao cliente: a grade do barbeiro, o encaixe logo depois de cada atendimento
// e o primeiro horário possível de cada janela livre (hoje: agora + 10 min, arredondado para 5 min),
// este só quando não há outro horário a menos de 10 min. Assim não surgem pares como 15:20 e 15:23.
const horariosServico=(k,m,escolha)=>{const ok=t=>!(k==hoje()&&t<agoraMin()+10)&&livresEm(k,t,m,escolha).length;
 const L=[...new Set(candidatos(k,escolha))].filter(ok);
 janelas(k,m,escolha).forEach(j=>{let t=Math.ceil(j.ini/5)*5;if(t>j.ult)t=j.ini;if(!L.includes(t)&&ok(t)&&!L.some(x=>Math.abs(x-t)<10))L.push(t)});
 return L.sort((a,b)=>a-b)};
const livresEm=(k,s,m,escolha)=>(escolha=='any'?ativos():ativos().filter(b=>b.id==escolha)).filter(b=>cabe(b.id,k,s,m));
// Atalhos do início: os mesmos primeiros horários que o cliente vê na tela de horários.
function proximosLivres(q=3){const m=C().step,quem=BARB_LINK&&U.barber&&U.barber!='any'?U.barber:'any',o=[];for(let i=0;i<21&&o.length<q;i++){const k=soma(hoje(),i);for(const t of horariosServico(k,m,quem)){o.push({k,s:t,b:livresEm(k,t,m,quem)[0]});if(o.length>=q)break}}return o}
function proximoLivre(){const m=C().step;for(let i=0;i<21;i++){const k=soma(hoje(),i),t=horariosServico(k,m,'any')[0];if(t!=null)return{k,s:t,b:livresEm(k,t,m,'any')[0]}}return null}
const carga=(b,k)=>todos().filter(x=>x.b==b&&x.d==k&&ATIVOS.includes(x.st)).length;
function aberto(){const h=horario(hoje()),n=agoraMin();if(h&&n>=h[0]&&n<h[1])return[true,'Aberto até '+hm(h[1])];for(let i=0;i<8;i++){const k=soma(hoje(),i),o=horario(k);if(o&&(i>0||n<o[0]))return[false,'Fechado. Abre '+dataCurta(k)+' às '+hm(o[0])]}return[false,'Fechado']}

