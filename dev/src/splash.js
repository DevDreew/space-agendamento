(function(){var s=document.getElementById('splash');if(!s)return;
// Abertura: o cliente vê a animação inteira (1,6 s) quando abre o app; voltando na mesma sessão, entra direto.
// No painel o barbeiro vê a abertura na primeira vez do dia; nas outras vezes do dia entra direto para atender.
var visto=false,hojeVisto=false,painel=/\/painel(\/|$)/.test(location.pathname)||/^\/admin(\/|$)/.test(location.pathname),dia=new Date().toDateString();
try{visto=sessionStorage.getItem('dreew-abertura')=='1';sessionStorage.setItem('dreew-abertura','1')}catch(e){}
try{hojeVisto=painel&&localStorage.getItem('dreew-abertura-dia')==dia;if(painel)localStorage.setItem('dreew-abertura-dia',dia)}catch(e){}
var min=(visto||hojeVisto)?0:1600,t0=performance.now();function tira(){var f=min-(performance.now()-t0);if(f>0)return setTimeout(tira,f);if(s.dataset.fora)return;s.dataset.fora=1;s.classList.add('fora');setTimeout(function(){s.remove()},480)}
if(min==0){s.remove();return}
if(document.readyState=='complete')tira();else addEventListener('load',tira);setTimeout(function(){min=0;tira()},4000)})();
