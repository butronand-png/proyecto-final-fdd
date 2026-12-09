# Ataque a Portero — lente: ingeniero

Recomendación: **construir_con_cambios**

## Veredicto

Portero se puede construir y es la candidata con mejor ajuste al curso, pero no cumple la meta de ser nueva: elíjanla solo como plan seguro. Tal como quedó tras las dos revisiones anteriores, el día del examen fallaría por tres razones. Primera: H3 y la tabla de "cita pese a disallow" no se pueden estimar (unos 15 dominios que bloquean, potencia de ~40 % que no sube con más prompts, bloqueo confundido con acuerdos de licencia) y además etiquetan como falta una conducta que OpenAI documenta. Segunda: el panel de 4 olas no puede fechar los cambios de Cloudflare, y sin eso H2 es una réplica de Lawenda (13 nov 2026) hecha con una expresión regular; la auditoría por motor la publicaron Chen et al. el 23 de noviembre. Tercera: el archivo de Common Crawl no ve a buena parte de los sitios grandes (solo 61 % del Tranco top 20k tiene un robots.txt con 200 en su host principal; The Verge, CNET y Reuters no tienen captura; Forbes da 403), así que la demo fallaría con los dominios más obvios. Los tres puntos tienen arreglo barato: serie mensual por cortes de 2 %, lectura en vivo como complemento y semáforo solo descriptivo. Con esos cambios queda un proyecto sólido de pipeline con demo confiable, novedad baja (extiende a Lawenda en tiempo y alcance) y una conexión con el internet muerto más débil, porque H1 sale. Si otra candidata sobrevive su pre-mortem con novedad real, es mejor opción; si el examen cae el 7 de diciembre, Portero recortada es la que menos riesgo tiene de no llegar.

## Puntajes

- novedad_real: 3
- complejidad_tecnica: 6
- factibilidad_en_2_semanas: 6
- ajuste_al_curso: 8
- fuerza_de_la_demo: 6
- conexion_con_la_narrativa: 4
- valor_para_un_usuario_real: 4

## Defectos fatales

### H3 (efecto del bloqueo sobre la cita) y la tabla de 'cita pese a disallow' por motor no se pueden estimar ni interpretar. Son la mitad de la demo en vivo y uno de los dos pilares de novedad que dejó la revisión de factibilidad.

- **Evidencia:** (1) Fuera de la cabeza de la web la exposición casi no existe. En 16,158 robots.txt con 200 (30 WARC aleatorios de CC-MAIN-2026-47), OAI-SearchBot aparece bloqueado en 2.79 %, pero 90 % de eso es 'User-agent: * / Disallow: /'. Bloqueo específico: 46 hosts (0.28 %) para OAI-SearchBot y 22 (0.14 %) para Claude-SearchBot.
(2) En la cabeza sí existe, pero en pocos dominios: de 94 sitios conocidos leídos en vivo (lista elegida por mí, no una SERP medida), 13 bloquean OAI-SearchBot y 31 Claude-SearchBot. Simulé el diseño (150 prompts x 10 resultados, ~15 dominios que bloquean, tasa de cita ~15 %, heterogeneidad entre dominios de 1 en escala logit): con razón de momios 0.5 la potencia es ~40 %; con 1,200 prompts solo sube a ~57 %, porque lo que limita es el número de dominios que bloquean, no el de prompts. Sin efecto real, el modelo 'encuentra' uno 29 % de las veces con error estándar ingenuo y 15 % con errores agrupados por dominio. Más presupuesto de API no lo arregla.
(3) Variable omitida: 20 de los 31 que bloquean Claude-SearchBot permiten OAI-SearchBot (Investopedia, People, Wired, Vogue, The Verge, Vox, WSJ, The Guardian...). Son grupos que, hasta donde recuerdo, tienen acuerdos de licencia con OpenAI (no lo verifiqué hoy). El patrón de bloqueo sigue a los contratos, y los contratos afectan la cita por su cuenta. Reddit tiene bloqueo general y contrato.
(4) La 'cita pese a disallow' es conducta documentada por los propios operadores. OpenAI (platform.openai.com/docs/bots, leído hoy): los sitios que excluyen a OAI-SearchBot 'can still appear as navigational links', el ajuste tarda ~24 horas y con ChatGPT-User 'robots.txt rules may not apply'. La página de web_search de Anthropic no menciona qué crawler o índice alimenta la herramienta, y su artículo de bots reparte el efecto entre Claude-SearchBot (indexar) y Claude-User (recuperar), que en mi muestra bloquean casi los mismos sitios (31 y 32): no se pueden separar.
(5) Chen et al. (arXiv 2611.30546, 23 nov 2026; comprobé que existe) ya hicieron la auditoría con diseño experimental y concluyen que OpenAI y xAI no respetan robots.txt.
- **¿Se puede arreglar?** parcial
- **Arreglo:** Quitar el logit condicional y la tabla de tasas por motor. Conservar el semáforo solo como descripción por fuente: 'según su robots.txt de hoy, este sitio permite / bloquea entrenamiento / bloquea búsqueda', con la frase textual de la documentación de cada operador al lado. No usar 'pese a', 'incumple' ni 'auditoría'. Contar por dominio, no por par prompt-URL, y marcar los dominios con licencia conocida. Citar a Chen et al. como el trabajo que sí prueba cumplimiento.

### Fatal para la meta de novedad y complejidad alta, no para la rúbrica: con los recortes de factibilidad, el diseño ya no puede producir lo único de H2 (quién decide el bloqueo) que seguía sin hacerse, y lo que queda replica un paper de este mes con un método más simple del que la ficha anuncia.

- **Evidencia:** (1) Lawenda (arXiv 2611.18213, 13 nov 2026; comprobé que existe): las plataformas ponen entre 15 % y 78 % de los opt-outs. Mi medición: de 548 hosts con bloqueo específico de GPTBot, 319 (58 %) llevan el bloque administrado de Cloudflare. Cae dentro de su rango.
(2) Lo nuevo, según la prueba de novedad, era el tiempo: un estudio de evento sobre los cambios de Cloudflare de jul 2025, sep 2025 y 15 sep 2026. El panel recortado usa los crawls 2023-40, 2024-33, 2025-30 y 2026-47. El primer evento ocurre 2 a 4 semanas antes de la tercera ola y los otros dos caen entre la tercera y la cuarta: no se pueden separar.
(3) MinHash + LSH sobra: la huella exacta más común cubre 52 % de los bloqueadores específicos y las 10 primeras 64 %; el marcador 'END Cloudflare Managed Content' aparece en 319 de 319. Una expresión regular hace ese trabajo.
(4) multiprocessing tampoco acelera el pipeline: un proceso analiza ~3,760 registros por segundo y la descarga entrega ~1,060 (30 archivos en 23 s, con un 503). El corte de 2,000 archivos son ~26 min de red y ~7 min de CPU en un solo proceso. La métrica 'menos de 1 hora con 8 procesos' se cumple con uno.
(5) El titular de la demo, '54 % son plantillas', cuenta archivos que nombran bots (Wix solo nombra a PetalBot), no bloqueos.
- **¿Se puede arreglar?** si
- **Arreglo:** Cambiar el panel de 4 olas por cortes transversales mensuales: 2 % de los WARC de robots.txt de ~18 crawls (may 2025 a nov 2026) más anclas en 2023 y 2024. Son ~2.9 GB y ~35 min por crawl, unas 10 horas desatendidas, sin peticiones por rango. Eso da la serie mensual global del bloqueo específico por autor (plataforma o propio) alrededor de las tres fechas, que Lawenda no tiene. Como la mezcla de hosts de Common Crawl cambia de un crawl a otro, restringir la serie a una lista fija de dominios. Usar hash exacto y marcadores; MinHash solo para la cola, si sobra tiempo. Titular nuevo: bloqueo general contra específico contra plantilla. Presentar la concurrencia donde sí acelera: lectura en vivo de miles de hosts distintos y llamadas a los modelos.

## Defectos serios

### El archivo de Common Crawl no ve el robots.txt de buena parte de los sitios grandes, que es donde se concentra el bloqueo.

- **Evidencia:** Tranco top 20k dentro del rango de 5 de las 300 particiones del índice robotstxt de CC-MAIN-2026-47 (n=274; cuatro particiones de .com y una de .jp): 85 % tiene algún registro, 72 % algún 200 y solo 61 % un 200 en el host raíz o www. El host principal responde 403 a CCBot en 23 de 233 (10 %, contra 3 % en la muestra general). Con top 100k (n=1,259): 84 %, 71 % y 58 %. De 26 medios grandes consultados uno por uno, 4 no tienen captura en www ni en la raíz (cnet.com, theverge.com, reuters.com, pcmag.com), forbes.com quedó con 403 aunque en vivo responde 200, y 3 no se pudieron determinar; thehill.com tampoco tiene captura. Según RFC 9309 un 403 significa 'permite todo', así que el censo diría que Forbes está abierto. La métrica 'cobertura de 85 % o más por crawl' no se alcanza para robots utilizables, y lo que falta no falta al azar.
- **Arreglo:** Leer en vivo el robots.txt del panel con un User-Agent honesto (101 dominios tomaron 9.7 s con 12 hilos; 20 mil son minutos con asyncio y límite por host) y usar Common Crawl para la historia. Estado 'desconocido' explícito para 403, 429 y sin captura. Publicar la cobertura por tier junto a cada cifra y dejar de decir 'sin rastrear nada'.

### La demo de 'escribe un dominio' falla para casi cualquier dominio que no se haya ensayado.

- **Evidencia:** itam.mx es Tranco 73,540, reforma.com 31,254 y animalpolitico.com 62,672: fuera del top 20k. El corte de 2 % cubre ~1.6 M de ~58 M de hosts, así que un dominio cualquiera tiene ~3 % de probabilidad de estar. The Verge, CNET y Reuters no tienen captura. El servidor CDX no sirve de respaldo ni para el crawl más reciente: en consultas de URL exacta, 3 de 8 dieron 504 a los 10 s y 13 de 26 necesitaron al menos un reintento; ninguna de 36 consultas por dominio con filtro devolvió 200.
- **Arreglo:** Guardar en el servidor, de cada crawl elegido, solo host, estatus, digest, archivo, offset y longitud. La historia de cualquier dominio sale entonces de una consulta local en DuckDB más una petición por rango por crawl, con caché en Redis. Si no hay captura, decirlo en pantalla y mostrar el robots.txt en vivo, que casi siempre responde. Ensayar con 30 dominios propuestos por otra persona.

### La unidad de análisis no está definida: contar por host duplica e infla.

- **Evidencia:** En 4 particiones del índice hay 867,087 registros https y 237,114 http del mismo conjunto de hosts; 125,519 hosts tienen 2 registros; 13 % de los registros son redirecciones (142,844); 751 dominios concentran 27,574 hosts. En mi muestra de bloqueadores, un solo sitio aportó 15 subdominios idénticos y Mastodon 19 instancias con la misma plantilla. El script de la revisión anterior se quedaba con el último registro que encontraba de cada host.
- **Arreglo:** Regla escrita y con pruebas: unidad = url_host_private_domain (la columna ya viene en el índice); host canónico = destino final de la redirección (columna fetch_redirect); https sobre http; el 200 más reciente. Subdominios de plataformas como estrato aparte. Reservar un día para esto; hoy no está en el plan.

### H1 (selección adversa con texto sintético), si se conserva como piloto, no tiene población ni detector validado.

- **Evidencia:** El grupo del 'truco' de la prueba de novedad (bloqueo específico de GPTBot con CCBot permitido) son 135 de 16,158 hosts (0.84 %). En los sitios grandes CCBot está bloqueado en 52 de 94 (55 %), no en el 4.3 % general: el texto de quienes deciden bloquear no está en Common Crawl. El detector que cabe en la laptop, pangram/editlens_roberta-large, tiene acceso automático y licencia CC BY-NC-SA, registra 0 descargas en la API de Hugging Face y su ficha no se puede leer sin sesión (401). La versión que usó Pew es la de Llama (10,030 descargas; su modelo base exige aprobación manual). La corrección de Rogan-Gladen necesita sensibilidad y especificidad sobre texto web por tipo de sitio, y para esa variante no las encontré.
- **Arreglo:** Sacar H1 del MVP y de los resultados; dejarla como extensión declarada. Si se intenta, primero calibrar el detector con 200 páginas anteriores a 2022 y 200 de IA conocida, por tipo de sitio.

### El calendario no cierra si el examen cae el lunes 7 de diciembre.

- **Evidencia:** Del 26 de noviembre al 6 de diciembre hay 11 días; el plan anterior usa 13 con 1 de margen, y el tema sigue sin autorizar. Etapas que van a tomar el triple: parser más validación contra google/robotstxt en C++ más 200 casos (2 días planeados); canonicalización de hosts (0 planeados); API, tablero y línea de tiempo (1 día); panel de citas con dos APIs, prompts reales, SERP y robots en vivo (1 día); despliegue con TLS, token y protecciones (1 día). Coincide con los demás finales.
- **Arreglo:** Construir en orden de valor para la demo: (1) censo de un crawl más consulta por dominio en vivo, desplegado el día 4; (2) serie mensual, que corre sola de noche; (3) semáforo de fuentes. Congelar funciones 3 días antes del examen. Si la fecha es el 7: sin H1, sin modelo de H3 y sin compilar el parser de C++ (usar como fixtures los casos de prueba del repositorio de Google).

### La laptop ya está al límite antes de empezar.

- **Evidencia:** Al momento de esta revisión: 16 GiB libres (92 % ocupado), no 21; swap en uso de 8.6 GB sobre 11.3 GB con Docker apagado; Docker.raw ya ocupa 13 GB. El swap de macOS crece sobre ese mismo disco. Una tabla larga ingenua de 1.6 M de hosts x 210 bots serían 336 M de filas.
- **Arreglo:** Correr la ingesta en el VPS con el mismo Compose, o liberar al menos 30 GB antes. DuckDB con memory_limit y temp_directory fijos. Guardar solo los veredictos que no son el valor por defecto.

### El despliegue público abre un riesgo de seguridad y de abuso, y la lectura en vivo puede fallar desde un centro de datos.

- **Evidencia:** /domain/{d} hace que el servidor pida una URL que escribe cualquiera (SSRF y proxy abierto). Desde una IP residencial con User-Agent honesto ya fallan 7 de 101 sitios conocidos (cinco 403, un 418 y un error de red). Desde una IP de centro de datos será igual o peor; no lo pude medir.
- **Arreglo:** Aceptar solo nombres de dominio públicos, resolver DNS y rechazar rangos privados, ruta fija /robots.txt, tope de 500 KiB y 5 s, no seguir redirecciones hacia IP privadas, límite por IP, caché de 1 hora y User-Agent con URL de contacto. El día 1, repetir la lectura de los 101 dominios desde el VPS y comparar.

### 'docker compose up' en una máquina limpia no reproduce nada útil tal como está planeado.

- **Evidencia:** El plan es 'make data && docker compose up': make no existe en Windows, sin llaves de API la mitad de la demo no corre, compilar google/robotstxt alarga el build, y las imágenes arm64 de la M2 pueden no servir en una máquina amd64. No lo pude probar: el demonio de Docker estaba apagado.
- **Arreglo:** Un servicio 'seed' dentro del Compose que baje del Release un snapshot de 300 MB o menos, verificado con sha256. Modo replay por defecto, con respuestas grabadas y fechadas, sin llaves. Parser de referencia bajo un perfil aparte. Probar el día 3 en una máquina amd64 limpia: pantalla útil en menos de 5 minutos.

### Sin H1, la conexión con la narrativa y el valor para el publisher se debilitan.

- **Evidencia:** El vínculo con el internet muerto era H1. 'Quién escribe el robots.txt' trata de consentimiento, no de presión por vender ni de manipulación. La pregunta que le importa al publisher (qué pierdo si bloqueo) es H3, que no se puede responder. El estado y la historia por dominio ya los ofrecen Cloudflare Radar, Crawlora y AI Crawler Atlas, según la prueba de novedad.
- **Arreglo:** Narrativa que los datos sí sostienen: la puerta no la cierra quien uno cree. 43 % de los bloqueos de GPTBot son bloqueos a todos los bots y 58 % de los específicos son una plantilla; la decisión individual es la minoría. Usuario declarado: quien mide (investigador, periodista de datos), no el publisher.

### Decir por nombre que 'esto lo escribió el CDN, no el sitio' atribuye una intención que los datos no muestran.

- **Evidencia:** 153 de los 319 archivos con el bloque de Cloudflare (48 %) tienen contenido propio después del bloque: alguien mantiene ese robots.txt.
- **Arreglo:** En la vista por dominio, escribir 'el bloque coincide con la plantilla administrada de Cloudflare' y nada más.

### Hay detalles de la API de Claude sin probar que cambian el diseño y la latencia del prompt en vivo.

- **Evidencia:** Documentación oficial leída hoy: desde web_search_20260209 la búsqueda corre por defecto dentro de ejecución de código (filtrado dinámico), salvo que se pida allowed_callers ["direct"]; existe web_search_20260318 con response_inclusion; los errores de búsqueda llegan con HTTP 200; las organizaciones nuevas pueden empezar en un 'Evaluation tier' con límites menores que los 4,000 RPM y 2 M ITPM del tier Start. Según la referencia de la API, Opus 5.5 y Sonnet 5.5 no permiten apagar el razonamiento.
- **Arreglo:** Prueba de humo el día 1 con 10 prompts (unos USD 5), con llamadas directas, midiendo p50 y p95 y el formato de las citas. Si p95 pasa de 45 s, el prompt en vivo de la demo se sustituye por replay. Revisar el tier en la consola.

## Pruebas antes de comprometerse

- Autorización y fecha (hoy): escribir al profesor. Si el examen es el 7 de diciembre o no hay respuesta el 27 de noviembre, construir solo el núcleo (censo, plantillas, consulta por dominio, semáforo descriptivo) y descartar H1 y el modelo de H3.
- Cobertura real del panel (2 horas): bajar las 300 particiones del índice robotstxt de CC-MAIN-2026-47 (~6.2 GB, en flujo) y cruzarlas con la lista elegida; repetir con 2025-30 y 2024-33. Abandonar el panel longitudinal y quedarse con cortes mensuales si menos de 50 % de la lista tiene un 200 en el host raíz o www en todas las olas, o si falta o da 403 más de 15 % de los 1,000 primeros.
- Señal del estudio de evento (una noche): correr el corte de 2 % en tres crawls, uno anterior a jul 2025, uno posterior a sep 2025 y uno posterior al 15 sep 2026. Si la parte del bloqueo específico que viene de plantilla cambia menos de 1 punto entre ellos, no hay evento que mostrar: se presenta un solo corte como réplica de Lawenda y la novedad se declara baja.
- Exposición de H3 sin gastar en modelos (medio día): 150 prompts, top-10 por Serper (cabe en la cuota gratis) y robots.txt en vivo de cada dominio. Si hay menos de 30 dominios distintos con bloqueo específico del bot de búsqueda, o un solo dominio concentra más de 25 % de los pares expuestos, no se ajusta ningún modelo: queda el semáforo descriptivo.
- Prueba de humo de las APIs (unos USD 5): 10 prompts en Claude y en OpenAI con llamadas de búsqueda directas. Confirmar que las citas llegan como URL, medir la latencia y ver si la respuesta distingue enlace de navegación de cita de contenido. Con p95 mayor de 45 s, la demo usa replay.
- Lectura en vivo desde el servidor (30 minutos): pedir desde el VPS el robots.txt de los mismos 101 dominios. Si los que no devuelven 200 son más del doble que desde la laptop (7 de 101), precalcular desde la laptop y que el servidor solo sirva caché.
- Máquina limpia (día 3): 'git clone' y 'docker compose up' en una máquina amd64 sin llaves. Si tarda más de 10 minutos o pide llaves para mostrar algo, se arregla antes de agregar funciones.
- Disco y memoria (día 1): correr el corte de 2,000 archivos con Docker abierto. Si el swap pasa de 10 GB o quedan menos de 8 GB libres, toda la ingesta se muda al VPS.
- Solo si se insiste en H1: aceptar los términos del detector en Hugging Face y medirlo sobre 200 páginas anteriores a 2022. Si marca como IA más de 5 %, o la tasa difiere más de 3 puntos entre noticias y páginas comerciales, H1 se descarta.

## Comprobaciones hechas

- Common Crawl, estado actual: collinfo.json lista 130 crawls; el último es CC-MAIN-2026-47 (6 a 19 nov 2026) y son mensuales. robotstxt.paths.gz existe para 2026-47, 2026-43, 2025-38 y 2025-30. En mis descargas secuenciales hubo 503 en 1 de 6 listados, 1 de 30 WARC y 1 de 5 Parquet.
- Muestra propia de 30 WARC aleatorios de robots.txt de CC-MAIN-2026-47 (49 MB, 23 s de descarga, 6.5 s de análisis en un proceso): 24,456 registros, 24,438 hosts; estatus 200 66.1 %, 404 12.8 %, 301 10.0 %, 403 3.0 %, 429 1.9 %. Replica las cifras de la revisión anterior (GPTBot bloqueado 5.93 % contra su 5.5 %).
- Descomposición del bloqueo en esos 16,158 robots.txt con 200: 420 (2.60 %) bloquean a todos los bots. De los 958 que bloquean GPTBot, 410 (43 %) son ese bloqueo general y 548 (3.39 %) son específicos. OAI-SearchBot: 451 bloqueados, 46 específicos. Claude-SearchBot: 432 y 22. Política dividida de OpenAI (bloquea GPTBot, permite OAI-SearchBot): 502 hosts contra 46 que bloquean ambos de forma específica.
- Plantillas entre los 548 bloqueadores específicos de GPTBot: 319 (58 %) con el bloque administrado de Cloudflare (marcador presente en 319 de 319); huella exacta más común 52 %, las 10 primeras 64 %, 164 huellas únicas (30 %). De los 319, 157 son archivos idénticos byte a byte y 153 tienen contenido propio después del bloque. También aparece la plantilla por defecto de Mastodon (19 hosts).
- Índice columnar (5 de las 300 particiones del subconjunto robotstxt de 2026-47, 97 MB): content_digest viene lleno en 1,104,201 de 1,104,201 registros, así que los cambios de robots.txt por host se detectan sin bajar el archivo; 24.8 % de los hosts con 200 comparten un archivo idéntico con 10 o más dominios distintos; http y https son registros separados; fetch_redirect trae el destino de las redirecciones.
- Cobertura de Tranco contra esas particiones: top 20k (n=274) 85.0 % con algún registro, 71.9 % con algún 200, 60.6 % con 200 en raíz o www; top 100k (n=1,259) 84.1 %, 70.5 % y 57.6 %. Rangos Tranco de hoy: itam.mx 73,540; reforma.com 31,254; animalpolitico.com 62,672; unam.mx 4,034.
- Servidor CDX con CC-MAIN-2026-47: en 8 consultas de URL exacta, 3 respuestas 200, 2 'No Captures' y 3 errores 504 a los 10 s. En 26 medios grandes con hasta 3 intentos: 18 con captura 200, forbes.com con 403, 5 sin captura en www (4 confirmados también sin captura en la raíz), 2 con 504 tras 3 intentos; 13 de 26 necesitaron reintento. Ninguna de 36 consultas por dominio con filtro devolvió 200 (mediana 7.8 s).
- robots.txt en vivo de 101 sitios conocidos (lista de conveniencia mía, User-Agent honesto, 9.7 s con 12 hilos): 94 con 200; cinco 403, un 418 y un error de red. Bloquean GPTBot 28, OAI-SearchBot 13, ChatGPT-User 17, ClaudeBot 46, Claude-SearchBot 31, Claude-User 32, CCBot 52. 20 bloquean Claude-SearchBot y permiten OAI-SearchBot; 2 al revés; 11 bloquean ambos.
- Simulación de potencia de H3 (numpy, 400 réplicas por escenario, supuestos escritos en el script): resultados citados en el primer defecto fatal.
- Documentación oficial leída hoy: límites de tasa y web_search de Anthropic (USD 10 por 1,000 búsquedas más los resultados cobrados como tokens de entrada; filtrado dinámico; esa página no menciona robots, crawler ni proveedor del índice), artículo de bots de Anthropic (ClaudeBot, Claude-User, Claude-SearchBot) y página de crawlers de OpenAI (frases citadas arriba).
- arXiv, por la API: existen y coinciden con lo descrito 2411.15091 (Somesite), 2611.18213 (Lawenda, 13 nov 2026), 2611.30546 (Chen et al., 23 nov 2026) y 2604.27790 (Grossman et al.).
- Hugging Face, por la API: pangram/editlens_roberta-large con acceso 'auto', licencia cc-by-nc-sa-4.0 y 0 descargas; pangram/editlens_Llama-3.2-3B con 10,030 descargas; meta-llama/Llama-3.2-3B con acceso 'manual'.
- Laptop: 8 GB de RAM, 16 GiB libres en disco (92 % ocupado), swap en uso 8.6 GB de 11.3 GB, Docker.raw de 13 GB, demonio de Docker apagado.
- No comprobé: el arranque de Compose en máquina limpia, la lectura en vivo desde una IP de centro de datos, ninguna llamada de pago a modelos o SERP, las reglas de tier de OpenAI, ni los acuerdos de licencia de los medios (los cito de memoria).
- Scripts y salidas de esta revisión: (tmp)/scratchpad/portero_premortem/scripts (census30.py, wholefile.py, show_fp.py, coverage.py, digest.py, live.py, power_h3.py, cc_vs_live.py) y (tmp)/scratchpad/portero_premortem/out (live.json, cdx_head.tsv, rows.pkl).

## Mejor versión

Portero como "quién escribió tu robots.txt": un censo mensual, no un estudio causal.

Alcance:
- Cortes transversales de 2 % del archivo de robots.txt de Common Crawl para ~18 crawls (may 2025 a nov 2026) más anclas en 2023 y 2024, restringidos a una lista fija de dominios.
- Parser RFC 9309 sobre Protego, con batería de casos sucios y tres veredictos separados por bot: bloqueo general, bloqueo específico y solo nombrado.
- Atribución por hash exacto y marcadores de plataforma (Cloudflare, Squarespace, Wix, Mastodon, copias de ai.robots.txt).
- Para los sitios grandes, lectura propia en vivo con asyncio y estado "desconocido" explícito donde Common Crawl recibe 403 o no tiene captura.
- Historia por dominio desde el índice columnar, usando content_digest para bajar un archivo solo cuando cambió.

Resultado principal: la serie mensual global de qué parte del bloqueo específico a bots de IA lo pone una plataforma y qué parte el sitio, alrededor de los tres cambios de Cloudflare. Extiende a Lawenda, que es un solo corte de cinco ccTLD europeos. Resultado secundario: 43 % de lo que se cuenta como "bloquea GPTBot" es bloqueo a todos los bots.

Demo: (1) cualquier dominio, incluso uno que proponga el público, con su robots.txt de este momento analizado por operador y propósito, la plantilla con la que coincide y su historia, o el aviso de que Common Crawl no lo capturó; (2) la gráfica mensual con las tres fechas marcadas; (3) un prompt contra dos motores con semáforo descriptivo de fuentes, en vivo si la latencia lo permite y si no en replay fechado.

Fuera del MVP: H1 y el detector, el modelo de H3 y la tabla por motor, MinHash/LSH, Postgres, Gemini, HTTP Archive y CrUX.

Operación: Compose con api, worker, redis, web y un servicio seed que baja un snapshot del Release; modo replay sin llaves; ingesta en el VPS.
