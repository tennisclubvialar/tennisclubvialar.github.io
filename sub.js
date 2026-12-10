/* Pagine interne: menu su telefono e prezzi letti dai dati della bacheca */
(function(){
  var nav=document.querySelector('.nav'),mb=document.querySelector('.nav .menu');
  if(mb)mb.addEventListener('click',function(){var o=nav.classList.toggle('open');mb.setAttribute('aria-expanded',o)});
  var B=(typeof BACHECA!=='undefined')?BACHECA:null; if(!B)return;
  var oggi=new Date().toISOString().slice(0,10);
  var S=(B.slide||[]).filter(function(x){return !x.finoAl||x.finoAl>=oggi});
  function low(s){return String(s||'').toLowerCase()}
  function trova(k,t){return S.find(function(x){return x.fatti&&low(x.kicker).indexOf(low(k))>-1&&(!t||low(x.titolo).indexOf(low(t))>-1)})}
  function esc(s){return String(s==null?'':s).replace(/T\.C\. Vialar/g,'Tennis Club Vialar').replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  document.querySelectorAll('[data-fatti]').forEach(function(el){
    var p=el.getAttribute('data-fatti').split('|'),sl=trova(p[0],p[1]);if(!sl)return;
    var h='';sl.fatti.forEach(function(f){h+='<div class="row"><span>'+esc(f.label)+(f.note?'<small>'+esc(f.note)+'</small>':'')+'</span>'+(f.value?'<b>'+esc(f.value)+'</b>':'')+'</div>'});
    el.innerHTML=h;
    var c=el.parentElement.querySelector('[data-chips]');if(c&&sl.chips)c.innerHTML=sl.chips.map(function(x){return '<span>'+esc(x)+'</span>'}).join('');
  });
})();

/* Video verticali: partono muti quando sono visibili, audio a richiesta */
(function(){
  var vs=document.querySelectorAll('.reel video');if(!vs.length)return;
  function play(v){var r=v.play();if(r&&r.catch)r.catch(function(){})}
  var io='IntersectionObserver' in window?new IntersectionObserver(function(es){es.forEach(function(e){var v=e.target;if(e.isIntersecting){if(!v.dataset.paused)play(v)}else v.pause()})},{threshold:.5}):null;
  vs.forEach(function(v){
    var box=v.parentElement,b=box.querySelector('.reel-snd');
    if(io)io.observe(v);else{v.preload='metadata'}
    box.addEventListener('click',function(e){
      if(b&&b.contains(e.target))return;
      if(v.paused){delete v.dataset.paused;play(v)}else{v.dataset.paused=1;v.pause()}
    });
    if(b)b.addEventListener('click',function(){
      var on=v.muted;vs.forEach(function(o){if(o!==v){o.muted=true;var ob=o.parentElement.querySelector('.reel-snd');if(ob){ob.setAttribute('aria-pressed','false');ob.setAttribute('aria-label','Attiva l’audio')}}});
      v.muted=!on;b.setAttribute('aria-pressed',on?'true':'false');b.setAttribute('aria-label',on?'Disattiva l’audio':'Attiva l’audio');
      if(on){v.currentTime=0;delete v.dataset.paused;play(v)}
    });
  });
})();
