# Ataque a Necrópolis — lente: sinodal

Recomendación: **construir_con_cambios**

## Veredicto

Tal como está escrita, y aun con los recortes de factibilidad, Necrópolis no debe construirse. Es un estudio y no un artefacto. Sus tres hipótesis salen circulares (H1), triviales (H2: entre 77 y 89 % del universo ya es 'autoridad sin audiencia') o no medibles (H3: la literatura de 2026 y mi prueba apuntan a cero). La señal que la hacía nueva no pasó la primera prueba con datos reales: los vecindarios están a coseno 0.99 sin tema reconocible y el vector separa zombis de controles con AUROC de 0.58 a 0.68. El contenido que necesita tampoco está en Common Crawl para cuatro de cada cinco zombis conocidos. La novedad declarada también se encoge: Wikipedia mantiene desde 2021 una lista pública de más de 50 mil dominios usurpados que los revisores anteriores no encontraron. Lo que sobrevive es valioso: el fenómeno es real y grande, la plomería funciona en la laptop (barrí los 52.9 M de vectores en una sesión), hay 31 mil etiquetas gratis y casi todos los temas del curso entran de forma natural. Recomiendo construirla solo con cambios de fondo: un auditor de enlaces salientes a dominios usurpados, con WP:JUDI como verdad de terreno, una ablación honesta de las fuentes abiertas y cuatro servicios que André pueda explicar. Con esos cambios estimo factibilidad 6-7, demo 7 y valor de usuario 6-7, pero la novedad se queda en 4-5: sería un buen proyecto de ingeniería con ángulo propio, no un hallazgo nuevo. Si la prioridad es la novedad genuina, conviene otra candidata. Si es entregar un sistema completo con una demo en vivo que aguante preguntas, esta versión sirve, siempre que pasen las puertas 1 a 4 del día 1; la puerta 3 (que sitios reales enlacen a zombis) no la corrí y es la que decide. Los puntajes califican la idea como está propuesta.

## Puntajes

- novedad_real: 4
- complejidad_tecnica: 8
- factibilidad_en_2_semanas: 4
- ajuste_al_curso: 8
- fuerza_de_la_demo: 5
- conexion_con_la_narrativa: 6
- valor_para_un_usuario_real: 4

## Defectos fatales

### La 'vista de contenido' que exige la señal no existe en Common Crawl para cuatro de cada cinco zombis conocidos, y el filtro de inglés del plan elimina a la mitad de los que sí aparecen.

- **Evidencia:** Muestreé 60 dominios de la lista pública WP:JUDI con rank de harmonic centrality (HC) <= 1M (20 del top 300k) y busqué su portada en CC-MAIN-2026-47 (CDX de CC + rango WARC). 37 (62 %) no tienen ninguna captura de la portada (en varios, CC solo guardó robots.txt). 6 (10 %) solo tienen un 3xx hacia otro host (134.122.87.44, nuz.uk.com, eduroam.id, googleping.info, launch360.space). 5 fallaron (503 del WARC, 403 o índice caído). Solo 12 (20 %) tienen portada 200 legible. De esas 12, 6 son apuestas por título (GENGBOLA, BALONTOTO, BRIO4D, MITRA77, SLOTBOM77, Bandarcolok), todas en indonesio: 3 con content_languages solo 'ind' y 3 mixtas ind/eng. Otra conserva título de medio pero trae 17 términos de apuestas en el cuerpo, 1 es spam japonés y 4 son páginas en inglés sin señal. El plan de factibilidad (línea 197 de necropolis.md) filtra 'path /, estado 200, content_languages eng': con eso quedan unas 3 de 60 portadas de apuestas visibles (5 %). El grupo de control quedó inconcluso: el índice de CC se degradó a ~7 s por consulta y solo obtuve 3 controles, los 3 sin portada. Si el hueco es del muestreo de CC en general, también deja sin texto a los 50 vecinos contra los que se compara cada host.
- **¿Se puede arreglar?** si
- **Arreglo:** Sacar el contenido actual por descarga directa (un GET por host, User-Agent honesto, respeto a robots.txt) solo para candidatos y etiquetados, y guardar URL final, título e idioma. Tratar el redirect a otro host y el cambio de idioma como rasgos de primera clase en vez de descartarlos. Quitar el filtro de inglés sobre el contenido actual; si se quiere acotar, filtrar por el idioma de la identidad anterior. Common Crawl queda como caché y como fuente del 'antes'. Hay que declarar el límite del cloaking.

### La señal central no pasó la primera prueba con datos reales: en los zombis conocidos la vista de enlaces casi no codifica la identidad anterior. El 'desacuerdo entre vistas' se reduce entonces a 'la portada es de apuestas', que es un baseline trivial, y los casos difíciles quedan fuera por construcción.

- **Evidencia:** Barrí los 52,913,544 vectores (14 shards, kNN exacto con numpy) para 400 hosts de WP:JUDI y 400 controles emparejados por rank de HC. (a) Los vecinos no están bien definidos: el coseno mediano es 0.992 al vecino 1 y 0.989 al vecino 50, igual que en los controles. (b) En el grueso de los casos los vecinos no reflejan la identidad vieja: airportservicequalityawards.com queda junto a hansmatheson.org, biolabmag.com, thehuntingpartymovie.com y fivbheroes.com; 4321zip.com junto a elephantinvestor.com, mariage-marocain.com y brookdaleinnandspa.com. Solo en hosts de centralidad alta el vecindario es temático (assemblergames.com con hosts de videojuegos, benchmarkreviews.com con tecnología; juicio a ojo sobre nombres de host), y ahí casi no hay zombis conocidos. (c) El vector separa poco: voto kNN AUROC 0.58-0.59; sonda logística con validación cruzada AUROC 0.68 (0.50 con etiquetas permutadas), y parte de eso es el sesgo 'citado en Wikipedia'. (d) El temor de los revisores anteriores no se cumple en esta clase: solo 0.8 % de los vecinos de un zombi tiene nombre de apuestas (0.4 % en controles, 0.7 % de fondo), así que la vista de enlaces tampoco delata al dueño nuevo. El README de CC ya lo anticipaba: tema macro-F1 0.388 y precisión de vecinos para idioma de 0.455 en grado 8-16. Límite de mi prueba: medí los dos insumos, no el score completo, que requiere el texto de unos 20 mil vecinos. Por lógica, además, la señal queda emparedada: el casino sobre un dominio viejo lo detecta un clasificador de contenido, y la PBN que restaura el contenido desde Wayback (práctica descrita en Purchased Fame, según la prueba de novedad) o que solo redirige no genera desacuerdo.
- **¿Se puede arreglar?** parcial
- **Arreglo:** Dejar de vender la señal como tesis. Convertirla en un grupo de rasgos dentro de una ablación supervisada con las etiquetas de WP:JUDI: (a) baseline de contenido actual, (b) más deriva temporal (CC histórico y Wayback), (c) más vista de enlaces. Se reporta el lift de (c) sobre (a)+(b) aunque sea cero. Si se quiere rescatar la versión no supervisada, restringirla a hosts de grado alto y decirlo.

### Las tres hipótesis dan resultados circulares, triviales o imposibles de medir. Es un estudio cuyo titular no se puede leer, y si sale nulo lo que queda ya existe.

- **Evidencia:** H1: la precisión se mide 'tras confirmar con Wayback', con un prior de sumidero comercial dentro del score y un solo anotador que conoce el score. Además el criterio de confirmación falla: de 4 dominios de WP:JUDI que consulté en Wayback CDX, solo 1 muestra brecha de inactividad (4321zip.com, 2017 a 2025); los otros 3 tienen capturas todos los años. La cobertura de Infoblox dice que el actor Sable Squirrel activó 94 % de sus dominios en dos semanas, y el recorte dejó a Wayback sin descargar snapshots. H2: 77.1 % del top 300k de hosts por HC y 89.3 % del top 1M no aparecen en CrUX top-1M; entre los zombis conocidos es 99.4 % (26 de 4,491 presentes). 'Autoridad sin audiencia' describe a casi todo el universo, y además el plan mete 'HC alta sin CrUX' como componente (d) del score y elige el universo por HC. H3: 'cualquiera de las dos respuestas es hallazgo' no es falsable, y la literatura anticipa el nulo. Chen et al. (WWW 2026, arXiv 2603.25500) midieron que los buscadores con LLM bloquean 99.78 % de 1,000 sitios reales de black-hat SEO. Xu et al. (IMC 2026, arXiv 2605.14021) hallaron que las fuentes de AI Overviews son más creíbles que la primera página. Mi sustituto del cierre de la demo: 6 consultas comerciales, 55 dominios citados, 0 zombis (la única coincidencia, gambling.com, es ruido de la lista). Con 200-300 prompts se compararían dos conteos cercanos a cero. Si todo sale nulo, queda un detector de deriva temporal, que es lo que ya hacen otmt, Karma.Domains, SpamZilla y el bot WaybackMedic.
- **¿Se puede arreglar?** parcial
- **Arreglo:** Cambiar hipótesis por entregables medibles: (1) tabla de ablación en etiquetas apartadas (AUROC y precisión@k con IC); (2) prevalencia sobre un marco con sentido y fijado de antemano (enlaces salientes de N sitios nombrados); (3) CrUX y tráfico solo como covariables; (4) H3 fuera, o una diapositiva honesta de 'lo buscamos y casi no aparece'. La confirmación temporal debe comparar contenido antes y después, no buscar brechas.

## Defectos serios

### La afirmación de novedad sigue inflada: ya existe un dataset público mayor que el que la idea promete producir, y H3 ya tiene una medición sistemática cercana.

- **Evidencia:** Wikipedia:Long-term abuse/Judi (WP:JUDI) es una lista curada a mano de dominios expirados usurpados por sitios de apuestas. La página declara 'over 50,000 domains thus far (December 2025)'; de su wikitext (681,702 bytes, una petición) extraje 31,052 dominios únicos. El bot WaybackMedic los procesa por lotes desde 2021 (lote 27: 16,583 dominios y 38,974 páginas editadas). La prueba de novedad afirmó 'no encontré ninguno' para el aporte (4) y solo citó la página Usurpations como fuente de recall. Para H3 dijo que 'solo existe la anécdota de Brockbank', pero existe Chen et al., WWW 2026 (SEO-Bench, 27,000 peticiones a buscadores con LLM). SEO-Bench no tiene los dominios expirados como categoría (sus cinco son semantic confusion, redirection, cloaking, keyword stuffing y link farm), así que el hueco es más angosto, no inexistente.
- **Arreglo:** Reescribir 'qué es nuevo' citando WP:JUDI, EchoLoc y Chen et al. Afirmar solo dos cosas: el primer benchmark abierto que usa WP:JUDI como verdad de terreno para comparar fuentes abiertas, y la ablación de la vista de enlaces de CC. Busqué uso académico de WP:JUDI y no lo hallé (una búsqueda; confianza media).

### El marco muestral 'top 300k por harmonic centrality' deja fuera a casi todos los zombis conocidos, y la centralidad de CC no sirve como medida de autoridad ni para emparejar controles.

- **Evidencia:** Crucé WP:JUDI con los primeros 8,548,449 hosts del archivo de ranks del grafo nov-dic-ene. Solo 246 de 31,052 caen en el top 300k (0.082 % de ese universo), contra 4,491 en el top 1M y 12,648 en el top 8.5M. La curva es casi plana: HC vale 1.7987e7 en el rank 300,000 y 1.7814e7 en el 1,000,000 (1 % de diferencia), así que el corte decide el resultado: pasar de 300k a 1M multiplica por 18 los positivos conocidos. También está contaminada: el rank 843 mundial es soulgurusounds.com (está en WP:JUDI), rodeado de drive-prim.ru, tdedchangair.com y kulturstiftung-masthoff.de. Cerca de 24.8 % del top 300k son subdominios (blogspot 2,341; github.io 1,458) sin 'portada' propia que comparar. Solo 56 % de la lista (17,488 dominios) tiene algún host con vector.
- **Arreglo:** No definir el universo por HC ni reportar 'prevalencia en el top N'. Universo = dominios enlazados desde un corpus nombrado (enlaces externos de Wikipedia y de una lista fija de sitios). HC y PageRank entran como rasgos, no como marco ni como criterio de emparejamiento.

### Es un estudio sobre una foto congelada: lo nuevo no es durable y lo durable no es nuevo.

- **Evidencia:** El README de los embeddings dice 'Transductive... a host absent from the training crawl cannot be embedded', 'One crawl window... a new release means a new space' y 'additional versions are currently not planned'. La parte original caduca con el grafo de nov 2025-ene 2026 y no se puede refrescar. Lo que seguiría funcionando tras la presentación es /domain/{d} sin vista de enlaces: línea de tiempo de Wayback más resumen de LLM, que la propia prueba de novedad identificó con Karma.Domains y SpamZilla. Las métricas de éxito de la ficha son todas de paper (precisión@k, prevalencia con IC, lift). El perfil 'batch' pide 15-20 GB y horas, así que el profesor solo puede correr un visor de resultados precalculados. Las notas del curso dicen: 'Este es un curso sobre construir cosas que funcionan más de una vez' (../notas-clase/1_introduccion.md, línea 165).
- **Arreglo:** Que el artefacto no dependa de los vectores: un servicio que cualquiera corre contra su propio sitio hoy y dentro de un año (auditor de enlaces salientes), con fuentes vivas (descarga directa, Wayback, RDAP y la lista de Wikipedia, que se sigue actualizando). Los embeddings quedan como experimento documentado dentro del repo.

### La demo en vivo tiene sus dos momentos fuertes vacíos y depende de un servicio inestable.

- **Evidencia:** (1) El dominio que proponga el profesor casi seguro es legítimo y, si es .mx o en español, cae fuera del universo (inglés, ~2 M de vectores guardados): la pantalla dirá 'sin cambio' o 'sin vista de enlaces'. (2) El cierre con un prompt comercial dará cero zombis. En mis 6 consultas lo que apareció fue SEO parásito sobre hosts vivos (satellitetoday.com/wp-content/uploads/...casino....html, elite-auto.fr/id/...slot..., texastribune.org 'Essay Observer', jpost.com/special-content, tampabay.com/sponsored). El diseño no lo detecta, porque la portada de esos hosts sí coincide con su vecindario. (3) index.commoncrawl.org es poco fiable: en mi primera corrida, 14 de 22 consultas dieron 'connection refused' y otras 504/502; con 3 s de pausa, 20 de 60 dominios necesitaron reintentos, 2 fallaron tras 4 intentos y la latencia llegó a ~7 s. (4) Preguntas probables sin respuesta preparada: ¿cómo se entrenaron esos embeddings y por qué todos los vecinos están a coseno 0.99?; ¿por qué k=50?; si Wikipedia ya tiene 50 mil, ¿qué hace tu sistema que no haga un grep contra esa lista?; ¿cuántos se te escapan?; ¿por qué FAISS, Redis, Postgres y DuckDB para 1,500 trabajos?; ¿qué pasa cuando el grafo envejezca?
- **Arreglo:** Invertir el papel del sitio que dicta el profesor: que sea la FUENTE de enlaces ('dame un sitio grande y te digo a cuántos dominios reanimados enlaza'), con 10-20 sitios precalculados y caché. Quitar el cierre de citas de LLM. Sacar el CDX de CC de la ruta en vivo. Preparar por escrito la respuesta a cada pregunta de la lista.

### Arquitectura por catálogo para el tamaño real de los datos, en una laptop que ya está al límite.

- **Evidencia:** Mi barrido por fuerza bruta con numpy procesó 4 M de hosts por 800 consultas en ~30 s por shard, con la lectura del Parquet incluida; para 300 k x 128 (77 MB) FAISS no aporta nada. La cola de confirmación son ~1,500 trabajos y el plan pone Redis Streams, Postgres, DuckDB, FAISS y una matriz mapeada a memoria; el threading entra 'si se quiere mostrar'. Durante mi prueba (un proceso Python de ~0.6 GB, con Claude Code y Chrome abiertos y dos descargas en paralelo) la laptop tenía 9.35 GB de swap usados de 11.26 y carga promedio de 6.6-7.0, y un shard pasó de ~30 s a 2.5 min. `docker info` volvió a devolver error 500 hoy. Son 12 o más subsistemas para una persona en 12-14 días que coinciden con exámenes finales, y cada uno es superficie para un 'explícame esto'.
- **Arreglo:** Cuatro servicios que André pueda defender: api, worker, postgres (datos y cola con SELECT ... FOR UPDATE SKIP LOCKED; Redis solo como caché si una medición lo justifica) y web. numpy en lugar de FAISS. El lote pesado, fuera de Docker o en un VPS. Arreglar Docker antes de escribir código. multiprocessing solo donde se mida trabajo de CPU.

### El arreglo que propuso la prueba de novedad (vecindario construido solo con enlaces entrantes) no cabe en el plan ni en el disco.

- **Evidencia:** El índice del release cc-main-2025-26-nov-dec-jan lista las aristas de hosts en 58.2 GiB (144 archivos) y el grafo transpuesto en BVGraph en 18.1 GiB (requiere el framework WebGraph en Java); las aristas de dominios pesan 22.5 GiB. La laptop tuvo entre 13 y 24 GB libres durante esta sesión. La ruta crítica de 14 días no incluye ese paso.
- **Arreglo:** Descartarlo del MVP. Si la ablación muestra que la vista de enlaces aporta, hacerlo después en un VPS, sobre el grafo de dominios y en streaming.

### El usuario declarado no coincide con el fenómeno observado, y las etiquetas gratuitas traen ruido que en una demo pública equivale a señalar negocios vivos.

- **Evidencia:** Las 6 portadas de apuestas que encontré están en indonesio: el comprador de menciones en inglés rara vez se topa con ellas. Quien sí tiene el problema es quien mantiene enlaces: Wikipedia ya opera un bot para esto y otros sitios no tienen nada. La lista WP:JUDI incluye sitios legítimos (gambling.com, unibet.co.uk, heathrowexpress.com, vietinbank.vn, zalopay.vn), y 4 de 12 portadas legibles de dominios listados son sitios en inglés sin señal (por ejemplo thezimbabwemail.com y chestercountymoms.com). Un detector entrenado o validado con esa lista sin reconfirmar llamaría 'zombi' a un negocio activo, y los Terms of Use de CC prohíben el uso difamatorio.
- **Arreglo:** Usuario principal: webmasters y mantenedores de sitios con muchos enlaces salientes (universidades, medios, gobierno, wikis). Cada etiqueta se reconfirma con evidencia propia antes de entrenar o mostrar. En pantalla solo van casos revisados a mano y con lenguaje de 'cambio de identidad'.

## Pruebas antes de comprometerse

- Puerta 1, etiquetas y contenido (3 h): bajar WP:JUDI (una petición), tomar 300 positivos y 300 negativos citados en Wikipedia y hacer descarga directa de la portada. Se abandona la lista como verdad de terreno si menos de 50 % de los positivos muestra hoy un cambio de identidad comprobable (apuestas, redirect a otro host o cambio de idioma).
- Puerta 2, la señal (medio día): con al menos 2,000 hosts de WP:JUDI con vector y negativos emparejados (mismo rank y también citados en Wikipedia), comparar en datos apartados el baseline de contenido, más deriva temporal, más vista de enlaces. Si la vista de enlaces agrega menos de 0.03 de AUROC y menos de 5 puntos de precisión@100, pasa a apéndice y deja de ser la tesis. Punto de partida que medí: sonda sobre el vector solo, AUROC 0.68.
- Puerta 3, la demo (2 h): elegir 10 sitios grandes y viejos (5 mexicanos), rastrear hasta 300 páginas de cada uno, extraer los dominios externos y cruzarlos con la lista más una verificación directa. Si menos de 4 de 10 enlazan a un dominio usurpado confirmado, la demo no impresiona: se abandona Necrópolis y se elige otra candidata. Esta puerta no la corrí.
- Puerta 4, infraestructura (1 h): reparar Docker (hoy `docker info` da error 500) y levantar api + worker + postgres + web con menos de 3 GB de RAM mientras Claude Code está abierto. Si al final del día 1 no levanta, se pasa a un VPS; si tampoco, se abandona, porque la rúbrica exige Compose.
- Puerta 5, autorización: mandar al profesor un párrafo con la versión reformulada (artefacto = auditor de enlaces; sin promesa de H3) y preguntar si acepta que la demo nombre dominios de terceros. Si pide una herramienta y no un estudio, y la versión reformulada no lo convence, cambiar de candidata.
- Solo si se quiere conservar H3: correr 30 prompts comerciales en un motor con citas. Si aparecen menos de 3 zombis confirmados entre los dominios citados, H3 y el cierre de la demo se eliminan. Mi sustituto dio 0 de 55.

## Comprobaciones hechas

- Leí completa la ficha sintesis/candidatas/necropolis.md (304 líneas), el índice de la investigación y las notas de fusión.
- WP:JUDI: descargué el wikitext de Wikipedia:Long-term abuse/Judi (681,702 bytes). La página declara más de 50,000 dominios usurpados a diciembre de 2025; extraje con regex 31,052 dominios únicos (15,881 .com; 5,295 .org; 3,075 .uk). Los revisores anteriores no la habían encontrado.
- Ranks de hosts de Common Crawl (grafo nov-dic-ene): bajé por rango los primeros 230 MB (8,548,449 hosts) y los crucé con WP:JUDI. Resultado: 246 dominios en el top 300k, 4,491 en el top 1M y 12,648 en el top 8.5M. HC casi plana entre los ranks 300k y 1M (1 % de diferencia). El rank 843 es un dominio de la lista.
- CrUX top-1M (CSV de zakird): 77.1 % del top 300k por HC y 89.3 % del top 1M están ausentes; de los zombis conocidos con HC <= 1M, 26 de 4,491 están presentes.
- Embeddings de CC: leí el README y los pies de los 14 Parquet, y barrí en streaming los 52,913,544 vectores con numpy (kNN exacto, k=50) para 400 hosts de WP:JUDI y 400 controles emparejados por rank. Resultado: coseno mediano 0.992 al vecino 1 y 0.989 al vecino 50; vecinos con nombre de apuestas 0.8 % contra 0.4 % (fondo 0.7 %); voto kNN AUROC 0.58-0.59; 17,488 dominios de la lista (56 %) tienen algún host con vector.
- Sonda logística sobre el vector de 128 dimensiones (400 contra 400, validación cruzada de 5 pliegues): AUROC 0.68; con etiquetas permutadas, 0.50; usando solo el rank de HC, 0.50.
- Contenido en CC-MAIN-2026-47 para 60 dominios de WP:JUDI con HC <= 1M (CDX de CC + rango WARC): 37 sin captura de portada, 6 solo redirect, 12 con portada 200 legible (6 de apuestas, todas en indonesio) y 5 fallos. El grupo de control quedó inconcluso (3 dominios, los 3 sin portada) porque el índice se degradó.
- Fiabilidad de index.commoncrawl.org: 14 de 22 consultas con 'connection refused' o 5xx en la primera corrida; después, 36 reintentos en 60 dominios y ~7 s por consulta.
- Wayback CDX para 4 dominios de la lista: responde en 0.5-1.7 s; solo 1 de 4 muestra brecha de inactividad.
- Literatura: API de arXiv (10 consultas) y 9 búsquedas web. Encontré Chen et al., WWW 2026 (arXiv 2603.25500), leído en su versión HTML hasta el carácter 100,000; Xu et al., IMC 2026 (arXiv 2605.14021) y Allaham y Diakopoulos (arXiv 2605.23684), solo por abstract. No hallé ningún estudio que mida citas de LLM a dominios expirados, ni uso académico de WP:JUDI.
- Sustituto del cierre de la demo: 6 consultas comerciales (casino, préstamos, slot en indonesio, ensayos, cripto-casino, pastillas) con la herramienta de búsqueda web. De 55 dominios citados, 0 zombis; la única coincidencia con la lista (gambling.com) es un sitio legítimo.
- Tamaño del grafo de hosts según el índice del release: aristas 58.2 GiB en 144 archivos; grafo transpuesto 18.1 GiB; aristas de dominios 22.5 GiB.
- Laptop: `docker info` devolvió error 500; swap 9.35 GB usados de 11.26 y carga 6.6-7.0 durante el barrido; disco libre entre 13 y 24 GB a lo largo de la sesión. HF y CC sirven a ~20 MB/s, pero una conexión cayó a menos de 1 MB/s y hubo que reintentar.
- No verifiqué: el score entre vistas completo (falta el texto de los vecinos), la puerta 3 (enlaces salientes de sitios reales), el informe original de Infoblox ni el paper de Purchased Fame (uso lo que reporta la prueba de novedad).
- Evidencia y scripts (carpeta temporal de la sesión): (tmp)/scratchpad/out/knn.json, (tmp)/scratchpad/sinodal/cc_content.jsonl, (tmp)/scratchpad/dl/judi_domains.txt y (tmp)/scratchpad/scripts (knn_pass.py, knn_resume.py, knn_analyze.py, probe.py, cc_content.py, crux_check.py, judi_ranks.py).

## Mejor versión

Necrópolis como auditor de enlaces a dominios usurpados, con un benchmark abierto.

Alcance:
1. Etiquetas: WP:JUDI (31 mil dominios en una petición) más las citas `url-status=usurped`. Los negativos son dominios citados en Wikipedia que no están en la lista, emparejados por rank. Cada etiqueta se reconfirma con evidencia propia (título antes y después, destino del redirect, idioma), porque la lista trae ruido.
2. Rasgos por dominio, todos de datos abiertos: contenido actual por descarga directa (URL final, título, idioma, léxico de sumidero comercial); serie CDX de Wayback y el 'antes' de un crawl viejo de Common Crawl; RDAP; y la vista de enlaces de CC (vector y rank) como un grupo más.
3. Clasificador simple con tabla de ablación sobre datos apartados.
4. Servicio: POST /audit {sitio}. Un crawler asyncio recorre hasta 300 páginas, extrae los dominios externos, consulta caché y base de datos, encola la verificación de los desconocidos y entrega resultados por SSE: 'tu sitio enlaza a K dominios que cambiaron de dueño', con un acta por dominio.

Resultado principal:
- La tabla de ablación: cuánto agrega cada fuente abierta sobre el baseline trivial. Si la vista de enlaces no agrega, se dice.
- Una prevalencia sobre un marco con sentido: de N sitios fijados de antemano (por ejemplo 200 universidades y medios, incluidos mexicanos), qué porcentaje enlaza hoy al menos a un dominio usurpado, con intervalo de confianza.

Demo:
- El profesor dicta un sitio grande como fuente de enlaces, no como sospechoso, y el tablero se llena en vivo.
- Un acta de defunción preparada y revisada a mano.
- `docker compose kill worker` y reanudación de la cola.
- Cierre con la tabla de ablación.

Arquitectura defendible por una persona: api (FastAPI), worker, Postgres (datos y cola) y web; numpy en lugar de FAISS; DuckDB solo en el lote.

Narrativa: 'el internet vivo sigue votando por los muertos'. Mide distribución heredada, no texto sintético, y conviene decirlo así.

Novedad que sí se puede afirmar: no encontré a nadie que use WP:JUDI como benchmark ni un auditor abierto de enlaces salientes a dominios ya usurpados; las herramientas que hallé detectan enlaces rotos o dominios disponibles para registrar. Confianza media: una búsqueda por cada afirmación.
