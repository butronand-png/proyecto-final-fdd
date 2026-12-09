# Ataque a Necrópolis — lente: ingeniero

Recomendación: **construir_con_cambios**

## Veredicto

Tal como está escrita, Necrópolis fracasa el día del examen por cuatro razones que medí hoy. Primera: su señal estrella no agrega nada sobre un detector de idioma con una lista de palabras, porque casi todos los zombis conocidos sirven apuestas en indonesio o tailandés, o redirigen a otro dominio, y es ciega ante los zombis en inglés del mismo tema, como tuaw.com. Segunda: el universo recomendado contiene 0.09 % de casos conocidos y la meta de 70 % de precisión no es alcanzable ahí. Tercera: el filtro de inglés, el modelo de texto en inglés y el filtro de respuestas 200 borran a los positivos. Cuarta: la confirmación con la serie de capturas de Wayback rinde al nivel del azar. A eso se suman proveedores que limitan por IP (45 % de errores en el índice de Common Crawl, cortes en rachas de Wayback), una laptop que ya usa casi todo su swap con Docker caído, y una novedad menor a la declarada, porque Wikipedia publica desde hace años una lista de más de 31 mil dominios usurpados. El costo no es el problema: el presupuesto se sostiene con USD 10 a 30 extra de nube. La idea sobrevive si cambia de tesis: usar esa lista como semilla y verdad de terreno, medir cuánta autoridad conservan los muertos y quién los opera, descubrir casos nuevos con un clasificador sobre los vectores y dejar el desacuerdo entre vistas como una ablación. Esa versión cabe en 9 o 10 días, encaja muy bien con el curso y da una demo clara. Los puntajes califican la idea como está; con los cambios estimo factibilidad 6 y demo 7, pero la novedad sigue en 5 o 6. Si la prioridad de André es una idea genuinamente nueva, conviene otra candidata. Si elige esta, las pruebas de semillas y de descubrimiento deciden antes de la noche del 27 de noviembre.

## Puntajes

- novedad_real: 5
- complejidad_tecnica: 8
- factibilidad_en_2_semanas: 4
- ajuste_al_curso: 9
- fuerza_de_la_demo: 5
- conexion_con_la_narrativa: 7
- valor_para_un_usuario_real: 5

## Defectos fatales

### La señal central (desacuerdo entre la vista de enlaces y la de contenido) no puede defenderse como aporte: donde funciona la iguala una línea base de diez líneas, y es ciega en los casos que más importan.

- **Evidencia:** Medí los vecinos de enlaces de 250 dominios usurpados de la lista de Wikipedia y de 250 controles, sobre 12 M de los 52.9 M de hosts. El temor del revisor anterior no se cumple: solo 1.1 % de los 20 vecinos más cercanos son otros dominios usurpados y 2.4 % tienen nombre de apuestas (controles: 0.2 % y 1.3 %). Pero los vecinos tampoco dicen qué era el sitio. Los usurpados .org tienen 42.9 % de vecinos .org contra 41.4 % de los controles vivos, y el coseno medio con los 10 más cercanos es 0.984 en ambos grupos. En 20 vecindarios que leí, ninguno nombra la identidad vieja (un concejo parroquial inglés queda junto a ONG estadounidenses al azar) y 3 o 4 conservan solo idioma o país. La ficha del dataset lo anticipa: macro-F1 de tema 0.388 y precisión de idioma por vecinos 0.455 en hosts de grado 8-16. Del otro lado, abrí 16 dominios usurpados: de los 13 que sirven algo, 10 son apuestas o contenido adulto en indonesio o tailandés y 8 de 16 redirigen a otro dominio. Eso lo detecta un detector de idioma, una lista de palabras y la regla 'redirige a otro dominio'. Dos contraejemplos: tuaw.com aparece en inglés y con el mismo tema en el crawl de 2019 y en el de 2026, así que no hay desacuerdo que medir; y los vecinos de betterthisworld.com son granjas de guest posts (techktimes, apzomedia, metapress), es decir, su identidad nueva.
- **¿Se puede arreglar?** parcial
- **Arreglo:** Quitar H1 como tesis. El detector principal pasa a ser supervisado: hay 17,488 dominios usurpados con vector que sirven de etiquetas positivas (aprendizaje con positivos y no etiquetados, o propagación por vecinos). El desacuerdo entre vistas queda como una variable más y se publica su ablación contra la línea base trivial (idioma, palabras clave y redirección fuera del dominio), salga como salga. La afirmación de novedad se mueve a la medición de autoridad residual.

### El universo recomendado (los 300 mil hosts de mayor centralidad armónica) casi no contiene zombis, y la meta de precisión de 70 % en el top 1,000 es aritméticamente inalcanzable ahí.

- **Evidencia:** Crucé la lista pública de Wikipedia (31,052 dominios usurpados) con el archivo de ranks del mismo grafo de los embeddings. Solo 255 dominios (0.82 %) tienen un host entre los primeros 300 mil; son 278 hosts, el 0.093 % de ese universo. En la banda de 300 mil a 1 millón la densidad es 0.66 %, siete veces mayor. Hasta 1 M hay 4,599 dominios (14.8 %), hasta 8.5 M hay 12,929 (41.6 %), y solo 56.3 % tiene vector. Además, la parte alta está contaminada: de las 12 entradas mejor rankeadas que abrí, al menos 5 son marcas legítimas vivas (emmet.io, unibet.co.uk, zalopay.vn, heathrowexpress.com, tinhte.vn) y una es un cambio de marca legítimo (4-traders.com hacia marketscreener.com). Una precisión de 70 % en el top 1,000 exige 700 positivos verdaderos, y el universo tiene unos 278 conocidos. Con tasa base de 0.1 %, un detector con 80 % de sensibilidad y 1 % de falsos positivos da 7 % de precisión.
- **¿Se puede arreglar?** si
- **Arreglo:** Definir el universo desde las semillas: todos los hosts con vector bajo los dominios usurpados de Wikipedia, controles emparejados por posición de centralidad, y la banda de 300 mil a 2 millones para descubrir casos nuevos. Limpiar a mano las entradas de la lista que caen en el top 100 mil. Reportar precisión por banda y prometer un número solo después del piloto.

### Tres decisiones del diseño eliminan a la clase positiva sin dar error: filtrar por inglés, usar un modelo de texto solo en inglés (bge-small-en) y quedarse con respuestas 200 del subconjunto 'warc' del índice.

- **Evidencia:** En mi muestra en vivo de 16 usurpados, solo uno (tuaw.com) sirve contenido en inglés en su propio dominio. Diez sirven apuestas o contenido adulto en indonesio o tailandés, y al menos 4 de esas páginas declaran lang='en', 'en-GB' o 'en-US' en el HTML, así que el atributo no sirve. Ocho de 16 son redirecciones a otro dominio (por ejemplo, 12metreyachtclub.org hacia un sitio de slots), que en Common Crawl se guardan como registros 3xx fuera del subconjunto 'warc'. En el índice de CC-MAIN-2026-47 encontré la portada de 6 de 20 usurpados cuya consulta respondió (30 %), y 2 de esas 6 eran registros 301, uno hacia tektok777.shop. La muestra es de conveniencia y pequeña; no pude ampliarla a 240 porque el sistema de permisos bloqueó ese comando.
- **¿Se puede arreglar?** si
- **Arreglo:** No filtrar por el idioma del contenido actual (si se quiere acotar a inglés, usar el idioma histórico o el del vecindario). Usar un modelo multilingüe (multilingual-e5-small). Detectar el idioma sobre el texto, no por el atributo lang. Tratar la redirección a otro dominio registrable como señal de primera clase y obtener el estado actual con una descarga directa de solo texto, no con una sola pasada por un crawl mensual.

## Defectos serios

### La confirmación temporal, tal como quedó tras el recorte (solo la serie de capturas de Wayback, sin descargar snapshots), no confirma nada, y el 'antes y después' desde dos crawls de Common Crawl existe para pocos hosts.

- **Evidencia:** Para 24 usurpados y 28 controles emparejados por centralidad calculé la mayor brecha entre capturas mensuales desde 2015. El área bajo la curva es 0.568, casi azar. Una brecha de 12 meses o más aparece en 38 % de los usurpados y 36 % de los controles; una de 24 meses o más, en 8 % y 29 %. El re-registro inmediato no deja brecha, y los digests cambian casi cada mes en cualquier sitio vivo (itam.mx: 117 digests distintos en 293 capturas, con años enteros de 302). En el índice de CC, de 12 usurpados con ambas consultas respondidas, solo 3 tenían portada en 2019 y en 2026.
- **Arreglo:** Confirmar por contenido: estado actual por descarga directa (cadena de redirecciones, idioma, categoría) y un snapshot viejo de Wayback solo para los casos que se muestran, unos 200 a 300. Para el resto, la etiqueta de Wikipedia es la verdad de terreno. La serie de capturas sirve para fechar, no para decidir.

### La novedad es más estrecha de lo que dicen la ficha y la prueba de novedad: ya existe un dataset público y masivo de dominios reutilizados.

- **Evidencia:** La página 'Wikipedia:Long-term abuse/Judi' (atajo WP:JUDI, revisión del 22 nov 2026) lista los dominios usurpados por sitios de apuestas. Extraje 31,052 únicos; la página habla de más de 50,000 a diciembre de 2025 y documenta lotes de bot desde 2021. El texto es CC BY-SA. Esto contradice 'no encontré ningún dataset público etiquetado' y 'la primera estimación abierta'.
- **Arreglo:** Citar WP:JUDI como origen de las etiquetas y como trabajo previo. Lo que sí se puede reclamar: cuánta autoridad conservan esos dominios en el grafo de Common Crawl y por cuánto tiempo, quién los opera (agrupando por destino de redirección) y cuántos casos no listados aparecen por propagación, con precisión medida.

### Los tres proveedores limitan por IP y fallaron durante esta revisión; el lote tomará el triple y la demo en vivo no puede depender de ellos.

- **Evidencia:** data.commoncrawl.org respondió 503 a dos descargas completas del archivo de ranks, a un rango de 12 MB y a 1 de 8 rangos pequeños, mientras 14 descargas salían de la misma máquina. El plan usa un semáforo de 10 a 20 conexiones, justo ese régimen. El servidor de índice index.commoncrawl.org dio 502, 503 o 504 en 46 de 102 consultas (45 %), y las exitosas tardaron 5.5 s de mediana. Wayback CDX respondió bien a 12 consultas seguidas (0.4 a 5.2 s); después, a una consulta cada 3 s y con otros 4 procesos de la misma IP, cortó 19 de 72 conexiones al instante, en rachas de 9, 5 y 4. Hugging Face bajó 994 MB en 37 s estando solo y cayó a 1.4 MB/s con la línea compartida.
- **Arreglo:** Un limitador global por proveedor en Redis, compartido por el worker, la API y las pruebas de desarrollo. Caché persistente y procesamiento archivo por archivo con reanudación. Correr el lote en una máquina de nube en us-east-1. La demo consulta solo datos precalculados; lo único en vivo es la descarga directa del sitio.

### La laptop no aguanta el lote y Docker no funciona hoy.

- **Evidencia:** Durante la revisión: 5.8 de 7.2 GB de swap en uso y 160 MB de RAM libres. El disco libre bajó de 24 a 12 GB en 25 minutos por descargas de otros procesos y terminó en 16 GB. Docker Desktop reporta 'running', pero el motor devuelve error 500 y su disco virtual ya ocupa 13 GB. En PyPI, torch 2.15 para Linux pesa 484 MB (ARM) o 539 MB (x86_64) y declara dependencias de CUDA en Linux, así que 'pip install sentence-transformers' produce una imagen de varios GB.
- **Arreglo:** Reparar o reinstalar Docker el día 0. Correr el lote en una máquina de nube de 16 GB (estimo USD 10 a 30 en dos semanas) y dejar en la laptop solo el perfil de demo, con menos de 1.5 GB de RAM. Usar fastembed (ONNX) o torch desde el índice de CPU. Leer los embeddings en streaming, un shard a la vez, como hice aquí.

### Las preguntas de medición no tienen potencia ni controles: la prevalencia con intervalo, H3 y la comparación de tráfico.

- **Evidencia:** Con 200 etiquetas manuales, si 100 caen en el estrato sin señal y ninguna es positiva, la cota superior al 95 % es 3 %: hasta 9,000 zombis ocultos en 300 mil hosts contra unos cientos detectados. Para H3, con prevalencia de 0.5 % o menos entre los dominios citables, la probabilidad de que 10 citas incluyan un zombi es de 5 % o menos; un panel de 300 prompts da un puñado de eventos y no permite comparar. Emparejar controles solo por centralidad confunde 'zombi' con 'sitio abandonado'. La plantilla de tráfico de DataForSEO en treg trae location_code 2840 (Estados Unidos) e inglés; copiada tal cual, deja en cero a los sitios de apuestas en indonesio y fabrica el hallazgo 'autoridad sin audiencia'. Una sola persona etiqueta, y es quien construye.
- **Arreglo:** Reportar la prevalencia como cota inferior y estimar el recall con una parte de la lista de Wikipedia apartada desde el inicio. Cambiar H3 por dos preguntas con potencia: dosis-respuesta dentro de los usurpados (¿más centralidad heredada predice más tráfico después?) y un estudio de eventos de la posición de centralidad por trimestre. Pedir el tráfico sin país o en los mercados correctos. Doble etiqueta en 50 casos con acuerdo reportado.

### La demo en vivo, como está escrita, falla o no muestra nada.

- **Evidencia:** El cierre (un prompt comercial cuyos dominios citados pasan por el detector) casi nunca citará un zombi (5 % o menos). El dominio que proponga el profesor será legítimo; www.itam.mx está en la posición 1,167,623 de centralidad, fuera de un universo de 300 mil. Las consultas en vivo al índice de CC fallan 45 % de las veces. El paso de matar el worker necesita la cola corriendo contra Wayback, que comparte el límite por IP con la consulta en vivo. Los casos se pudren: de 16 usurpados, 2 ya no resuelven y uno muestra el aviso 'Suspected Phishing' de Cloudflare. Un destino de redirección es un sitio pornográfico en tailandés, y la red del campus puede bloquear esas categorías.
- **Arreglo:** Demo sobre datos precalculados y evidencia guardada (títulos y fechas, nunca la página renderizada). El momento fuerte es el grafo de operadores: un sitio de slots al que apuntan cientos de dominios muertos, con el antes y el después lado a lado. Revisar los casos la noche anterior, llevar hotspot propio y video. La cola del paso de matar el worker debe consumir una fuente que no sea Wayback.

### 'docker compose up' en una máquina limpia no reproduce la parte interesante, y el hosting previsto no sirve.

- **Evidencia:** La documentación actual de Hugging Face dice que los Spaces de Docker requieren plan de pago (PRO), corren un solo Dockerfile (no Compose), tienen disco no persistente y se duermen. La consulta de un dominio nuevo necesita bajar 13 GB de vectores que no se pueden redistribuir. Hay una contradicción interna: el perfil 'demo' necesita la tabla de dominios precalculada dentro del repo, y la mitigación legal dice 'publicar agregados, no listas'. La rúbrica revisa 'que el Compose sea válido y la demo responda, si declaras una'.
- **Arreglo:** Un VPS pequeño con Compose (estimo USD 6 a 24 al mes). El perfil 'demo' carga un volcado de menos de 50 MB con dominios que ya son públicos en Wikipedia, con atribución, más los casos revisados a mano. La API degrada con claridad si faltan llaves o vectores. Declarar la URL en proyecto.yaml solo cuando lleve 48 horas estable.

### Riesgo legal y de doble uso que la ficha no cubre.

- **Evidencia:** La etiqueta de Wikipedia incluye marcas vivas en la parte alta; mostrarlas como 'zombi' es el uso difamatorio que prohíben los términos de Common Crawl. La lista es CC BY-SA: cualquier dataset derivado hereda atribución y la misma licencia, distinta de la Apache-2.0 del código. El pipeline encuentra de paso dominios muertos con centralidad alta que nadie ha reanimado (2 de mis 16); publicarlos ordenados es una lista de compras para quien re-registra dominios, fuera de la línea de alcance. Las páginas incluyen phishing y contenido adulto.
- **Arreglo:** Publicar por nombre solo lo ya listado en Wikipedia y lo revisado a mano. No publicar la clase 'muerto con autoridad' ni un ranking por centralidad. Licenciar los datos como CC BY-SA 4.0 aparte del código. Descargar solo texto dentro del contenedor y nunca abrir esas páginas en un navegador ni proyectarlas.

### El calendario no cierra si el examen cae el 7 de diciembre.

- **Evidencia:** Hoy es 25 de noviembre: quedan 11 días y falta la autorización del profesor. El plan de 14 días gasta los días 3 y 4 en bajar contenido de 300 mil hosts de dos crawls (ya vimos los 503 y la baja cobertura), el día 9 supone 4 a 6 horas para 200 validaciones que a 3 minutos por caso son 10, Docker está caído y la tesis cambia de fondo.
- **Arreglo:** Con el diseño por semillas se elimina la ingesta de 300 mil portadas por dos crawls y se ahorran 3 o 4 días. Orden: puertas el día 1, ranks por trimestre y cola los días 2 y 3, detector y validación los días 4 a 6, API, tablero y despliegue los días 7 y 8, ensayo el 9. Las extensiones entran solo si el examen es después del 12.

## Pruebas antes de comprometerse

- Autorización (26 nov): mandar al profesor un párrafo que diga que el proyecto toca sitios de apuestas y contenido adulto, solo como texto. Se abandona si no autoriza antes del 27 o si objeta el tema.
- Viabilidad de las semillas (2 horas): descarga directa, de solo texto y una petición por host, de los cerca de 17,500 dominios de WP:JUDI que tienen vector, clasificados en redirección a otro dominio, contenido reutilizado en el dominio, estacionado, muerto o restaurado. Se abandona si menos de 40 % sigue sirviendo contenido reutilizado, porque el censo queda vacío.
- Aporte de la señal entre vistas (3 horas): con 300 usurpados y 300 controles emparejados por centralidad, comparar el área bajo la curva del desacuerdo entre vistas contra la línea base de idioma, palabras clave y redirección. Si la mejora es menor a 0.03, H1 sale del título y queda como ablación. No tumba el proyecto, pero sí la afirmación de novedad.
- Descubrimiento (medio día): entrenar un clasificador sobre los vectores con las semillas como positivos, puntuar la banda de 300 mil a 2 millones y revisar por descarga directa los 100 mejores que no están en Wikipedia. Se abandona si la precisión es menor a 30 %: sin descubrimiento el proyecto solo decora una lista ajena y conviene otra candidata.
- Infraestructura (día 0 o 1): Docker reparado y un esqueleto de Compose (api, redis, postgres) arriba con menos de 1.5 GB de RAM; al menos 30 GB libres o una máquina de nube contratada. Si Docker no queda en 2 horas, reinstalar. No es criterio de abandono, pero bloquea todo.
- Presupuesto de Wayback: 200 consultas CDX y 100 snapshots a 12 por minuto desde la red de casa y desde un hotspot. Si falla más de 10 %, Wayback queda solo para precálculo y sale de la demo.
- Solo si se conserva algo de contenido desde Common Crawl: medir con el índice columnar, para 1,000 hosts, qué fracción tiene portada en CC-MAIN-2026-47 buscando por dominio registrable. Con menos de 60 % se usa descarga directa.
- Fecha del examen: confirmarla esta semana. Si es del 7 al 9 de diciembre se aplica el alcance reducido. Si las pruebas de semillas y de descubrimiento fallan para la noche del 27, se abandona Necrópolis.

## Comprobaciones hechas

- Hugging Face: commoncrawl/web-graph-embeddings existe, es público y sin gate, con 14 shards y 13.15 GB. Leí la ficha completa: grado mínimo 8, 'direction-blind', macro-F1 de tema 0.388, precisión de idioma 0.613 en grado 8-16, sin versiones futuras. Bajé un shard: 994 MB en 37 s; las filas van ordenadas por TLD.
- Wikipedia: 155,564 artículos contienen url-status=usurped (API de búsqueda). Bajé 'Wikipedia:Long-term abuse/Judi' (WP:JUDI, revisión del 22 nov 2026, 682 KB) y extraje 31,052 dominios usurpados únicos.
- Cobertura en los embeddings: 17,488 de 31,052 dominios (56.3 %) tienen al menos un host con vector, 23,409 hosts en total. Lo medí leyendo solo las columnas de llaves de los 14 shards con DuckDB, en 41 s.
- Posición de centralidad: crucé la lista con los primeros 8.5 M de hosts del archivo de ranks del grafo nov 2025-ene 2026. Resultado: 255 dominios hasta 300 mil, 4,599 hasta 1 M, 12,929 hasta 8.5 M. Usé una copia en caché que dejó otro revisor en la carpeta temporal compartida; comprobé que sus primeras 434,319 líneas son idénticas, byte a byte, a mi propia descarga.
- Vecinos de enlaces: 250 usurpados y 250 controles (consultas del shard 11, casi todas .org), buscados en 12 M de 52.9 M hosts (shards 11, 0 y 5). Detuve el pase ahí por ancho de banda y disco. Los resultados parciales de otro revisor (shards .com, 24 M de hosts, 400 usurpados y 400 controles emparejados) coinciden: 1.1 % de vecinos usurpados contra 0.4 %.
- Contenido actual: descarga directa de la portada de 16 dominios usurpados (muestra de conveniencia) y de las 12 entradas mejor rankeadas de la lista. No pude ampliar a 240 dominios: el sistema de permisos bloqueó ese comando.
- Wayback CDX: 12 consultas seguidas sin error y luego 72 para la prueba de brecha (52 respondieron, 19 cortes instantáneos en rachas y un 403).
- Índice CDX de Common Crawl: collinfo confirma CC-MAIN-2026-47 como último crawl. Hice 102 consultas de portada (crawls 2026-47 y 2019-51) para 36 usurpados y 15 controles: 45 % de errores de gateway.
- data.commoncrawl.org: los archivos de ranks de hosts (5.57 GB) y de dominios (2.40 GB) existen. Los ranks de dominios por trimestre existen de 2023 a ago-oct 2026 (2.1 a 3.1 GB cada uno, HTTP 200). Observé varios 503 con descargas concurrentes.
- Laptop: 8 GB de RAM, swap de 5.8 de 7.2 GB, disco libre entre 12 y 24 GB durante la revisión, Docker Desktop 'running' con el motor en error 500 y Docker.raw de 13 GB.
- Documentación de Hugging Face Spaces (leída hoy): los Spaces de Docker requieren plan de pago, usan un solo Dockerfile, tienen 16 GB de RAM, 2 vCPU y 50 GB no persistentes, y se duermen.
- PyPI: tamaños y dependencias de torch 2.15.0 en Linux; faiss-cpu tiene ruedas para ARM y x86_64; fastembed es una rueda pura.
- Catálogo de treg, sin llamadas de pago: la estimación masiva de tráfico de DataForSEO cuesta USD 0.01236 por llamada, el país es opcional y la plantilla de ejemplo usa Estados Unidos e inglés.
- Rúbrica del profesor (course/12_proyectos/2_proyecto_final.md en el clon temporal): equipo de 1 o 2, y se revisa que el Compose sea válido y que la demo declarada responda.
- No verifiqué: nada dentro de Docker (el motor está caído), ninguna API de pago, la red del campus, ni los precios de nube y VPS, que son estimaciones mías. Scripts y salidas de mis pruebas quedaron en (tmp)/scratchpad/necro_pm (carpeta temporal).

## Mejor versión

Necrópolis como censo de autoridad residual, con el detector como instrumento y no como tesis.

Alcance: las semillas son los 31,052 dominios que Wikipedia ya marcó como usurpados (17,488 con vector), más controles emparejados por centralidad y la banda de 300 mil a 2 millones para descubrir casos nuevos. Se elimina la ingesta de 300 mil portadas de dos crawls.

Pipeline:
1. Bash y awk en streaming sobre los archivos trimestrales de ranks de Common Crawl (2023 a 2026) para obtener la trayectoria de centralidad de cada dominio.
2. Cola en Redis con limitador por proveedor y workers asyncio que bajan el estado actual como texto: cadena de redirecciones, idioma detectado y categoría con Haiku por lotes.
3. Un pase en streaming por los embeddings para extraer vectores, y un clasificador con positivos y no etiquetados que propone candidatos fuera de Wikipedia. El desacuerdo entre vistas entra como variable, con su ablación publicada.
4. Operadores agrupados por destino de redirección.
5. Tráfico estimado sin restricción de país.
Postgres guarda la evidencia y DuckDB el lote.

Resultado principal: qué fracción de los dominios usurpados conserva centralidad alta y cuántos trimestres después; cuántos operadores concentran qué parte; cuántos casos no listados se descubren y con qué precisión; y si más autoridad heredada predice más tráfico.

Demo, toda sobre datos precalculados: el 'acta de defunción' de un dominio (qué era según el título archivado, qué sirve hoy y a dónde redirige, y su curva de centralidad), el grafo donde cientos de dominios muertos apuntan al mismo sitio de slots, y el worker que se mata y reanuda. El dominio del profesor se consulta con descarga directa y debe dar 'sin cambio'.

Extensión barata y con potencia para la narrativa: preguntar a un motor con búsqueda por la entidad original de 50 zombis de alta centralidad y contar cuántas veces cita el dominio usurpado.
