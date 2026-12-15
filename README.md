# Despiece de taller

App web para sacar el despiece de un mueble, el plan de cortes, los planos de cada pieza con sus medidas, cantos y veta (y del mueble montado, de frente y de lado), los pasos de montaje, las uniones (tornillo, clavo, espiga con cola o galleta con cola, para todo el proyecto o unión por unión) con la ferretería y la cola que hacen falta, la lista para la tienda y el coste. La «Hoja de taller» lo imprime todo o lo guarda en PDF. 

El primer lunes de cada mes llega un recordatorio por Telegram con las fichas de Obramat, Leroy Merlin y Brico Depôt y su último precio, para revisarlos a mano.

- `index.html`: la app. Se publica con GitHub Pages y lee `prices.json`.
- `sw.js`, `manifest.webmanifest` e `icons/`: para instalarla y usarla sin conexión. Si añades archivos que la app necesita, ponlos en la lista de `sw.js` y sube su `VERSION`.
- `vendor/`: three.js (licencia MIT), para la vista 3D.
- `prices.json`: los productos de cada tienda con su precio y la fecha en que se revisó.
- `scripts/recordatorio_precios.py`: manda por Telegram la lista de fichas con su precio y su enlace.
- `.github/workflows/precios.yml`: lo ejecuta los lunes y solo avisa el primero del mes. También puedes lanzarlo a mano.

Además:

- **Retales del taller**: apunta los trozos de barra o tablero que ya tienes y el plan de corte los usa antes de comprar. Al terminar, «Ya lo he cortado» quita los retales usados y apunta los sobrantes aprovechables.
- **Vista 3D** del mueble montado, que se gira con el dedo; «Separar piezas» lo enseña despiezado. Toca una pieza para ver su nombre y medidas.
- **Acabados**: barniz, aceite o pintura y lija según la superficie de las piezas, con su precio.
- **Modo taller**: pantalla con letra grande para marcar cada pieza al cortarla y cada paso o pieza al montarla. Mantiene la pantalla encendida.
- **Etiquetas** para pegar en cada pieza (hojas adhesivas de 70×37 o 105×57 mm, o papel normal).
- **Comparar tiendas**: el proyecto entero en Obramat, Leroy Merlin o Brico Depôt, y elegir una con un botón.
- **Madera de palet**: «Tabla de palet» en la lista de materiales, gratis. Las piezas anchas (una tapa, una balda) salen de varias tablas encoladas y la app cuenta cuántas tablas y palets hacen falta, con consejos (sello HT, clavos, secado).
- **Comprobar antes de comprar**: avisa si una pieza no cabe en el tablero o la barra, si una balda se va a combar, si el mueble puede volcar o si falta algún precio.
- **Herramientas**: en «Mis herramientas» (Diseño) marcas las que tienes de un catálogo de unas 60; cada proyecto saca su lista, añade las que faltan a la lista para la tienda y propone cómo ajustarlo a lo que tienes (otra unión, cortar el tablero en la tienda, alternativas), con el tiempo de corte según tus herramientas.
- **Plantillas a tamaño real**: bisagras de cazoleta, tiradores, esquinas redondeadas e ingletes para imprimir 1:1, con una barra de control de 10 cm.
- **Inventario del taller**: tableros, barras y retales que tienes (se usan antes de comprar), la tornillería y los acabados marcados con «Ya lo tengo» y tus herramientas.
- **Diario del proyecto**: notas, fotos, gasto real y horas, comparados con lo previsto.
- **Calendario**: reparte el trabajo en tus días de taller desde la fecha que elijas, marca las sesiones hechas, dice arriba qué toca hoy y lo exporta al calendario del móvil (.ics).
- **Manos libres** en el modo taller: lee en voz alta el siguiente corte o paso; en Chrome de Android entiende «hecho», «repite», «atrás» y «para».
- **Historial de precios**: cada cambio de precio en `prices.json` se apunta en su `historial` (lo hace `.github/workflows/historial-precios.yml` con `scripts/historial_precios.py`) y, si ha bajado, llega un aviso por Telegram. El recordatorio mensual también enseña lo que ha bajado en el último mes.
- **Instalable y sin conexión**: desde el móvil, «Instalar en el móvil» (en iPhone, Compartir → Añadir a pantalla de inicio). Funciona en el taller sin cobertura con los últimos precios que descargó.

Plantillas: banco de trabajo, estantería, mesa, cajonera, armario con puertas, estantería de garaje, taburete y caja de almacenaje. También puedes describir el mueble (o hacerle una foto) y pedírselo a Claude: en «+ Nuevo», «Copiar instrucciones» prepara el mensaje para pegarlo en claude.ai y la respuesta se pega de vuelta para crear el proyecto. No hace falta clave de API.

Tus piezas y materiales se guardan solo en tu navegador; el repositorio no los guarda. Puedes descargar un proyecto (o una copia de todos) en un archivo `.json` y abrirlo en otro sitio, o compartirlo con un enlace que lleva el proyecto dentro.

## Puesta en marcha (una vez)

1. **Bot de Telegram**
   - En Telegram, habla con **@BotFather**, envía `/newbot` y sigue los pasos. Te dará un *token*.
   - Escribe cualquier cosa a tu bot nuevo.
   - Abre `https://api.telegram.org/bot<TOKEN>/getUpdates` en el navegador y copia el número de `"chat":{"id": ...}`. Ese es tu *chat id*.
2. **Secretos del repositorio**: en *Settings → Secrets and variables → Actions → New repository secret*, crea:
   - `TELEGRAM_TOKEN` con el token del bot
   - `TELEGRAM_CHAT_ID` con tu chat id
3. **GitHub Pages**: en *Settings → Pages*, en *Source* elige *Deploy from a branch*, la rama `main` y la carpeta `/ (root)`. La app quedará en `https://<tu-usuario>.github.io/<repo>/`.
4. **Primera prueba**: en *Actions → Recordatorio de precios → Run workflow*. Te llegará el mensaje a Telegram; si faltan los secretos, el registro lo avisa.

## Añadir o cambiar productos

En `prices.json`, cada material (`pata`, `trav`, `tapa`, `balda`, `rueda`, `melamina`, `dm`, `trasera`, `guias`, `tirador`), la ferretería (`tornillo`, `clavo`, `espiga`, `galleta`, `cola`) y los acabados (`barniz`, `aceite`, `pintura`, `lija`) tienen una lista de ofertas. La app elige la lista por el nombre del material: «Melamina…», «DM…» o «MDF…», un tablero de 5 mm o menos (trasera), «Contrachapado…» (tapa), «OSB…» (balda), «Guías…» y «Tirador». Para añadir otra, copia una entrada, cambia `id`, `tienda`, `producto`, `url` y `precio`. En los tableros indica también `largo` y `ancho` en mm. En la ferretería, `ud` son las unidades del paquete (gramos en la cola), `d` y `l` el diámetro y el largo en mm y `n` el número de galleta: la app elige el paquete más barato de la medida que hace falta. En los acabados, `l` son los litros del bote y `rend` los m² por litro y mano; en la lija, `grano`.

## Revisar los precios

Las tres tiendas bloquean las consultas automáticas (Obramat y Leroy Merlin con DataDome, Brico Depôt con Cloudflare), incluso desde una conexión doméstica, así que los precios se revisan a mano, una vez al mes. El recordatorio de Telegram llega el primer lunes de cada mes (desde *Actions → Recordatorio de precios → Run workflow* se puede lanzar cuando quieras). Cuando llegue:

- Lo más rápido: pide a Claude en el proyecto «actualiza los precios»; los revisa con el navegador de la app de Claude y cambia `prices.json`.
1. Si lo haces tú, abre las fichas del mensaje. Las marcadas con ⏳ llevan más de 30 días sin revisar.
2. Si un precio ha cambiado, pulsa «Editar prices.json» en el mensaje y cambia `precio`. Si quieres que la app enseñe si ha subido o bajado, copia el precio viejo en `precio_anterior`.
3. Pon la fecha de hoy en `comprobado` de esa ficha y en `actualizado` arriba del todo, y guarda (*Commit changes*). La app usa los precios nuevos en cuanto se publica.

### Precios en la app

Cada producto enseña «aprox.» y la fecha en que se miró su precio (en naranja si hace más de 45 días). Con «✎ corregir» se pone el precio que ves en tu tienda: se guarda en ese navegador (`localStorage`, clave `despiece-precios-propios-v1`), se usa en todos los proyectos en lugar del de la lista y va en la «Copia de todos». «Usar el de la lista» lo quita. La app descarga `prices.json` al abrirse, así que una lista nueva llega sin tocar el código.
