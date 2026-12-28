(function(){
  'use strict';
  var $ = function(i){ return document.getElementById(i); };
  var quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ── música ── */
  function musica(si){
    if(si) si = Musica.reproducir(); else Musica.pausar();
    $('musica').setAttribute('aria-pressed', !!si);
    $('entrar').textContent = si ? 'Silenciar el río' : 'Escuchar el río';
  }
  [$('musica'), $('entrar')].forEach(function(b){ b.addEventListener('click', function(){ musica(!Musica.activa()); }); });

  /* ── cielos ── */
  var chico = innerWidth < 760;
  new Grullas.Cielo($('cieloLlegada'), { grupo: 5, cada: 22, talla: chico ? .32 : .42, alto: chico ? [.42, .47] : [.36, .42] });
  var cielo = new Grullas.Cielo($('cieloGracias'), { grupo: 2, cada: 16, talla: chico ? .62 : 1, alto: chico ? [.70, .76] : [.60, .72] });

  /* ── marā → Rāma ── */
  var N = 13, rezo = $('rezo'), spans = [], paso = 0, turno = 0, bosque = $('bosque'), boton = $('repetir'), estado = 'inicio';
  for(var i = 0; i < N; i++){ var s = document.createElement('span'); s.textContent = i % 2 ? 'rā' : 'ma'; rezo.appendChild(s); spans.push(s); }
  var monte = new Hormiguero($('hormigas'));
  // el oído agrupa primero «ma-rā» y, a mitad de camino, «rā-ma»: las sílabas no cambian
  function marcar(rama){ var a = rama ? 5 : 6; spans.forEach(function(e, k){ e.classList.toggle('on', k === a || k === a + 1); }); $('rezoSentido').textContent = rama ? 'Rāma' : 'marā, «muerto»'; }
  var esRama = false; marcar(false);
  function latir(){
    paso++; if(Musica.activa()) Musica.nota((paso % 2) === (esRama ? 1 : 0) ? 0 : 4, .12);
  }
  monte.alAvanzar = function(p){ var r = p > .5; if(r !== esRama){ esRama = r; marcar(r); } };
  monte.alCubrir = function(){
    clearInterval(turno); estado = 'cubierto'; boton.disabled = true; boton.textContent = 'Pasan los años';
    setTimeout(function(){ bosque.classList.add('fin'); monte.derrumbar(); if(Musica.activa()) [0, 2, 4, 7].forEach(function(n, k){ setTimeout(function(){ Musica.nota(n, .25); }, k * 260); }); }, quieto ? 600 : 1900);
  };
  monte.alTerminar = function(){ estado = 'fin'; boton.disabled = false; boton.setAttribute('aria-pressed', 'false'); boton.textContent = 'Volver a empezar'; $('rezoSentido').textContent = 'Vālmīki, «el del hormiguero»'; };
  boton.addEventListener('click', function(){
    if(estado === 'fin'){ monte.reiniciar(); bosque.classList.remove('fin'); esRama = false; marcar(false); estado = 'inicio'; boton.textContent = 'Repetir la palabra'; return; }
    if(quieto){ esRama = true; marcar(true); bosque.classList.add('fin'); monte.alTerminar(); return; }
    var va = estado !== 'andando'; estado = va ? 'andando' : 'pausa';
    boton.setAttribute('aria-pressed', va); boton.textContent = va ? 'Detenerse' : 'Seguir repitiendo';
    monte.andar(va); clearInterval(turno); if(va) turno = setInterval(latir, 330);
  });

  /* ── el verso ── */
  var VERSO = [
    'मा mā 1 4|नि ni 0 4|षा ṣā 1 5|द da 1 4|प्र pra 0 3|ति ti 1 4|ष्ठां ṣṭhāṃ 1 5|त्व tva 0 4',
    'म ma 0 3|ग ga 0 4|मः maḥ 1 3|शा śā 1 2|श्व śva 0 3|तीः tīḥ 1 2|स sa 0 1|माः māḥ 1 0',
    'यत् yat 1 4|क्रौ krau 1 7|ञ्च ñca 0 6|मि mi 0 5|थु thu 0 6|ना nā 1 5|दे de 1 4|क ka 0 3',
    'म ma 0 4|व va 0 3|धीः dhīḥ 1 2|का kā 1 3|म ma 0 2|मो mo 1 1|हि hi 0 1|तम् tam 1 0'
  ].join('|').split('|').map(function(t){ var p = t.split(' '); return { d: p[0], l: p[1], larga: p[2] === '1', nota: +p[3] }; });
  var agua = $('agua'), canto = null, relojes = [];
  function sonar(b){ b.classList.remove('suena'); void b.offsetWidth; b.classList.add('suena'); }
  VERSO.forEach(function(v){
    var b = document.createElement('button'), d = document.createElement('b'), l = document.createElement('span');
    b.type = 'button'; b.className = v.larga ? 'larga' : 'breve'; d.textContent = v.d; l.textContent = v.l; b.append(d, l);
    b.setAttribute('aria-label', v.l + (v.larga ? ', larga' : ', breve'));
    b.addEventListener('click', function(){ parar(); sonar(b); Musica.nota(v.nota); setTimeout(function(){ if(!canto) b.classList.remove('suena'); }, 900); });
    agua.appendChild(b); v.b = b;
  });
  function parar(){
    relojes.forEach(clearTimeout); relojes = []; if(canto) canto.detener(); canto = null;
    VERSO.forEach(function(v){ v.b.classList.remove('suena'); }); $('cantar').textContent = 'Escuchar el verso';
  }
  $('cantar').addEventListener('click', function(){
    if(canto) return parar();
    parar(); canto = Musica.recitar(VERSO); if(!canto) return;
    $('cantar').textContent = 'Detener';
    canto.tiempos.forEach(function(t, k){ relojes.push(setTimeout(function(){ if(k) VERSO[k - 1].b.classList.remove('suena'); sonar(VERSO[k].b); }, t * 1000)); });
    relojes.push(setTimeout(parar, canto.fin * 1000 + 700));
  });

  /* ── luciérnagas ── */
  for(i = 0; i < 26; i++){
    var f = document.createElement('i');
    f.style.cssText = 'left:' + Math.random() * 100 + '%;bottom:' + (4 + Math.random() * 34) + '%;--x:' + (Math.random() * 120 - 60) + 'px;--y:' + (-Math.random() * 90) + 'px;animation-delay:-' + Math.random() * 7 + 's,-' + Math.random() * 4 + 's';
    $('luciernagas').appendChild(f);
  }

  /* ── la carta ── */
  $('carta').addEventListener('submit', function(e){
    e.preventDefault();
    var m = $('mensaje'), t = m.value.trim(); if(!t){ m.focus(); return; }
    var ms = cielo.soltar(t, m); m.value = '';
    $('cartaEstado').textContent = 'Tus palabras van cruzando el Tamasa.';
    if(Musica.activa()) Array.from(t.replace(/\s/g, '')).slice(0, 40).forEach(function(ch, k){ if(k % 3 === 0) setTimeout(function(){ Musica.nota([0, 2, 4, 5, 7, 9][ch.codePointAt(0) % 6], .1); }, k * 55); });
    setTimeout(function(){ m.placeholder = 'Escribe otro'; }, ms);
  });
})();
