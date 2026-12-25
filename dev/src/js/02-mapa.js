/* ---------- mapa: endereço vira ponto ---------- */
const TILES='https://tile.openstreetmap.org/{z}/{x}/{y}.png',TILES_ATR='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>';
let _lf=null;const leaflet=()=>_lf||(_lf=new Promise((ok,nao)=>{if(window.L)return ok(window.L);const c=document.createElement('link');c.rel='stylesheet';c.href='https://unpkg.com/leaflet@1.9.4/dist/leaflet.css';document.head.appendChild(c);const j=document.createElement('script');j.src='https://unpkg.com/leaflet@1.9.4/dist/leaflet.js';j.onload=()=>ok(window.L);j.onerror=()=>{_lf=null;nao(new Error('mapa'))};document.head.appendChild(j)}));
const kmTxt=d=>d==null?'':d<1?Math.round(d*100)*10+' m':d.toFixed(1).replace('.',',')+' km';
function sitLoja(l){const k=hoje(),hh=x=>{const h=l.hours&&l.hours[D(x).getDay()];return Array.isArray(h)?h:null},fd=(x,b)=>(l.fechados||[]).some(f=>f.d==x&&(f.b=='todos'||(b&&f.b==b))),n=agoraMin(),h=hh(k);
 if(h&&!fd(k)&&n>=h[0]&&n<h[1])return l.lunch&&n>=l.lunch[0]&&n<l.lunch[1]?{ab:false,t:'No almoço · volta '+hm(l.lunch[1])}:{ab:true,t:'Aberto agora · fecha '+hm(h[1])};
 for(let i=0;i<8;i++){const x=soma(k,i),q=hh(x);if(!q||fd(x)||(i==0&&n>=q[0]))continue;return{ab:false,t:'Fechado · abre '+(i==0?'hoje':i==1?'amanhã':DSEM[D(x).getDay()])+' '+hm(q[0])}}return{ab:false,t:'Fechado'}}
async function livreLoja(l){const k0=hoje();const{data}=await Store.sb.rpc('horarios_ocupados',{p_slug:l.slug,p_de:k0,p_ate:soma(k0,13)});const oc=data||[],n=agoraMin(),st=l.step||40;
 for(let i=0;i<14;i++){const k=soma(k0,i),h=l.hours&&l.hours[D(k).getDay()];if(!Array.isArray(h)||(l.fechados||[]).some(f=>f.d==k&&f.b=='todos'))continue;const dw=D(k).getDay();
  for(let s=h[0];s+st<=h[1];s+=st){if(i==0&&s<=n+10)continue;if(l.lunch&&s<l.lunch[1]&&s+st>l.lunch[0])continue;
   for(const b of l.barbers||[]){if(Array.isArray(b.dias)&&b.dias.length&&!b.dias.includes(dw))continue;if((l.fechados||[]).some(f=>f.d==k&&f.b==b.id))continue;if(!oc.some(o=>o.barber_id==b.id&&o.day==k&&o.start_min<s+st&&o.start_min+o.dur>s))return(i==0?'hoje':i==1?'amanhã':dataCurta(k))+', '+hm(s)}}}return null}
const estrelas=(n,cls='')=>{const v=Math.round((+n||0)*2)/2;let h='';for(let i=1;i<=5;i++)h+=`<span class="st${v>=i?' on':v>=i-.5?' meia':''}">${I('star')}</span>`;return`<span class="estrelas ${cls}" aria-label="Nota ${String(n).replace('.',',')} de 5">${h}</span>`};
const notaTxt=(n,t)=>t>0?`${estrelas(n)}<b>${String(n).replace('.',',')}</b> <span class="n-tot">(${t} ${t==1?'avaliação':'avaliações'})</span>`:'';
const seloVerif=()=>`<span class="selo-v" title="Barbearia verificada pela DreewSolution">${I('badge-check')}Verificada</span>`;
const infoLoja=(l,st,lv,aqui)=>{const dk=PERTO.pos&&!aqui?l.dist_km:null;l={...l,dist_km:dk};return `<ul class="pi-info">${l.verificada||+l.avaliacoes>0?`<li class="pi-nota">${l.verificada?seloVerif():''}${+l.avaliacoes>0?`<span class="nota-l">${notaTxt(l.nota,+l.avaliacoes)}</span>`:''}</li>`:''}${l.dist_km!=null||l.address?`<li>${I('map-pin')}<span>${l.dist_km!=null?`<b>${kmTxt(l.dist_km)}</b>`:''}${l.dist_km!=null&&l.address?' · ':''}${esc(l.address||'')}</span></li>`:''}<li>${I('clock')}<span class="${st.ab?'ok':'fe'}">${esc(st.t)}</span></li>${l.preco_min!=null?`<li>${I('wallet')}<span>A partir de <b>${brl(l.preco_min)}</b></span></li>`:''}${lv?`<li>${I('calendar-days')}<span>Próximo livre: <b class="ouro">${esc(lv)}</b></span></li>`:''}</ul>`};
const PERTO={pos:null,lojas:[],livre:{},mapa:null,cam:null,eu:null,sel:null,mk:{}};
const lojaSel=()=>PERTO.lojas.find(l=>l.slug==PERTO.sel);
function pertoCartao(){const el=$('#perto-card');if(!el)return;const l=lojaSel();if(!l){el.innerHTML='';el.className='';return}const aqui=l.slug==SLUG;
 el.className='on';el.innerHTML=`<button class="pc-x" data-a="perto-sel" data-v="" aria-label="Fechar">${I('x')}</button><div class="pc-topo"><div class="pi-ic">${I(l.destaque&&!aqui?'crown':'scissors')}</div><div class="pc-nome"><b>${esc(l.name)}</b>${aqui?'<small class="aqui-tag">Você está aqui</small>':l.destaque?'<small class="dest-tag">Destaque</small>':''}</div></div>${infoLoja(l,sitLoja(l),PERTO.livre[l.slug],aqui)}<div class="pc-acoes">${aqui?`<button class="btn peq" data-a="fecha">Continuar marcando aqui</button>`:`<a class="btn peq" href="/${encodeURIComponent(l.slug)}">Ver horários e marcar</a>`}${l.lat!=null?`<a class="btn sec peq" href="https://www.google.com/maps/dir/?api=1&destination=${l.lat},${l.lng}" target="_blank" rel="noopener">${I('map-pin')}Como chegar</a>`:''}</div>`}
function pertoPinos(){const L=window.L;if(!PERTO.mapa||!L)return;PERTO.cam.clearLayers();PERTO.mk={};
 PERTO.lojas.forEach(l=>{if(l.lat==null)return;const aqui=l.slug==SLUG,sel=l.slug==PERTO.sel,top=l.destaque&&!aqui,tam=sel?50:top?44:38;const cls='pino'+(aqui?' aqui':'')+(top?' top':'')+(sel?' sel':'');
  const ic=L.divIcon({className:'',html:`<div class="${cls}" style="width:${tam}px;height:${tam}px">${I(top?'crown':'scissors')}</div>`,iconSize:[tam,tam],iconAnchor:[Math.round(tam*.15),tam]});
  const m=L.marker([l.lat,l.lng],{icon:ic,title:l.name,riseOnHover:true,zIndexOffset:sel?3000:aqui?500:top?1000:0}).on('click',()=>pertoSel(l.slug)).addTo(PERTO.cam);PERTO.mk[l.slug]=m})}
function pertoEnquadra(){const L=window.L;if(!PERTO.mapa||!L)return;const pts=PERTO.lojas.filter(l=>l.lat!=null).map(l=>[l.lat,l.lng]);if(PERTO.pos)pts.push([PERTO.pos.lat,PERTO.pos.lng]);
 const pad=innerWidth<900?[40,40]:[60,60];if(pts.length>1)PERTO.mapa.fitBounds(pts,{padding:pad,maxZoom:15});else if(pts.length)PERTO.mapa.setView(pts[0],15)}
function pertoSel(slug){PERTO.sel=slug||null;pertoPinos();pertoCartao();pertoLista(true);const l=lojaSel();if(l&&l.lat!=null&&PERTO.mapa){const m=PERTO.mapa,z=Math.max(m.getZoom(),15),card=$('#perto-card'),h=card?card.offsetHeight:0;
  const p=m.project([l.lat,l.lng],z).add([0,Math.round(h/2)]);m.flyTo(m.unproject(p,z),z,{duration:.5})}}
function pertoLista(semMapa){const el=$('#perto-lista');if(!el)return;const ls=PERTO.lojas;
 el.innerHTML=ls.length?ls.map(l=>{const aqui=l.slug==SLUG,st=sitLoja(l),lv=PERTO.livre[l.slug];return`<div class="perto-item${aqui?' aqui':''}${l.destaque&&!aqui?' dest':''}${l.slug==PERTO.sel?' sel':''}"><div class="pi-ic" data-a="perto-sel" data-v="${esc(l.slug)}">${I(l.destaque&&!aqui?'crown':'scissors')}</div><div class="pi-txt" data-a="perto-sel" data-v="${esc(l.slug)}" role="button" tabindex="0"><b class="pi-nome">${esc(l.name)}</b>${aqui?'<small class="aqui-tag">Você está aqui</small>':l.destaque?'<small class="dest-tag">Destaque</small>':''}${infoLoja(l,st,lv,aqui)}</div>${aqui?'':`<a class="btn peq" href="/${encodeURIComponent(l.slug)}">Marcar</a>`}</div>`}).join(''):'<p class="dica">Ainda não tem outra barbearia no mapa por aqui.</p>';
 if(!semMapa){pertoPinos();pertoCartao()}}
async function pertoCarrega(){const g=PERTO.pos||(C().geo&&C().geo.lat?C().geo:null);const{data,error}=await Store.sb.rpc('busca_barbearias',g?{p_lat:g.lat,p_lng:g.lng,p_raio_km:60}:{});if(error){toast('Não consegui carregar o mapa agora.');return}PERTO.lojas=data||[];pertoLista();pertoEnquadra();
 PERTO.lojas.slice(0,15).forEach(l=>{if(PERTO.livre[l.slug]!==undefined)return;PERTO.livre[l.slug]=null;livreLoja(l).then(v=>{PERTO.livre[l.slug]=v;pertoLista(true);pertoCartao()}).catch(()=>{})})}

const limpaEnd=a=>String(a||'').replace(/·/g,',').replace(/\s+/g,' ').trim();
async function geoEndereco(addr){const a=limpaEnd(addr);if(!a)return null;
 const tira=t=>String(t||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().trim();
 const nom=async(p,cid)=>{try{const u='https://nominatim.openstreetmap.org/search?format=json&countrycodes=br&limit=5&addressdetails=1&'+new URLSearchParams(p).toString();const j=await(await fetch(u,{headers:{'Accept-Language':'pt-BR'}})).json();for(const x of j||[]){const d=x.address||{};if(cid&&![d.city,d.town,d.municipality,d.village].some(c=>tira(c)==tira(cid)))continue;return{lat:+(+x.lat).toFixed(6),lng:+(+x.lon).toFixed(6)}}}catch(e){}return null};
 const exp=t=>t.replace(/^R\.\s*/i,'Rua ').replace(/^Av\.\s*/i,'Avenida ').replace(/^Al\.\s*/i,'Alameda ').replace(/\bJd\.\s*/gi,'Jardim ').replace(/\bPq\.\s*/gi,'Parque ').replace(/\bVl\.\s*/gi,'Vila ');
 const partes=a.replace(/\d{5}-?\d{3}/,'').split(',').map(x=>x.trim()).filter(Boolean),num=((a.match(/,\s*(\d+)/)||[])[1])||'';
 const m=a.match(/([^,]+?)\s*-\s*([A-Z]{2})\b/);let rua=exp(partes[0]||''),cid=m?m[1].trim():'',uf=m?m[2]:'',bairro='',cepPt=null;
 const cep=(a.match(/\d{5}-?\d{3}/)||[])[0];if(cep){try{const j=await(await fetch('https://brasilapi.com.br/api/cep/v2/'+dig(cep))).json();if(j&&j.city){cid=j.city;uf=j.state||uf;rua=j.street||rua;bairro=j.neighborhood||'';const c=j.location&&j.location.coordinates;if(c&&c.latitude)cepPt={lat:+(+c.latitude).toFixed(6),lng:+(+c.longitude).toFixed(6)}}}catch(e){}}
 let g;
 if(rua&&cid){if(num){g=await nom({street:num+' '+rua,city:cid,state:uf},cid);if(g)return Object.assign(g,{fonte:'endereco'})}
  g=await nom({street:rua,city:cid,state:uf},cid);if(g)return Object.assign(g,{fonte:'rua'});
  g=await nom({q:[rua,bairro,cid,uf].filter(Boolean).join(', ')},cid);if(g)return Object.assign(g,{fonte:'rua'})}
 g=await nom({q:a.replace(/\d{5}-?\d{3}/,'')},cid);if(g)return Object.assign(g,{fonte:'rua'});
 if(bairro&&cid){g=await nom({q:[bairro,cid,uf].join(', ')},cid);if(g)return Object.assign(g,{fonte:'bairro',aprox:true})}
 return cepPt?Object.assign(cepPt,{fonte:'cidade',aprox:true}):null}
const minhaPosicao=()=>new Promise((ok,nao)=>{if(!navigator.geolocation)return nao(new Error('sem_gps'));navigator.geolocation.getCurrentPosition(p=>ok({lat:+p.coords.latitude.toFixed(6),lng:+p.coords.longitude.toFixed(6)}),nao,{enableHighAccuracy:true,timeout:15000,maximumAge:60000})});
async function autoGeo(){try{const c=C();if(!REAL||Store.adminVendo||!c.address||(c.geo&&c.geo.addr==limpaEnd(c.address)))return;if(c.geo&&c.geo.fonte=='gps')return;const g=await geoEndereco(c.address);if(!g)return;await Store.salvaCfg(Object.assign({},C(),{geo:Object.assign(g,{addr:limpaEnd(c.address)})}));if(U.rota=='ajustes')R(true)}catch(e){}}
const ATIVOS=['pendente','confirmado','bloqueado','concluido'];
const STATUS={pendente:['Aguardando','hourglass'],confirmado:['Confirmado','check'],recusado:['Recusado','x'],cancelado:['Cancelado','ban'],concluido:['Atendido','check'],'nao-veio':['Não veio','user-x'],bloqueado:['Bloqueado','lock']};
const pill=st=>`<span class="pill ${st}">${I(STATUS[st][1])}${STATUS[st][0]}</span>`;

