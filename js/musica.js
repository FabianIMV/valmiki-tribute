/* Música generativa con Web Audio, sin archivos.
   · Vina: cuerda pulsada (Karplus-Strong) en Ahir Bhairav, un raga de amanecer
   · Las frases siguen el metro del śloka: ocho sílabas largas o breves
   · Tambura de fondo y el río Tamasa */
window.Musica = (function(){
  'use strict';
  var SA = 116.54, PULSO = .34;
  var RAGA = [1, 16/15, 5/4, 4/3, 3/2, 5/3, 16/9];        // Sa re Ga ma Pa Dha ni
  // Mitades de verso: las sílabas 5 a 7 fijan la cadencia, como en el anuṣṭubh
  var METROS = [[2,1,2,2,1,2,2,3], [1,1,2,2,1,2,1,4], [2,2,1,1,1,2,2,3], [2,2,1,2,1,2,1,4]];
  var ctx, salida, bus, eco, sonando = false, reloj = null, tTambura = 0, tFrase = 0, paso = 0, verso = 0, grado = 4, cuerdas = {};

  function iniciar(){
    if(ctx) return true;
    var AC = window.AudioContext || window.webkitAudioContext;
    if(!AC) return false;
    ctx = new AC();
    salida = ctx.createDynamicsCompressor(); salida.threshold.value = -16; salida.ratio.value = 3;
    var g = ctx.createGain(); g.gain.value = 1.25; salida.connect(g); g.connect(ctx.destination);
    eco = ctx.createConvolver(); eco.buffer = sala(3.6);
    var h = ctx.createGain(); h.gain.value = .5; eco.connect(h); h.connect(salida);
    bus = nuevoBus();
    return true;
  }
  function nuevoBus(){ var g = ctx.createGain(); g.gain.value = 0; g.connect(salida); g.connect(eco); return g; }
  function sala(s){
    var n = ctx.sampleRate * s | 0, b = ctx.createBuffer(2, n, ctx.sampleRate);
    for(var c = 0; c < 2; c++){ var d = b.getChannelData(c), y = 0; for(var i = 0; i < n; i++){ y += .45 * ((Math.random()*2 - 1) - y); d[i] = y * Math.pow(1 - i/n, 3); } }
    return b;
  }
  function frec(g){ var o = Math.floor(g / 7); return SA * 2 * RAGA[g - o*7] * Math.pow(2, o); }

  /* cuerda pulsada, calculada una vez por altura */
  function cuerda(f, seg, brillo){
    var k = f.toFixed(1) + brillo; if(cuerdas[k]) return cuerdas[k];
    var sr = ctx.sampleRate, n = sr * seg | 0, b = ctx.createBuffer(1, n, sr), d = b.getChannelData(0);
    var per = sr / f, N = Math.floor(per - .5), fr = per - .5 - N, a = (1 - fr) / (1 + fr);
    var l = new Float32Array(N), y = 0, i, m = 0;
    for(i = 0; i < N; i++){ y += brillo * ((Math.random()*2 - 1) - y); l[i] = y; m += y; }
    for(i = 0; i < N; i++) l[i] -= m / N;
    var per2 = Math.pow(.001, 1 / (f * seg * .9)), ant = 0, ax = 0, ay = 0, p = 0, max = 0;
    for(i = 0; i < n; i++){
      var x = l[p]; d[i] = x;
      var lp = (x + ant) * .5 * per2; ant = x;
      var o = a * lp + ax - a * ay; ax = lp; ay = o;
      l[p] = o; p = (p + 1) % N;
      if(Math.abs(x) > max) max = Math.abs(x);
    }
    for(i = 0; i < n; i++) d[i] *= Math.min(1, (n - i) / 2000) / max;
    return cuerdas[k] = b;
  }
  function pulsar(f, t, vol, dest, o){
    o = o || {};
    var s = ctx.createBufferSource(), g = ctx.createGain(), q = ctx.createBiquadFilter();
    s.buffer = cuerda(f, o.seg || 3.2, o.brillo || .5);
    if(o.desde){ s.playbackRate.setValueAtTime(o.desde / f, t); s.playbackRate.setTargetAtTime(1, t + .05, .045); }
    if(o.oscila) for(var i = 1; i < 7; i++) s.playbackRate.setTargetAtTime(i % 2 ? 1.022 : 1, t + .16 + i * .1, .035);   // gamak
    q.type = 'peaking'; q.frequency.value = 420; q.gain.value = 5; q.Q.value = .8;                                        // caja de madera
    g.gain.value = vol; s.connect(q); q.connect(g); g.connect(dest); s.start(t);
  }

  function rio(){
    var n = ctx.sampleRate * 6, b = ctx.createBuffer(2, n, ctx.sampleRate);
    for(var c = 0; c < 2; c++){
      var d = b.getChannelData(c), y = 0, z = 0;
      for(var i = 0; i < n; i++){ var w = Math.random()*2 - 1; y += .06 * (w - y); z += .004 * (y - z); d[i] = (y - z) * (.7 + .3 * Math.sin(i / n * 6.283 * 3 + c)); }
      for(i = 0; i < 4000; i++) d[i] = d[i] * i/4000 + d[n - 4000 + i] * (1 - i/4000);
    }
    var s = ctx.createBufferSource(); s.buffer = b; s.loop = true; s.loopEnd = (n - 4000) / ctx.sampleRate;
    var g = ctx.createGain(); g.gain.value = .2; s.connect(g); g.connect(bus); s.start();
    bus.rio = s;
  }

  function planificar(){
    var hasta = ctx.currentTime + 1.4;
    while(tTambura < hasta){
      var i = paso++ % 4;
      pulsar([SA * .75, SA, SA, SA * .5][i], tTambura, [.10, .085, .085, .12][i], bus, { seg: 5, brillo: .22 });
      tTambura += [1.2, .95, 1.2, 1.9][i];
    }
    while(tFrase < hasta){
      var metro = METROS[verso % 4], fin = verso % 2;
      metro.forEach(function(d, k){
        var ult = k === 7;
        if(ult && fin) grado = verso % 4 === 3 ? 0 : 4;
        else { grado += [-2, -1, -1, 1, 1, 2, 0][Math.random() * 7 | 0]; grado = Math.max(-3, Math.min(9, grado)); if(grado === 9) grado = 7; }
        var f = frec(grado);
        pulsar(f, tFrase, .15 + (d > 1 ? .05 : 0), bus, { desde: Math.random() < .3 ? frec(grado - 1) : 0, oscila: d > 1 && (((grado % 7) + 7) % 7 === 1 || Math.random() < .25) });
        tFrase += d * PULSO * (.97 + Math.random() * .06);
      });
      tFrase += fin ? 2.6 + Math.random() * 2.5 : .5;
      verso++;
    }
  }

  function reproducir(){
    if(!iniciar()) return false;
    ctx.resume(); if(sonando) return true;
    sonando = true;
    var a = ctx.currentTime + .1;
    rio(); tTambura = a + .6; tFrase = a + 4;
    bus.gain.setValueAtTime(0, a); bus.gain.linearRampToValueAtTime(1, a + 2.5);
    planificar(); reloj = setInterval(planificar, 300);
    return true;
  }
  function pausar(){
    if(!sonando) return;
    sonando = false; clearInterval(reloj);
    var v = bus; v.gain.cancelScheduledValues(ctx.currentTime); v.gain.setTargetAtTime(0, ctx.currentTime, .35);
    setTimeout(function(){ v.rio.stop(); v.disconnect(); }, 2200);
    bus = nuevoBus();
  }
  function atenuar(si){ if(ctx && sonando){ bus.gain.cancelScheduledValues(ctx.currentTime); bus.gain.setTargetAtTime(si ? .28 : 1, ctx.currentTime, .4); } }

  /* sílabas del verso: [{larga, nota}] → tiempos en segundos */
  function recitar(silabas, alTerminar){
    if(!iniciar()) return null;
    ctx.resume(); atenuar(true);
    var g = ctx.createGain(); g.connect(salida); g.connect(eco);
    var t0 = ctx.currentTime, t = t0 + .25, tiempos = [];
    silabas.forEach(function(s, i){
      tiempos.push(t - t0);
      pulsar(frec(s.nota), t, .42, g, { oscila: s.larga && i % 8 === 7, desde: s.larga && i % 3 === 0 ? frec(s.nota - 1) : 0 });
      if(i % 8 === 0) pulsar(SA, t, .2, g, { seg: 5, brillo: .22 });
      t += (s.larga ? 2 : 1) * .26 + (i % 16 === 15 ? .7 : i % 8 === 7 ? .3 : 0);
    });
    return { tiempos: tiempos, fin: t - t0 + .4, detener: function(){ g.gain.setTargetAtTime(0, ctx.currentTime, .06); setTimeout(function(){ g.disconnect(); }, 600); atenuar(false); } };
  }
  function nota(g, vol){ if(iniciar()){ ctx.resume(); pulsar(frec(g), ctx.currentTime + .01, vol || .35, salida); } }

  return { reproducir: reproducir, pausar: pausar, recitar: recitar, nota: nota, activa: function(){ return sonando; } };
})();
