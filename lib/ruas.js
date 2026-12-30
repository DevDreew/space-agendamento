/* Desenho das ruas do DreewSolution, com as cores da marca. Dados do OpenStreetMap servidos pelo OpenFreeMap.
   Desenha em canvas comum (funciona em PC sem placa de vídeo). Pinos, balões e GPS continuam no Leaflet.
   Se o serviço de ruas não responder, volta sozinho para o mapa de imagens. */
(function(){
const FUNDO='#1b1a17',FONTE='Letra,"Segoe UI",system-ui,sans-serif';
/* espessura cresce com o zoom: pares [zoom, valor] */
const cresce=p=>z=>{if(z<=p[0][0])return p[0][1];for(let i=1;i<p.length;i++)if(z<=p[i][0]){const[a,x]=p[i-1],[b,y]=p[i];return x*Math.pow(y/x,(z-a)/(b-a))}return p[p.length-1][1]};
const nome=f=>String(f.props['name:pt']||f.props.name||'');
const eh=(...c)=>(z,f)=>c.includes(f.props.class);
const estilo=P=>{
 const area=(dataLayer,fill,filter,minzoom)=>({dataLayer,minzoom,filter,symbolizer:new P.PolygonSymbolizer({fill})});
 const linha=(dataLayer,color,larg,filter,minzoom)=>({dataLayer,minzoom,filter,symbolizer:new P.LineSymbolizer({color,width:cresce(larg),lineCap:'round',lineJoin:'round'})});
 const rua=(cor,larg,min,...c)=>linha('transportation',cor,larg,(z,f)=>f.geomType==2&&c.includes(f.props.class),min);
 const txt=(fill,peso,tam,extra)=>Object.assign({labelProps:['name:pt','name'],fill,stroke:FUNDO,width:3.5,font:z=>`${peso} ${cresce(tam)(z)}px ${FONTE}`},extra);
 const nomeRua=(fill,peso,tam,min,rep,...c)=>({dataLayer:'transportation_name',minzoom:min,filter:(z,f)=>c.includes(f.props.class)&&!!nome(f),symbolizer:new P.LineLabelSymbolizer(txt(fill,peso,tam,{position:2,repeatDistance:rep,maxLabelChars:42}))});
 const lugar=(fill,peso,tam,min,max,...c)=>({dataLayer:'place',minzoom:min,maxzoom:max,filter:eh(...c),sort:(a,b)=>(a.rank||99)-(b.rank||99),symbolizer:new P.CenteredTextSymbolizer(txt(fill,peso,tam,{width:4,lineHeight:1.15,maxLineChars:14}))});
 return{
  paintRules:[
   area('landcover','#20251d',eh('wood','grass','farmland')),
   area('park','#232b1f',(z,f)=>f.geomType==3),
   area('landuse','#24221e',eh('school','university','college','hospital','stadium','cemetery','commercial','retail','industrial')),
   area('water','#252c30'),
   linha('waterway','#252c30',[[10,.6],[14,2],[18,8]]),
   area('building','#24221e',null,16),
   rua('#38352f',[[12,.5],[15,1.2],[18,3]],12,'rail','transit'),
   rua('#2d2a26',[[15,.8],[18,3]],15,'path','track'),
   rua('#36332d',[[15,1.4],[18,8]],15,'service'),
   rua('#433f37',[[12,.5],[14,2],[16,6],[18,16]],12,'minor','raceway'),
   rua('#4f4a40',[[10,.6],[14,3.4],[16,8],[18,20]],10,'tertiary'),
   rua('#665f50',[[8,.6],[12,2],[14,4.6],[16,10],[18,23]],0,'primary','secondary'),
   rua('#7d7050',[[6,.7],[12,2.8],[14,5.4],[16,11],[18,25]],0,'motorway','trunk')
  ],
  labelRules:[
   lugar('#ffffff',700,[[5,12],[9,15],[13,22]],4,13,'city'),
   lugar('#ded8cc',600,[[9,12],[13,17]],9,13,'town'),
   lugar('#d6d0c4',600,[[12,12.5],[14,14],[16,18]],12,16,'suburb','quarter','neighbourhood','village','hamlet'),
   nomeRua('#ebe5d8',600,[[13,12],[18,17]],13,420,'motorway','trunk','primary','secondary'),
   nomeRua('#c9c2b4',400,[[14,12],[18,16]],15,320,'tertiary','minor','service'),
   {dataLayer:'poi',minzoom:15,filter:(z,f)=>!!nome(f)&&['railway','bus','hospital','school','college','stadium','town_hall','police','grocery','park','library'].includes(f.props.class)&&(f.props.rank||99)<=(z<16?8:z<17?20:60),sort:(a,b)=>(a.rank||99)-(b.rank||99),
    symbolizer:new P.GroupSymbolizer([new P.CircleSymbolizer({radius:3,fill:'#a79f90',stroke:FUNDO,width:1.5}),new P.OffsetTextSymbolizer(txt('#b3ab9c',400,[[15,12],[18,14]],{offsetX:7,offsetY:4,lineHeight:1.15}))])}
  ]}};
const CRED='<a href="https://openfreemap.org" target="_blank" rel="noopener">OpenFreeMap</a> &copy; <a href="https://www.openmaptiles.org/" target="_blank" rel="noopener">OpenMapTiles</a> &middot; Dados: <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>';
let carga=null;
const motor=()=>carga||(carga=(async()=>{
 const c=new AbortController(),t=setTimeout(()=>c.abort(),8000);
 const [r]=await Promise.all([
  fetch('https://tiles.openfreemap.org/planet',{signal:c.signal}).then(r=>{if(!r.ok)throw new Error('ruas '+r.status);return r.json()}),
  new Promise((ok,nao)=>{const e=document.createElement('script');e.src='lib/protomaps-leaflet-5.1.0.js';e.onload=ok;e.onerror=nao;document.head.appendChild(e)}),
  document.fonts?Promise.all([400,600,700].map(p=>document.fonts.load(p+' 13px Letra'))).catch(()=>{}):0
 ]);clearTimeout(t);
 const url=r.tiles[0];if(!/^https:\/\/tiles\.openfreemap\.org\//.test(url))throw new Error('endereço das ruas');
 return Object.assign({url,maxDataZoom:r.maxzoom||14},estilo(window.protomapsL))})());
const imagens=m=>L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,detectRetina:true,attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).addTo(m);
window.RUAS=m=>{if(window.SEM_MAPA)return;
 motor().then(o=>{m.getContainer().classList.add('ruas');
  window.protomapsL.leafletLayer({sources:{'':{url:o.url,maxDataZoom:o.maxDataZoom,levelDiff:0}},paintRules:o.paintRules,labelRules:o.labelRules,backgroundColor:FUNDO,devicePixelRatio:Math.max(2,Math.min(3,window.devicePixelRatio||1)),maxZoom:19,attribution:CRED,lang:'pt'}).addTo(m)
 }).catch(e=>{document.title='ERRO '+e;imagens(m)})};
})();
