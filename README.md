# Valmiki · un tributo

> वाल्मीकि — *ādikavi*, el primer poeta

Una página para darle las gracias a **Valmiki**, autor del Ramayana, y a **Vyasa**, que le dictó
el Mahabharata a Ganesha.

**Sitio:** https://fabianimv.github.io/valmiki-tribute/

Hermana de [Ganesha · un tributo](https://fabianimv.github.io/ganesha-tribute/). Aquella es una
estampa de color plano y contorno grueso; esta es una acuarela lavada, sin contornos.

## El recorrido

1. **Llegada.** El río Tamasa al amanecer. El botón despierta la vina y el agua.
2. **El hombre del hormiguero.** Al repetir *marā*, las hormigas levantan un montículo hecho de las sílabas म y रा, y a mitad de camino el oído empieza a escuchar *Rāma*.
3. **El dolor que salió en verso.** Las 32 sílabas del primer śloka, largas y breves. Se puede escuchar entero o tocar sílaba por sílaba.
4. **Siete libros.** El Ramayana en siete hojas de palma atadas.
5. **El poeta entra en su poema.** Sita, Lava y Kusha en el ashram.
6. **El que le dictó a Ganesha.** Vyasa y el Mahabharata.
7. **Gracias.** Cada letra de tu mensaje se vuelve una grulla. No se guarda ni se envía.

## Cómo está hecho

Sin frameworks, sin compilación y sin servicios de terceros.

| Archivo | Qué hace |
| --- | --- |
| `pintura/acuarela.py` | Motor de acuarela: pigmento que absorbe luz, borde seco, grano de papel |
| `pintura/figuras.py` | El poeta, Ganesha, Sita, los gemelos, las grullas y los árboles |
| `pintura/escenas.py` | Compone cada pintura y la guarda en `img/` |
| `js/musica.js` | Vina en Ahir Bhairav con frases en el metro del śloka, tambura y río, con Web Audio |
| `js/hormigas.js` | El hormiguero de sílabas |
| `js/grullas.js` | Las grullas en vuelo |
| `js/principal.js` | La interacción |

Para verlo en local: `python3 -m http.server` y abrir http://localhost:8000.

Para volver a pintar: `pip install numpy scipy pillow skia-python` y `python3 pintura/escenas.py`
(o `python3 pintura/escenas.py noche` para una sola).

Funciona con teclado, en móvil y con `prefers-reduced-motion`.
Tipografías: [Gotu](https://github.com/EkType/Gotu) y [Tiro Devanagari Sanskrit](https://github.com/TiroTypeworks/Indigo), ambas con licencia SIL OFL (en `fuentes/`).

## Fuentes

- El río, las grullas, el verso y la visita de Brahma: *Rāmāyaṇa*, Bālakāṇḍa 2.
- Lava y Kusha aprenden el poema: Bālakāṇḍa 4. Nacen en el ashram: Uttarakāṇḍa.
- El bandido y el hormiguero son una leyenda posterior (*Adhyātma Rāmāyaṇa* y otros textos). Muchos devotos de Valmiki no la aceptan.

---

मा निषाद प्रतिष्ठां त्वमगमः शाश्वतीः समाः ।
यत् क्रौञ्चमिथुनादेकमवधीः काममोहितम् ॥
