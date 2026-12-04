# www.sebastiansalinas.cl

Sitio personal de Sebastián Salinas Fuenzalida (español + inglés), publicado en Netlify desde este repositorio.

- `site/` — sitio publicado (HTML, CSS compilado, imágenes, llms.txt, robots.txt, sitemap.xml).
- `content/posts.json` — artículos del blog (fuente de verdad).
- `tools/` — scripts: `build_blog.py` (blog), `make_en.py` (versión en inglés), `publicar.sh` (reconstruye todo), `laminas.js` (carrusel para Instagram).
- `social/<slug>/` — carrusel de cada artículo: `laminas.json` (contenido), `lamina-NN.png` (1080×1350) e `instagram.txt` (texto de la publicación). No se publica en la web.

## Publicar un cambio
1. Editar `site/index.html` (español) o agregar un artículo en `content/posts.json`.
2. Ejecutar `tools/publicar.sh`.
3. Commit + push a `main`: Netlify publica automáticamente en www.sebastiansalinas.cl.

## Reglas de contenido
- No inventar datos: todo hecho debe estar respaldado por documentos o fuentes públicas.
- Blog: análisis propio; citar y enlazar las fuentes; no copiar texto de medios.
- No publicar RUT, domicilios ni datos de clientes.
- Mantener sincronizado el texto visible de las preguntas frecuentes con su JSON-LD.

## Carrusel para Instagram
1. Crear `social/<slug>/laminas.json` con `{"slug": "lamina", "slides": [...]}`. Tipos de lámina: `cover` (eyebrow, title, subtitle), `text` (eyebrow, title, text, bullets, box), `stat` (eyebrow, title, stat, text), `checklist` (eyebrow, title, bullets), `close` (eyebrow, title, text, cta, disclaimer). `"dark": true` usa fondo azul marino; `**texto**` va en negrita. Ver el ejemplo en `social/corte-suprema-clausulas-abusivas-credito-coopelan-nulidad-y-multa/`.
2. Ejecutar `cd tools && npm install && cd .. && node tools/laminas.js social/<slug>/laminas.json social/<slug>` (avisa si una lámina se desborda).
3. Escribir el texto de la publicación en `social/<slug>/instagram.txt`.
