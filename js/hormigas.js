/* El hormiguero: miles de sílabas ma y rā, llevadas por hormigas, cubren al hombre que repite.
   Se dibuja en las coordenadas de la pintura (1800 × 1350). */
window.Hormiguero = function(lienzo){
  'use strict';
  var c = lienzo.getContext('2d'), PW = 1800, PH = 1350, CX = 905, SUELO = 1200, ALTO = 475;
  var W, H, esc, ox, oy, capa = document.createElement('canvas'), cc = capa.getContext('2d');
  var granos = [], puestos = 0, p = 0, hormigas = [], activo = false, caida = null, pedido = 0, ant = 0, yo = this;
  var AZAR = 12345; function az(){ AZAR = (AZAR * 1103515245 + 12345) & 0x7fffffff; return AZAR / 0x7fffffff; }
  // cada montículo: centro, altura y ancho de base
  var CERROS = [[0, 1, 330], [-205, .50, 150], [215, .58, 160], [95, .84, 185], [-105, .76, 190]];
  function dentro(x, y){ return CERROS.some(function(k){ var t = y / (ALTO * k[1]); return t < 1 && Math.abs(x - k[0]) < k[2] * Math.pow(1 - t, .72); }); }
  for(var y = -14; y < ALTO; y += 12.5) for(var x = -340; x < 380; x += 14){
    var gx = x + (az() - .5) * 11, gy = y + (az() - .5) * 10;
    if(dentro(gx, Math.max(0, gy))) granos.push({ x: CX + gx, y: SUELO - gy, o: gy / ALTO + az() * .16 + Math.abs(gx) / 3400, s: 19 + az() * 9, r: (az() - .5) * .9, m: az() < .5, k: az() });
  }
  granos.sort(function(a, b){ return a.o - b.o; });
  var TIERRA = ['#8a5430', '#7b4727', '#99623a', '#6d3d22'], LETRA = ['#f0c890', '#e2ac6c', '#3d1c0e', '#d49a5e'];
  for(var i = 0; i < 80; i++) hormigas.push({ l: i % 2 ? 1 : -1, t: Math.random(), v: .11 + Math.random() * .08, z: Math.random() * 110, a: Math.random(), f: Math.random() * 6 });

  function grano(q, g){
    q.fillStyle = TIERRA[g.k * 4 | 0]; q.beginPath(); q.arc(g.x, g.y, 14.5, 0, 6.3); q.fill();
    q.save(); q.translate(g.x, g.y); q.rotate(g.r); q.fillStyle = LETRA[(g.k * 37 | 0) % 4]; q.font = g.s + 'px Gotu'; q.textAlign = 'center'; q.textBaseline = 'middle';
    q.fillText(g.m ? 'म' : 'रा', 0, 2); q.restore();
  }
  function medir(){
    var d = Math.min(2, devicePixelRatio || 1); W = lienzo.clientWidth; H = lienzo.clientHeight; if(!W) return;
    lienzo.width = capa.width = W * d; lienzo.height = capa.height = H * d;
    esc = Math.max(W / PW, H / PH); ox = (W - PW * esc) / 2; oy = H - PH * esc;
    [c, cc].forEach(function(q){ q.setTransform(d * esc, 0, 0, d * esc, d * ox, d * oy); });
    for(var i = 0; i < puestos; i++) grano(cc, granos[i]);
    pintar(0);
  }
  function borrar(q){ q.save(); q.setTransform(1, 0, 0, 1, 0, 0); q.clearRect(0, 0, lienzo.width, lienzo.height); q.restore(); }
  function hormiga(h, dt){
    if(activo) h.t += h.v * dt; h.f += dt * 16;
    if(h.t > 1){ h.t = 0; h.a = Math.random(); }
    // viene del borde del claro y sube por la ladera hasta la altura ya construida
    var cima = Math.max(.02, p) * ALTO * h.a, k = Math.min(1, h.t / .62), base = 300 * Math.pow(1 - cima / ALTO * .4, 1);
    var x = CX + h.l * (820 - (820 - base) * k), y = SUELO + 14 + h.z * (1 - k * .8);
    if(h.t > .62){ var u = (h.t - .62) / .38, yy = cima * u; y = SUELO + 14 + h.z * .2 * (1 - u) - yy; x = CX + h.l * 330 * Math.pow(Math.max(0, 1 - yy / ALTO), .72) * .94; }
    x += Math.sin(h.f * .13 + h.z) * 7; y += Math.sin(h.f * .19) * 4;
    c.save(); c.translate(x, y); c.scale(-h.l, 1); if(h.t > .62) c.rotate(-.9);
    c.strokeStyle = c.fillStyle = '#2a120a'; c.lineWidth = 1.5; c.beginPath();
    for(var i = -1; i < 2; i++){ var q = Math.sin(h.f + i * 2) * 3; c.moveTo(i * 3, 0); c.lineTo(i * 6 + q, 7); c.moveTo(i * 3, 0); c.lineTo(i * 6 - q, -5); }
    c.moveTo(9, -2); c.lineTo(14, -7); c.stroke();
    c.beginPath(); c.ellipse(-7, 0, 6, 4, 0, 0, 6.3); c.ellipse(0, 0, 3.4, 2.6, 0, 0, 6.3); c.ellipse(7, -1, 3.8, 3.2, 0, 0, 6.3); c.fill();
    c.fillStyle = '#6d2c12'; c.font = '20px Gotu'; c.textAlign = 'center'; c.fillText(h.z > 55 ? 'म' : 'रा', 10, -8); c.restore();
  }
  function pintar(dt){
    borrar(c);
    if(caida){
      caida.t += dt; var t = caida.t;
      caida.g.forEach(function(g){ var u = Math.max(0, t - g.d); if(u > 1.7) return; c.save(); c.globalAlpha = Math.min(1, 1.7 - u); c.translate(g.x + g.vx * u, Math.min(SUELO + 60 + g.k * 60, g.y + g.vy * u + 620 * u * u)); c.rotate(g.r * u * 3); c.translate(-g.x, -g.y); grano(c, g); c.restore(); });
      if(t > 3.4){ caida = null; yo.alTerminar && yo.alTerminar(); }
      return;
    }
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(capa, 0, 0); c.restore();
    if(p > 0 || activo) hormigas.forEach(function(h){ hormiga(h, dt); });
  }
  function cuadro(t){
    pedido = 0; var dt = Math.min(.05, (t - ant) / 1000 || 0); ant = t;
    if(activo){
      p = Math.min(1, p + dt / 15); var n = Math.round(granos.length * p);
      while(puestos < n) grano(cc, granos[puestos++]);
      yo.alAvanzar && yo.alAvanzar(p);
      if(p === 1){ activo = false; yo.alCubrir && yo.alCubrir(); }
    }
    pintar(dt); if(activo || caida) pedir();
  }
  function pedir(){ if(!pedido) pedido = requestAnimationFrame(cuadro); }

  this.andar = function(si){ activo = si; ant = performance.now(); pedir(); };
  this.derrumbar = function(){
    caida = { t: 0, g: granos.map(function(g){ return Object.assign({}, g, { vx: (g.x - CX) * .5 + (Math.random() - .5) * 90, vy: -40 - Math.random() * 90, d: (1 - (SUELO - g.y) / ALTO) * .9 + Math.random() * .25 }); }) };
    borrar(cc); puestos = 0; p = 0; ant = performance.now(); pedir();
  };
  this.reiniciar = function(){ borrar(cc); puestos = 0; p = 0; caida = null; pintar(0); };
  this.progreso = function(){ return p; };
  new ResizeObserver(function(){ if(p || caida) borrar(cc); medir(); }).observe(lienzo); medir();
  if(document.fonts) document.fonts.load("20px Gotu", "मरा");
};
