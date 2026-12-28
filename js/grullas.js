/* Grullas en vuelo. Una bandada cruza el cielo; al enviar la carta, cada letra se vuelve una. */
window.Grullas = (function(){
  'use strict';
  function dibujar(c, x, y, s, fase, dir, alfa){
    var a = Math.sin(fase), b = Math.sin(fase - .7);
    c.save(); c.translate(x, y); c.scale(s * dir, s); c.rotate(-.06); c.globalAlpha = alfa;
    c.lineCap = 'round';
    c.strokeStyle = '#7d5552'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(-16, 1); c.quadraticCurveTo(-32, 3, -46, 5); c.stroke();
    function ala(k, color){
      var y1 = -a * 24 * k, y2 = -b * 40 * k - 2;
      c.fillStyle = color; c.beginPath(); c.moveTo(10, -1);
      c.quadraticCurveTo(8, y1 * .8, -2, y1); c.quadraticCurveTo(-10, y2 * .9, -24, y2);
      c.quadraticCurveTo(-22, y1 * .75, -17, y1 * .45); c.quadraticCurveTo(-14, 1, -10, 2); c.closePath(); c.fill();
    }
    ala(.85, '#66788f');
    c.fillStyle = '#dfe6ee'; c.beginPath(); c.moveTo(16, -2); c.quadraticCurveTo(2, -8, -18, 0); c.quadraticCurveTo(-2, 8, 16, 1); c.fill();
    c.strokeStyle = '#dfe6ee'; c.lineWidth = 3.2; c.beginPath(); c.moveTo(13, -1); c.quadraticCurveTo(24, 1, 31, -1); c.stroke();
    c.strokeStyle = '#cf3a24'; c.lineWidth = 3.2; c.beginPath(); c.moveTo(31, -1); c.quadraticCurveTo(38, -3, 43, -3); c.stroke();
    c.strokeStyle = '#4d4a48'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(45, -3); c.lineTo(56, -2); c.stroke();
    ala(1, '#8d9db2');
    c.restore();
  }

  function Cielo(lienzo, opc){
    var c = lienzo.getContext('2d'), W = 0, H = 0, aves = [], letras = [], visible = false, prox = 1.5, ant = 0, pedido = 0;
    var quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
    function medir(){
      var d = Math.min(2, devicePixelRatio || 1); W = lienzo.clientWidth; H = lienzo.clientHeight;
      lienzo.width = W * d; lienzo.height = H * d; c.setTransform(d, 0, 0, d, 0, 0);
      if(quieto) fija();
    }
    function fija(){ c.clearRect(0, 0, W, H); dibujar(c, W * .2, H * opc.alto[0], opc.talla, 1, 1, .9); dibujar(c, W * .2 - 70 * opc.talla, H * opc.alto[0] + 34 * opc.talla, opc.talla, 2, 1, .9); }
    function grupo(){
      var n = opc.grupo, y = H * (opc.alto[0] + Math.random() * (opc.alto[1] - opc.alto[0]));
      for(var i = 0; i < n; i++) aves.push({ x: -60 - Math.ceil(i / 2) * 74 * opc.talla, y: y + Math.ceil(i / 2) * (i % 2 ? -1 : 1) * 27 * opc.talla, v: 46, vy: -4, s: opc.talla * (.92 + Math.random() * .16), f: Math.random() * 6, w: 4.4 + Math.random() * .7 });
    }
    function cuadro(t){
      pedido = 0; var dt = Math.min(.05, (t - ant) / 1000 || 0); ant = t;
      prox -= dt; if(prox < 0){ grupo(); prox = opc.cada + Math.random() * 8; }
      c.clearRect(0, 0, W, H);
      aves = aves.filter(function(a){
        if(a.meta){ a.vx += (a.meta - a.vx) * dt * .8; a.vy += (a.subir - a.vy) * dt * .8; a.x += a.vx * dt; }
        else a.x += a.v * dt;
        a.y += a.vy * dt + Math.sin(a.f * .5) * .15; a.f += a.w * dt; a.edad = (a.edad || 0) + dt;
        dibujar(c, a.x, a.y, a.s, a.f, 1, a.meta ? Math.min(1, a.edad * 1.8) : .95);
        return a.x < W + 90 && a.y > -90;
      });
      letras = letras.filter(function(l){
        l.t += dt; if(l.t < 0){ letra(l, 1, 0); return true; }
        if(l.t > .3 && !l.ave){ l.ave = 1; aves.push({ x: l.x, y: l.y - 16, meta: 60 + Math.random() * 190, subir: -26 - Math.random() * 78, vx: 6, vy: -30, s: opc.talla * (.4 + Math.random() * .5), f: Math.random() * 6, w: 7 + Math.random() * 2 }); }
        letra(l, Math.max(0, 1 - l.t / .7), l.t * 30); return l.t < .7;
      });
      pedir();
    }
    function letra(l, a, sube){ c.globalAlpha = a; c.fillStyle = '#35200f'; c.font = l.fuente; c.fillText(l.c, l.x, l.y - sube); c.globalAlpha = 1; }
    function pedir(){ if(visible && !quieto && !document.hidden && !pedido) pedido = requestAnimationFrame(cuadro); }

    new ResizeObserver(medir).observe(lienzo); medir();
    new IntersectionObserver(function(e){ visible = e[0].isIntersecting; ant = performance.now(); pedir(); }).observe(lienzo);
    document.addEventListener('visibilitychange', function(){ ant = performance.now(); pedir(); });

    /* reparte el texto en renglones sobre el campo y lo suelta letra por letra */
    this.soltar = function(texto, campo){
      var r = campo.getBoundingClientRect(), o = lienzo.getBoundingClientRect(), e = getComputedStyle(campo);
      var tam = parseFloat(e.fontSize), alto = tam * 1.45, fuente = tam + 'px ' + e.fontFamily, renglones = [''], i = 0;
      c.font = fuente;
      texto.split(/\s+/).forEach(function(p){ var u = renglones.length - 1, q = renglones[u] ? renglones[u] + ' ' + p : p; if(c.measureText(q).width > r.width - 40 && renglones[u]) renglones.push(p); else renglones[u] = q; });
      var y0 = r.top - o.top + r.height / 2 - (renglones.length - 1) * alto / 2 + tam * .35;
      renglones.forEach(function(l, k){
        var x = r.left - o.left + r.width / 2 - c.measureText(l).width / 2;
        Array.from(l).forEach(function(ch){ if(ch !== ' ' && ++i) letras.push({ c: ch, x: x, y: y0 + k * alto, t: -.2 - Math.random() * Math.max(2.2, texto.length * .07), fuente: fuente }); x += c.measureText(ch).width; });
      });
      pedir(); return quieto ? 0 : Math.max(2200, texto.length * 70) + 900;
    };
  }
  return { Cielo: Cielo };
})();
