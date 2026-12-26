'use strict';
/* ---------- utilidades ---------- */
const $=s=>document.querySelector(s);
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const I=(n,c='')=>`<svg class="i ${c}" viewBox="0 0 24 24" aria-hidden="true">${ICONS[n]||''}</svg>`;
const hm=m=>String(Math.floor(m/60)).padStart(2,'0')+':'+String(m%60).padStart(2,'0');
const toMin=t=>{const[a,b]=String(t).split(':').map(Number);return a*60+(b||0)};
const brl=n=>{n=+n||0;return'R$\u00a0'+(Math.abs(n-Math.round(n))<.005?Math.round(n).toLocaleString('pt-BR'):n.toLocaleString('pt-BR',{minimumFractionDigits:2,maximumFractionDigits:2}))};
const dur=m=>m<60?m+' min':Math.floor(m/60)+'h'+(m%60?String(m%60).padStart(2,'0'):'');
const pad=n=>String(n).padStart(2,'0');
const K=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
const D=k=>new Date(k+'T12:00:00');
const hoje=()=>K(new Date());
const agoraMin=()=>{const d=new Date();return d.getHours()*60+d.getMinutes()};
const soma=(k,n)=>{const d=D(k);d.setDate(d.getDate()+n);return K(d)};
const diaFalado=k=>D(k).toLocaleDateString('pt-BR',{weekday:'long',day:'numeric',month:'long'});
const semana=k=>D(k).toLocaleDateString('pt-BR',{weekday:'short'}).replace('.','');
const dataCurta=k=>k==hoje()?'hoje':k==soma(hoje(),1)?'amanhã':D(k).toLocaleDateString('pt-BR',{weekday:'short',day:'2-digit',month:'2-digit'}).replace('.','');
const dataLonga=k=>D(k).toLocaleDateString('pt-BR',{weekday:'long',day:'numeric',month:'long'});
const dig=s=>String(s||'').replace(/\D/g,'');
const fone=s=>{const d=dig(s).slice(0,11);if(d.length<3)return d;if(d.length<7)return`(${d.slice(0,2)}) ${d.slice(2)}`;if(d.length<11)return`(${d.slice(0,2)}) ${d.slice(2,6)}-${d.slice(6)}`;return`(${d.slice(0,2)}) ${d.slice(2,7)}-${d.slice(7)}`};
const telZap=t=>{let d=dig(t);if(d.length>=12&&d.startsWith('55'))d=d.slice(2);if(d.length>=11&&d.startsWith('0'))d=d.replace(/^0+/,'');if(d.length==9)d='11'+d;else if(d.length==8&&/^[6-9]/.test(d))d='119'+d;else if(d.length==10&&/^[6-9]/.test(d[2]))d=d.slice(0,2)+'9'+d.slice(2);return d};
const zapOk=t=>/^[1-9][1-9]9\d{8}$/.test(telZap(t));
const CEL=/Android|iPhone|iPad|iPod/i.test(navigator.userAgent)||(navigator.platform=='MacIntel'&&navigator.maxTouchPoints>1);
const semEmoji=t=>String(t).replace(/(?:[\u{1F000}-\u{1FFFF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}\u{23E9}-\u{23FA}][\u{FE0F}\u{200D}]*)+\s?/gu,'');
const ANDROID=/Android/i.test(navigator.userAgent);
// Celular: abre o app do WhatsApp direto (o site do WhatsApp troca emoji por "�"). No Android vai para o WhatsApp comum (não o Business);
// se a pessoa não tiver o comum, cai no site com a mensagem sem emojis. Computador: site do WhatsApp, mensagem sem emojis.
const wa=(tel,txt)=>{const n='55'+telZap(tel),web=`https://api.whatsapp.com/send?phone=${n}&text=${encodeURIComponent(semEmoji(txt))}`;if(!CEL)return web;const q=`send?phone=${n}&text=${encodeURIComponent(txt)}`;return ANDROID?`intent://${q}#Intent;scheme=whatsapp;S.browser_fallback_url=${encodeURIComponent(web)};end`:`whatsapp://${q}`};
/* Compartilhar texto no WhatsApp (sem número): no Android abre o WhatsApp ou o Business, o que estiver instalado. */
const waTexto=txt=>{const web=`https://api.whatsapp.com/send?text=${encodeURIComponent(semEmoji(txt))}`;if(!CEL)return web;const q=`send?text=${encodeURIComponent(txt)}`;return ANDROID?`intent://${q}#Intent;scheme=whatsapp;S.browser_fallback_url=${encodeURIComponent(web)};end`:`whatsapp://${q}`};
const abreZap=(link,jan)=>{if(/^(whatsapp|intent):/.test(link)){if(jan)try{jan.close()}catch(e){}location.href=link}else if(jan){try{jan.location.href=link}catch(e){location.href=link}}else{const w=window.open(link,'_blank');if(!w)location.href=link}};
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="whatsapp:"],a[href^="intent:"]');if(a){e.preventDefault();location.href=a.getAttribute('href')}},true);
const novoId=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,7);

/* ---------- barbearia pelo endereço ---------- */
const SB_URL='https://yxfhlmgxgyystthnfhfd.supabase.co',SB_KEY='sb_publishable_BrrNsjOH5oRuGHHVCEG1mA_aJeX5mbL';
// Endereço digitado de qualquer jeito (maiúscula, acento, espaço) vira o slug certo: "/Barbearia Bryan" -> "barbearia-bryan".
const limpaSlug=x=>String(x||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[\s_.+]+/g,'-').replace(/[^a-z0-9-]/g,'').replace(/-+/g,'-').replace(/^-|-$/g,'');
const PARTES=location.pathname.split('/').filter(Boolean).map(x=>{let v;try{v=decodeURIComponent(x)}catch(e){v=x}return v.toLowerCase()=='index.html'?'index.html':limpaSlug(v)}).filter(Boolean);
const ADMIN=PARTES[0]=='admin';
const PAINEL=PARTES.includes('painel')||ADMIN;
let SLUG=(()=>{const v=PARTES[0]||'';return/^[a-z0-9-]{2,40}$/.test(v)&&v!='painel'&&v!='admin'&&v!='index.html'?v:''})();
// Sem barbearia no endereço: vai para a página inicial com o mapa. Nunca abre uma barbearia por padrão.
if(!SLUG&&!PAINEL&&location.protocol.startsWith('http')&&!/[?&]local=/.test(location.search))location.replace('/buscar');
// Endereço que precisou ser corrigido: mostra o certo na barra.
try{const cru=location.pathname.split('/').filter(Boolean);if(SLUG&&cru[0]&&cru[0]!==SLUG&&!PAINEL)history.replaceState(null,'','/'+[SLUG,...PARTES.slice(1)].join('/')+location.search+location.hash)}catch(e){}
const CHEGOU=PARTES[1]=='chegou';
const BARB_LINK=(PARTES[1]&&PARTES[1]!='painel'&&!CHEGOU)?PARTES[1]:(()=>{try{return new URLSearchParams(location.search).get('b')||''}catch(e){return''}})();
const AGENDAMENTO_TOKEN=(()=>{try{const t=new URLSearchParams(location.search).get('agendamento')||'';return /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(t)?t.toLowerCase():''}catch(e){return''}})();
const REAL=!!(window.supabase&&location.protocol.startsWith('http'));
const nomeDoSlug=s=>s.split('-').filter(Boolean).map(w=>w[0].toUpperCase()+w.slice(1)).join(' ');
/* ---------- configuração padrão ---------- */
const PADRAO={cor:'#d4ab5f',tema:'escuro',logo:'',fachada:'',retorno:21,assinantes:{},planos:[{id:'clube-corte',name:'Clube Corte',price:99,svcs:['corte'],desc:'Corte à vontade no mês'},{id:'clube-completo',name:'Clube Corte e Barba',price:149,svcs:['corte','barba','combo'],desc:'Corte e barba à vontade no mês'}],name:nomeDoSlug(SLUG),address:'Rua Exemplo, 120 · Centro',whatsapp:'11900000000',step:40,lunch:[740,800],
 hours:{0:null,1:[540,1200],2:[540,1200],3:[540,1200],4:[540,1200],5:[540,1200],6:[540,1160]},
 barbers:[{id:'rafael',name:'Rafael',spec:'Degradê e navalhado',active:true},{id:'diego',name:'Diego',spec:'Barba e corte clássico',active:true},{id:'vitor',name:'Vitor',spec:'Luzes e platinado',active:true}],
 services:[{id:'corte',name:'Corte',desc:'Máquina e tesoura, com acabamento',dur:40,price:50},{id:'barba',name:'Barba',desc:'Toalha quente e navalha',dur:40,price:40},{id:'combo',name:'Corte e barba',desc:'O combo da casa',dur:60,price:80},{id:'luzes',name:'Luzes e corte',desc:'Descoloração e corte',dur:80,price:130},{id:'sobrancelha',name:'Sobrancelha',desc:'Limpeza na navalha',dur:40,price:20}]};
