# Necrópolis: detector de dominios zombi sobre el grafo de Common Crawl

> Encuentra dominios que murieron y fueron reanimados para vender: detecta la contradicción entre lo que su vecindario de enlaces dice que el sitio era (embeddings de hosts de Common Crawl) y lo que su contenido dice que es hoy, la confirma con la línea de tiempo de Wayback y mide cuánta atención capturan.

Origen: datos

## Ficha de la idea

### Problema y usuario

Google prohíbe desde marzo de 2024 el 'expired domain abuse' (su ejemplo oficial: contenido de casinos en el dominio de una antigua escuela primaria), pero lo aplica con revisión humana y nadie publica cuánto hay. Las métricas de autoridad (DA, DR, Open PageRank) heredan los enlaces del sitio muerto y no avisan. Los reportes encontraron que no existe un detector open source serio de redes de enlaces sobre Common Crawl (repos de 1 a 4 estrellas, abandonados).
Usuarios: (1) quien compra una mención, un guest post o un dominio y necesita saber si la autoridad es heredada de un muerto; (2) equipos de brand safety, periodistas e investigadores que evalúan fuentes; (3) motores de respuesta y plataformas que no quieren citar zombis.

### Pregunta o hipotesis central

H1: el desacuerdo entre la vista de enlaces y la vista de contenido de un host identifica dominios reutilizados con precisión de 70 % o más en el top 1,000, tras confirmar con Wayback.
H2: los zombis conservan autoridad sin audiencia: percentil alto de harmonic centrality y ausencia en CrUX.
H3 (la pregunta de atención): ¿los zombis rankean y son citados por los LLM más o menos que hosts no zombis de la misma centralidad? Cualquiera de las dos respuestas es hallazgo: o el filtro funciona, o la autoridad de los muertos sigue comprando atención.

### Fuentes de datos

- commoncrawl/web-graph-embeddings en Hugging Face: 52.9 M de hosts x 128 dimensiones aprendidas solo de hiperenlaces (grafo nov 2025-ene 2026; ~27 GB si son float32; licencia 'other'; release experimental de septiembre de 2026).
- Ranks de hosts y dominios de Common Crawl (harmonic centrality y PageRank; 4.5 y 2.2 GiB).
- Tranco top 1M como universo del MVP (intersección con los embeddings).
- Contenido actual: índice columnar de Common Crawl (Parquet, CC-MAIN-2026-47) consultado con DuckDB para ubicar la portada de cada host, y peticiones por rango al WARC en data.commoncrawl.org; así no se toca el sitio de origen. Respaldo: descarga directa asíncrona con User-Agent honesto.
- Wayback Machine CDX API (≈24 peticiones por minuto, límite no oficial): serie de capturas por dominio (timestamp, status, digest) y dos snapshots, antes y después, de cada candidato.
- CrUX en BigQuery (rank de popularidad por origen): tráfico humano real.
- RDAP: fecha de registro o re-registro de los candidatos confirmados.
- Etiquetas débiles y exposición: Moz Spam Score vía treg (USD 0.0067 por URL), tráfico estimado bulk de DataForSEO (USD 0.0124 por cada 1,000 dominios), CrediBench (662,575 dominios etiquetados) y un panel pequeño de citas de LLM (APIs de Claude, Gemini y OpenAI).
- claude-haiku-5-5 por Message Batches (50 % de descuento), solo para explicar los candidatos: qué era y qué es el sitio.

### Arquitectura

Capa de lote y capa de servicio en Docker Compose (api, workers, redis, postgres, web; DuckDB e índice FAISS en un volumen).
(1) ingest-embeddings: DuckDB lee el Parquet de Hugging Face en streaming, filtra el universo y escribe una matriz float32 mapeada a memoria y un índice FAISS.
(2) ingest-content: consulta al índice columnar -> cola de peticiones por rango (asyncio, semáforo global, reintentos ante 503) -> extracción con trafilatura en ProcessPool -> embedding de texto local (bge-small).
(3) score: kNN en el espacio de enlaces y cálculo del desacuerdo entre vistas.
(4) confirm: cola en Redis con token bucket de 24 por minuto, backoff exponencial y reanudación, hacia Wayback CDX; detección del punto de cambio; descarga de dos snapshots; explicación con LLM.
(5) exposure: join con CrUX, tráfico estimado y panel de citas.
(6) Servicio: FastAPI con /domain/{d}, que ejecuta el mismo pipeline para un dominio en segundos, y tablero con la tabla de zombis confirmados, el mapa de clústeres y la línea de tiempo.

### Algoritmo central

Lo difícil: no hay etiquetas, y una señal barata de 'sitio raro' tiene que decidir en quién se gasta el presupuesto escaso de Wayback (1,440 consultas por hora).
(1) Anomalía entre vistas. Cada host tiene dos representaciones independientes: enlaces (128-d de Common Crawl, que refleja quién lo enlazó históricamente) y texto (embedding de su portada actual). Para el host h se toman sus k=50 vecinos en el espacio de enlaces (sin su propio dominio ni plataformas) y se mide la distancia entre el texto de h y el texto de esos vecinos, estandarizada contra la dispersión típica de ese vecindario (z-score). Un zombi es un host cuyo vecindario de enlaces habla de escuelas y cuyo texto habla de apuestas. Se suma un prior de 'sumidero comercial' (apuestas, préstamos, farmacia, cripto, ensayos por encargo).
(2) Confirmación temporal sobre la serie de capturas: brecha de inactividad o racha de respuestas no-200 o de parking, seguida de un cambio de régimen en los digests y de un salto semántico entre el snapshot previo y el posterior (distancia de embeddings + veredicto del LLM con evidencia). Clases: zombi confirmado, rebranding legítimo (continuidad de la organización), pivote, sin datos.
(3) Presupuesto adaptativo: la cola de confirmación se prioriza con un bandido (Thompson sampling por estrato de score y categoría) para maximizar confirmados por consulta.
(4) Operadores: los confirmados se agrupan por cercanía en el espacio de enlaces e identificadores compartidos extraídos con regex del HTML (IDs de Analytics y AdSense, mismos destinos de salida), con proyección bipartita al estilo de Pacheco et al.
(5) Validación: 200 candidatos revisados a mano, estratificados por score (curva de precisión@k); ~50 casos documentados en prensa como sonda de recall; rebrandings conocidos como controles negativos.

### Que es nuevo

Combinación nueva (cruza B, E y G).
Trabajos más cercanos según los reportes: el ángulo E-2 (detector de redes de enlaces con embeddings, CrUX y Wayback como insumos genéricos) y G-2 (SynthRank); 'Purchased Fame' (AsiaCCS 2019, ecosistema de PBN con ~50 mil sitios); Frieß et al. (NSDI 2024: 75 % del abuso de recursos de nube colgantes es black-hat SEO); los campos hostAge y anchorMismatchDemotion de la filtración de Google (existen, sin pesos); repos de GitHub de 1 a 4 estrellas.
Qué agrega: (a) una señal concreta y falsable, el desacuerdo entre la vista de enlaces y la de contenido, calculada sobre embeddings que, hasta donde muestran los reportes, nadie ha usado para esto; (b) el diseño en dos etapas, con Wayback como verdad de terreno y presupuesto adaptativo; (c) la primera estimación abierta de prevalencia de dominios reutilizados en el top 1M, con precisión medida; (d) el cruce con atención real (CrUX, ranking, citas de LLM), que ninguna métrica de autoridad reporta.

### Demo en vivo

En vivo: se escribe cualquier dominio, también uno que proponga el profesor. En pocos segundos se ve la búsqueda del vector y sus vecinos de enlaces, la descarga y el embedding de la portada, la consulta a Wayback CDX y el veredicto con la línea de tiempo: 'activo de 2009 a 2021 como escuela; 14 meses sin capturas; reaparece en 2023 como afiliado de casinos; sus vecinos de enlaces siguen siendo distritos escolares'. Los títulos del snapshot anterior y del actual quedan lado a lado. Después se lanza un prompt comercial contra un motor con citas y cada dominio citado pasa por el detector.
Precalculado: los scores de 200 mil hosts, los ~5,000 candidatos confirmados con Wayback (cola en segundo plano; a 24 por minuto, una consulta por candidato son unas 3.5 horas y con los dos snapshots unas 10), la tabla de zombis por categoría, el mapa de clústeres de operadores y la gráfica 'autoridad sin audiencia' (percentil de centralidad contra tier de CrUX).

### Mvp 2 semanas

Días 1-3: descargar y filtrar embeddings y ranks; universo de 200 mil hosts (Tranco estratificado, en los embeddings, en inglés); índice FAISS.
Días 4-6: contenido desde Common Crawl por rangos, embeddings de texto, score entre vistas y un piloto de 300 confirmaciones para saber si la señal sirve antes de gastar la cola.
Días 7-10: cola de Wayback sobre el top 5,000, detección de cambio, explicación con LLM, validación manual de 200.
Días 11-14: endpoint por dominio, tablero, cruce con tráfico estimado, Compose y README.
Se recorta: RDAP, clústeres de operadores, el bandido (queda prioridad simple por score), el panel de citas de LLM (queda la demo puntual), CrUX si BigQuery se atrasa (se usa el rango de Tranco) y la propagación a los 52.9 M de hosts.

### Extensiones

Propagación de etiquetas por el grafo kNN a los 52.9 M de hosts (TrustRank al revés, con los confirmados como semilla). Series de centralidad por trimestre para fechar la muerte sin Wayback. API pública y extensión de navegador con el 'acta de defunción' del dominio. Cruce sistemático con citas de LLM y con las granjas de NewsGuard. Publicación del dataset de zombis confirmados con su evidencia.

### Metricas de exito

Detección: precisión@100, @1,000 y @5,000 del cribado contra Wayback y contra revisión manual; recall sobre los ~50 casos documentados; lift frente a dos baselines (Moz Spam Score y 'centralidad alta sin tráfico'); confirmados por cada 1,000 consultas a Wayback (eficiencia de la cola).
Hallazgos: prevalencia estimada en el top 1M con IC; diferencia de exposición entre zombis y controles emparejados por centralidad.
Sistema: consulta por dominio en menos de 10 s; lote de 200 mil hosts reproducible con un comando; la cola se reanuda tras matar el contenedor sin duplicar peticiones.

### Riesgos

- La señal entre vistas puede ser ruidosa: hay hosts legítimos con vecindarios heterogéneos (plataformas, medios, agregadores). Mitigación: piloto de 300 confirmaciones el día 5; si la precisión del cribado es menor a 15 %, se exige el filtro de sumidero comercial o se cambia a series de centralidad.
- Los embeddings son un release experimental sobre el grafo de nov 2025-ene 2026 y con licencia 'other': hay que confirmar la licencia y publicar solo scores derivados, no los vectores.
- Wayback limita y a veces bloquea (protecciones de septiembre de 2026): cola con backoff, sesión iniciada, cdx_toolkit y el índice de Common Crawl como respaldo.
- Señalar dominios por nombre tiene riesgo reputacional y legal: mostrar evidencia, usar lenguaje de 'candidato', revisar a mano lo que se enseña en la demo y ofrecer vía de corrección.
- Descarga de ~27 GB y memoria en una laptop: filtrar en streaming con DuckDB antes de materializar.
- Un rebranding legítimo o la compra de una empresa se parece a un zombi: por eso existen la clase 'rebranding' y los controles negativos.
- El MVP cubre el top 1M; los zombis de la cola larga quedan fuera hasta la extensión.
- La conexión con contenido sintético es indirecta (mide autoridad reciclada, no texto de IA); la pregunta de atención H3 depende del panel de citas, que en el MVP queda solo como demo puntual.

### Conexion narrativa

Es el internet muerto en sentido literal: sitios que murieron, cuyos cadáveres conservan la autoridad que les dieron humanos, reanimados por alguien que necesita vender. La frase de Kan explica el incentivo: la distribución (enlaces, autoridad) es tan valiosa que sale más barato comprar la de un muerto que ganarla. Y cierra con la pregunta de manipulación: ¿los buscadores y los LLM le siguen creyendo al muerto?

### Costo estimado

≈ USD 100-250. Datos abiertos y cómputo local (FAISS y embeddings de texto en CPU). Explicar ~10 mil portadas y snapshots con claude-haiku-5-5 por lotes: menos de USD 10. Si se quisiera etiquetar los 200 mil hosts con LLM: ≈ USD 15 con Haiku 5.5 en lote o ≈ USD 500 con claude-opus-5-5 en lote (decisión de André). Moz Spam Score sobre 3,000 dominios ≈ USD 20; tráfico estimado bulk ≈ USD 3; BigQuery (CrUX) menos de USD 10; panel de citas para la demo ≈ USD 50-150. Disco: ~40 GB.

## Prueba de novedad (revisor independiente)

### Veredicto

nueva_con_matices

### Trabajos mas cercanos

- **nombre**: EchoLoc: 'Echoes of the Past: Detecting and Classifying Re-registered Domains in Enterprise DNS Traffic' (Muzammil, Ansari, Nikiforakis y Johnson; Stony Brook e Infoblox; MADWeb@NDSS, 27 feb 2026); **tipo**: paper; **url**: https://www.ndss-symposium.org/wp-content/uploads/madweb2026-2.pdf; **que_hace**: Usa un feed de WHOIS de alta frecuencia para detectar re-registros en todos los TLD. En un mes encontró 1.5 M re-registros entre 144.6 M de registros nuevos, de los cuales 66 mil recibieron consultas DNS de clientes de Infoblox. Clasifica el contenido actual con rasgos del DOM, una captura de pantalla y señales semánticas de GPT-4o, más un random forest (precisión y recall de 0.95). Encontró más de 9 mil dominios maliciosos. Las categorías principales fueron apuestas (3,039), adultos (312) y estafas (308). Documenta casos idénticos a nuestra demo: el sitio de un club de golf de 1998 que hoy es un portal de casino, y el de una conferencia del IEEE convertido en apuestas.; **diferencia_con_la_nuestra**: Es el trabajo más cercano. Ya existe la detección de dominios re-registrados y reutilizados para apuestas con un LLM. Pero depende de datos propietarios (feed de WHOIS y telemetría DNS empresarial), solo clasifica el contenido actual sin compararlo con la identidad anterior ni con el grafo de enlaces, y mide tráfico residual de usuarios (DNS), no autoridad heredada, ranking ni citas de LLM. No vi código ni datos públicos.
- **nombre**: So, Miramirkhani, Ferdman y Nikiforakis, 'Domains Do Change Their Spots: Quantifying Potential Abuse of Residual Trust' (IEEE S&P 2022), junto con Lever et al., 'Domain-Z' (IEEE S&P 2016); **tipo**: paper; **url**: https://par.nsf.gov/servlets/purl/10338034; **que_hace**: So et al. re-registraron 201 dominios expirados y recibieron unos 650 M de peticiones de 5.5 M de IP en cuatro meses: la confianza residual dura meses después del cambio de dueño. Domain-Z formalizó la 'residual trust' y, con el algoritmo Alembic (basado en DNS), encontró unos 27 mil dominios en listas negras y 238 mil resueltos por malware que fueron re-registrados con fines maliciosos.; **diferencia_con_la_nuestra**: El fenómeno de la 'confianza residual' ya tiene nombre y medición. Lo que cambia es el enfoque: ellos miden tráfico y abuso de seguridad con DNS y WHOIS. Nosotros medimos autoridad de enlaces heredada y atención algorítmica (buscadores y LLM) con datos abiertos. Hay que citarlos como origen del concepto.
- **nombre**: Van Goethem, Miramirkhani, Joosen y Nikiforakis, 'Purchased Fame: Exploring the Ecosystem of Private Blog Networks' (AsiaCCS 2019); **tipo**: paper; **url**: https://www.securitee.org/files/backlinks-asiaccs2019.pdf; **que_hace**: Clasificador de PBN en dos etapas, primero por contenido y luego por enlaces, con precisión y recall de alrededor de 98 %. Encontró 3,552 sitios de PBN entre 52,777 analizados y 12,848 clientes. Según el WHOIS histórico, el 78.31 % de los sitios de PBN había cambiado de dueño, contra el 48.26 % de los demás. Los propios autores revivieron dominios expirados con contenido de Wayback para su experimento.; **diferencia_con_la_nuestra**: Detecta redes de PBN por su estructura (anclas, enlaces salientes, plantillas), no la reutilización de un dominio por el choque entre su historia y su presente. La muestra es pequeña, viene de su propio crawl y es de 2019. El agrupamiento por operador del paso (4) de nuestra idea ya está cubierto aquí y en la práctica de huellas de PBN.
- **nombre**: Backlinking.com, 'Expired Domain Report' (oct 2026), e Infoblox Threat Intel, serie 'Dropcatch' (ago 2026); **tipo**: reporte; **url**: https://www.ccn.com/news/crypto/queens-charity-website-leads-slots-audit-hundreds-gambling/; **que_hace**: Backlinking.com revisó 3,692 dominios vendidos en subasta por USD 3,000 o más entre ene 2024 y may 2026. De ellos, 448 (12.1 %) se volvieron sitios de apuestas, y de 746 con enlaces de gobierno, 125 terminaron en apuestas. La proporción sube con el precio. Infoblox cuenta unos 65 mil re-registros 'dropcatch' al día en el primer semestre de 2026 (casi 1 de cada 5 registros nuevos) y atribuye más de 10 mil dominios y unos USD 7 M de gasto a un solo actor, Sable Squirrel (https://thehackernews.com/2026/08/hackers-spend-nearly-7-million-on.html).; **diferencia_con_la_nuestra**: Contradicen la premisa de que 'nadie publica cuánto hay': ya hay cifras de prevalencia. Pero salen de transacciones conocidas (subastas) o de DNS propietario, no del grafo de la web. La metodología no es pública, no dan precisión ni intervalos y no comparan enlaces contra contenido. Nuestro marco muestral, la precisión medida y la apertura sí serían distintos.
- **nombre**: Karma.Domains y SpamZilla (herramientas comerciales para compradores de dominios expirados); **tipo**: producto; **url**: https://karma.domains/en/alternative-to-spamzilla; **que_hace**: Por dominio, analizan la historia en Wayback: agrupan snapshots, 'track sudden changes in content, topics, and languages', detectan temas tóxicos (farmacia, apuestas, adultos), cuentan páginas de parking y muestran Majestic Topical Trust Flow (temas de los backlinks) y anclas. SpamZilla da un puntaje de spam de 0 a 100. El actor de Apify 'Domain History Checker' entrega RDAP, Wayback y listas negras a USD 4.25 por cada 1,000 dominios.; **diferencia_con_la_nuestra**: Nuestra demo /domain/{d} se parece mucho a lo que ya venden: línea de tiempo de Wayback con cambio de tema y temas tóxicos. Además, sirven al usuario contrario (quien compra el dominio para reanimarlo). Ninguna documenta que compare el vecindario de enlaces con el contenido actual, ni mide nada a nivel población. La demo sola no es novedad.
- **nombre**: Desacuerdo entre enlaces y contenido como señal de spam: Mishne, Carmel y Lempel (AIRWeb 2005), Benczúr et al., 'Detecting Nepotistic Links by Language Model Disagreement' (WWW 2006), y Castillo et al., 'Know your neighbors' (SIGIR 2007); **tipo**: paper; **url**: https://archives.iw3c2.org/www2006/programme/files/pdf/p59.pdf; **que_hace**: Marcan un enlace como sospechoso cuando los modelos de lenguaje de la página de origen y de la de destino divergen, y lo penalizan en PageRank. Castillo et al. combinan rasgos de enlace y de contenido y suavizan las predicciones con los vecinos del grafo de hosts (WEBSPAM-UK).; **diferencia_con_la_nuestra**: Son el antecedente conceptual directo de la señal (a): 'lo que dicen tus vecinos de enlaces no coincide con lo que dices tú'. No hay que presentarla como idea nueva. Lo nuevo sería aplicarla a la reutilización de dominios, a nivel host, con embeddings modernos (los de CC de 2026 y los de texto) y con confirmación temporal.
- **nombre**: AlNoamany, Weigle y Nelson, 'Detecting off-topic pages within TimeMaps in Web archives' (IJDL 2016), y su Off-Topic Memento Toolkit (otmt); **tipo**: paper; **url**: https://arxiv.org/abs/1806.06870; **que_hace**: Detecta cuándo las capturas archivadas de una URL dejan de tratar el tema original (dominio vendido, parking, spam) con similitud de texto entre mementos. El 24 % de los TimeMaps muestreados tenía páginas fuera de tema, con una precisión media de 0.89. Hay herramienta en pip (otmt).; **diferencia_con_la_nuestra**: Es la técnica previa de la etapa (2), la confirmación con Wayback. Opera en colecciones curadas de Archive-It, no busca abuso de dominios expirados ni mide autoridad o atención. Conviene reutilizarla como baseline o componente, no presentarla como aporte.
- **nombre**: James Brockbank (Digitaloft), reportado por Search Engine Journal: 'ChatGPT recommendations potentially influenced by hacked sites' (9 jul 2025); **tipo**: reporte; **url**: https://www.searchenginejournal.com/chatgpt-recommendations-potentially-influenced-by-hacked-sites/550788/; **que_hace**: Con pruebas manuales encontró que ChatGPT cita sitios hackeados y dominios expirados reutilizados. Un caso es el dominio de una organización benéfica de artes del Reino Unido, con más de 9,000 dominios de referencia (BBC, CNN, Bloomberg), convertido en recomendador de casinos. El propio artículo dice que 'not a comprehensive study'.; **diferencia_con_la_nuestra**: Es la única evidencia que encontré sobre H3 (si los zombis capturan citas de LLM), y es anecdótica. No hallé una medición sistemática con controles emparejados por centralidad. Ahí está el hueco más claro para nuestra idea.

### Que agrega la nuestra

Lo que sí aporta, con evidencia de que no está hecho:
(1) Medir la atención algorítmica que heredan los zombis, no solo su tráfico de usuarios. So et al. (2022) y EchoLoc (2026) miden tráfico residual por DNS. Nadie mide de forma sistemática si los dominios reanimados rankean y si los LLM los citan más o menos que hosts de la misma centralidad. Solo existe la anécdota de Brockbank (SEJ, 2025). H2 y H3 son el hueco real.
(2) Una señal de cribado abierta y barata que no necesita archivo: el desacuerdo entre el vecindario de enlaces (embeddings de hosts de Common Crawl, publicados el 7 sep 2026) y el contenido actual. No encontré a nadie que use esos embeddings para detectar reutilización de dominios. El propio Common Crawl solo los evaluó para spam genérico contra Anti-TrustRank, con correlación cercana a cero y mejor desempeño en los casos difíciles. Ojo: el concepto de desacuerdo entre enlaces y contenido existe desde 2005–2007 (Mishne, Benczúr, Castillo). Lo nuevo es la aplicación, a nivel host y con confirmación temporal.
(3) Una estimación de prevalencia reproducible con datos abiertos (sin feed de WHOIS ni telemetría DNS propietaria), sobre hosts ordenados por autoridad de enlaces y con precisión medida e intervalos. Las cifras que ya existen (Backlinking.com: 12.1 % de los dominios subastados por USD 3,000 o más; Infoblox: unos 65 mil re-registros al día; EchoLoc: más de 9 mil maliciosos en un mes) salen de subastas o de DNS, con metodología cerrada o sin precisión reportada.
(4) Un dataset público etiquetado de dominios reutilizados con su evidencia (Wayback y contenido). No encontré ninguno: el de EchoLoc no parece público, y la lista CC BY 4.0 de jasonzhuyansen en Hugging Face es de 581 dominios de redes de enlaces, no de reutilizados.

Lo que NO es nuevo y conviene no venderlo como aporte:
- Detectar el cambio de tema con Wayback: lo hacen otmt, Karma.Domains y SpamZilla.
- Clasificar con un LLM el contenido reutilizado: EchoLoc.
- Agrupar operadores por IDs compartidos: Purchased Fame y la práctica estándar de huellas de PBN.
- La demo por dominio: se parece a productos que ya existen.
- El bandido para repartir el presupuesto: es un detalle de ingeniería, no un hallazgo.

Correcciones a la ficha:
- 'Nadie publica cuánto hay' es falso desde 2026 (Infoblox, Backlinking.com, EchoLoc).
- Los embeddings vienen en float16 normalizados L2, en 14 shards de alrededor de 1 GB (unos 14 GB, no 27). La licencia es 'commoncrawl-tou' (los Terms of Use de CC). La ficha dice que 'additional versions are currently not planned', así que no habrá series de embeddings en el tiempo.
- El modelo trata los enlaces como no dirigidos. El vector del zombi incluye los enlaces salientes que agregó el nuevo dueño (hacia casinos y su red), lo que contamina la supuesta 'vista histórica'.

### Como reformular para ser mas nueva

Cambios concretos, todos dentro de 2 semanas y del presupuesto:

1) Que la tesis sea la medición y el detector el instrumento. Por ejemplo: 'Autoridad residual: ¿cuánta atención algorítmica siguen comprando los dominios reanimados?'. Hay que meter una versión reducida de H3 en el MVP:
- palabras clave con ranking (ranked keywords) de DataForSEO para los zombis confirmados contra controles emparejados por harmonic centrality y categoría (cuesta pocos dólares);
- un panel de 200–300 prompts comerciales (apuestas, préstamos, salud, reseñas) en dos APIs con búsqueda, para contar citas a zombis contra controles.
Así el hallazgo deja de ser 'existe el fenómeno', que ya es conocido.

2) Corregir la vista de enlaces para que de verdad sea histórica. Hay que construir el vecindario con los enlaces entrantes (aristas del grafo de hosts de CC) y comparar tres cosas: el promedio de los embeddings de quienes enlazan al host, el vector propio del host (que mezcla sus enlaces salientes) y el texto actual. El desacuerdo de tres vías es más defendible y más original que un kNN sobre el vector propio.

3) Aprovechar el desfase temporal como experimento natural. El grafo es de nov 2025 a ene 2026 y el contenido de CC-MAIN-2026-47, así que en los hosts reanimados durante 2026 la vista de enlaces es anterior a la reanimación. Además, el 'antes' se puede sacar de crawls viejos de Common Crawl (índice columnar de 2023–2025) en lugar de Wayback, y Wayback queda solo para fechar la brecha. Eso reduce la dependencia del límite de unas 24 peticiones por minuto y de los bloqueos de septiembre de 2026.

4) Cambiar el marco muestral. Si H2 dice que los zombis tienen autoridad sin audiencia, muestrear del top 1M de Tranco (que mide popularidad) los deja fuera por construcción. Hay que muestrear por harmonic centrality de CC (por ejemplo, el top 1M de hosts por HC dentro de los embeddings) y usar Tranco y CrUX como variables de resultado.

5) Evaluar contra los baselines que sí existen, no solo contra Moz Spam Score:
- (a) cambio de tema solo con Wayback o CC, al estilo otmt, Karma o SpamZilla;
- (b) un LLM sobre el contenido actual sin historia, al estilo EchoLoc;
- (c) 'centralidad alta sin tráfico'.
El aporte es el lift de la vista de enlaces sobre (a) y (b), y las curvas de confirmados por consulta.

6) Usar etiquetas gratis para medir recall:
- Wikipedia:Link rot/Usurpations, donde los editores marcan dominios 'usurped';
- los casos que publican Backlinking.com, EchoLoc (squirrel-run.com, weavingroom.com, buywithmurphy.com) y Brockbank;
- Retraction Watch Hijacked Journal Checker;
- la lista CC BY 4.0 de jasonzhuyansen para validar los clústeres de operadores;
- rebrandings y adquisiciones conocidas como controles negativos.

7) Entregar como aporte permanente el dataset abierto de zombis confirmados con su evidencia, más los scores derivados (no los vectores, por los Terms of Use de CC), y presentar la API como 'acta de defunción' para quien compra menciones. Ese es el usuario que hoy no atiende ningún producto (SpamZilla y Karma atienden al reanimador).

8) Reencuadrar las afirmaciones: cambiar 'nadie mide cuánto hay' por 'nadie lo mide con datos abiertos, sobre el grafo de autoridad, con precisión reportada ni con su efecto en buscadores y LLM'. Citar Domain-Z, So et al., EchoLoc y Purchased Fame como el linaje del problema, y a Benczúr y Castillo como el del método.

### Confianza

media

### Limitaciones de la busqueda

Qué fallo o no pude revisar:
- Scholar Gateway devolvió ACCESS_DENIED, igual que en la corrida anterior. No pude buscar en el texto completo de ACM DL, IEEE Xplore ni USENIX; usé OpenAlex (búsqueda y 'cited-by' de Purchased Fame, So 2022, Domain-Z y Dropcatching), la API de arXiv, búsqueda web y lectura directa de PDFs. El PDF de EchoLoc sí lo leí completo, igual que las secciones relevantes de Purchased Fame.
- No leí el informe original de Backlinking.com: casino.org dio 403 y solo vi la cobertura en CCN, Casino.org y Techora, así que no conozco su método de clasificación. Tampoco leí completa la metodología de la serie 'Dropcatch' de Infoblox; las cifras vienen de la cobertura y de fragmentos.
- No verifiqué si EchoLoc publicó código o datos.
- No busqué literatura en chino sobre SEO de sombrero negro con dominios viejos (老域名, 蜘蛛池), que podría tener mediciones parecidas.
- No probé funciones de pago de Ahrefs, Semrush, Majestic, DomainTools ni LinkResearchTools, por si alguna compara los temas de los backlinks con el contenido actual. Las páginas de Karma.Domains y SpamZilla son marketing del propio proveedor.
- No consulté Google Patents directamente, y los internos de SpamBrain no son observables.
- La búsqueda de estudios sistemáticos sobre citas de LLM a dominios reutilizados solo dio una anécdota (Brockbank). Podría haber trabajos de 2026 con otro vocabulario.
- arXiv por palabra clave no encontró nada para 'expired domain(s)' en SEO, pero sus consultas exactas son frágiles.

Qué sí cubrí: más de 20 formulaciones en inglés en WebSearch, 8 en OpenAlex, 9 en arXiv, 18 en GitHub (lo más cercano es threatexpress/domainhunter, con 1.7k estrellas, pero sirve a red teams para elegir dominios expirados, el uso contrario; lo demás tiene 0 estrellas) y búsquedas de datasets, modelos y Spaces en Hugging Face (incluí la ficha de commoncrawl/web-graph-embeddings y su Space web-graph-knn).

## Revisión de factibilidad (revisor independiente)

### Factible en 2 semanas

si_con_recortes

### Ruta critica

- Día 0 (25-26 nov). Pedir la autorización del profesor con un párrafo y un plan B. Liberar al menos 40 GB de disco (hoy hay 21 GB libres) o conseguir un SSD externo. Reparar Docker Desktop (hoy el daemon devuelve error 500) y darle unos 5 GB de RAM. Abrir el repo público con LICENSE Apache-2.0, README, docker-compose.yml de esqueleto y BITACORA.md, y hacer el primer commit. El historial de commits es la evidencia contra la sospecha de 'vibe coding'.
- Día 1. Primera puerta: ¿la señal existe? Bajar los 14 shards de embeddings (13.15 GB, unos 10 min a ~25 MB/s) uno por uno y conservar solo dos cosas: los vectores del top ~2 M de hosts por centralidad (~0.5 GB en float16) y el universo. Con regex sobre el wikitext que da la API de Wikipedia, juntar 300-1,000 dominios con `url-status=usurped` y armar controles emparejados por centralidad. Revisar a mano 20 vecindarios de enlaces de dominios usurpados. Si los vecinos no reflejan la identidad vieja en la mayoría de los casos, la señal central pasa a ser la deriva temporal antes de construir más.
- Día 2. Universo y almacenamiento: leer en streaming el archivo de ranks de hosts del grafo nov-dic-ene (5.57 GB gz) con zcat y awk, quedarse con el top ~300 k dominios por harmonic centrality que tengan embedding y cruzarlo con Tranco y con CrUX (CSV de zakird/crux-top-lists, sin BigQuery). Crear el esquema de Postgres y un índice FAISS exacto (IndexFlatIP), que basta para 300 k × 128.
- Día 3 (corre de noche). ingest-content del presente: DuckDB sobre los 300 Parquet del índice columnar de CC-MAIN-2026-47, filtrando host en el universo, path '/', estado 200 (o redirect seguido) y content_languages eng. Se leen unos 20-35 GB de columnas y tarda de 1 a 2 h. Después, una cola asyncio de peticiones por rango a los WARC con semáforo (10-20) y backoff ante 503.
- Día 4. trafilatura en ProcessPool y embeddings con bge-small. Repetir el pipeline con un crawl histórico de CC (CC-MAIN-2019-51 o uno de 2018), que da el 'antes' de todo el universo en lote sin depender de Wayback. Etiquetar tema y 'sumidero comercial' con claude-haiku-5-5 por Message Batches, con effort bajo o thinking desactivado para no pagar tokens de razonamiento.
- Día 5. Score v1 con cuatro componentes: (a) desacuerdo entre vistas, es decir, el texto y el tema propios contra los de los k vecinos de enlaces, en z-score dentro del vecindario; (b) deriva temporal entre 2019 y 2026; (c) prior de sumidero comercial; (d) autoridad sin audiencia (HC alta sin CrUX). Baselines: spam score bulk de DataForSEO, deriva sola y 'centralidad alta sin CrUX'.
- Día 6. Segunda puerta, el piloto: precisión@100 por estrato con revisión manual de 100 casos, y recall contra los dominios usurpados de Wikipedia. Ajustar los pesos. Si el desacuerdo entre vistas no agrega lift sobre la deriva sola, se reporta como hallazgo y la señal queda como un componente más. Esto se decide aquí y no se cambia el día 12.
- Día 7. Worker de confirmación sobre Redis Streams con consumer group y ack, para que reanude tras un kill sin duplicar. Token bucket de 15-20 por minuto hacia Wayback CDX, caché de respuestas, detección de la brecha de inactividad y del cambio de régimen de digests. RDAP solo para los confirmados. Lanzar la cola sobre el top ~1,500 (1.5-2 h).
- Día 8. Explicaciones con Haiku en lote para los candidatos. Tráfico histórico bulk de DataForSEO (mensual desde oct 2020) para los confirmados y sus controles, que da H2 y una respuesta parcial y barata a H3 ('¿rankean?').
- Día 9. Validación manual de 200 casos estratificados (4-6 h de André) en una vista de etiquetado del propio tablero. Curvas de precisión@k con IC y prevalencia en el universo. Separar los casos de ajuste de los de evaluación.
- Día 10. FastAPI /domain/{d} que entrega el resultado por etapas (SSE), con timeout por etapa, caché en Redis y modo sin red para los dominios precalculados.
- Día 11. Tablero: tabla de candidatos revisados con evidencia, línea de tiempo, títulos de antes y después lado a lado, la gráfica 'autoridad sin audiencia' y el lift contra los baselines.
- Día 12. Compose final con perfiles `demo` y `batch`, healthchecks y README corto. CI que valide `docker compose config` y construya las imágenes. Decidir el hosting (laptop con túnel, Space Docker de HF o VPS). Abrir el PR con proyecto.yaml en la rama tarea-12-proyecto-final del repo del profesor.
- Día 13. Tres ensayos de la demo, lista de dominios precalculados, video de respaldo y diapositivas de arquitectura y de 'qué fue difícil'.
- Día 14. Colchón. Si el examen cae el 7 de diciembre (solo 12 días), se juntan los días 11 y 12, el tablero se reduce a tabla y línea de tiempo y se pierde la gráfica de lift en vivo (queda como imagen).

### Recortes recomendados

- Universo: 300 k hosts de mayor harmonic centrality que tengan embedding, solo en inglés (campo content_languages del índice), en lugar de una muestra de Tranco. Los zombis tienen autoridad pero poco tráfico, así que una lista de popularidad como Tranco los subrepresenta. Tranco queda como covariable.
- El 'antes' sale de crawls históricos de Common Crawl (verificado: existen el índice columnar de 2016-50 y 2019-51 y el CDX de 2016) y se baja en lote por rangos. Wayback baja de 5,000 a ~1,500 consultas CDX y ya no descarga snapshots: solo aporta la serie de capturas y la brecha.
- Fuera del MVP: el bandido (queda prioridad por score), los clústeres de operadores y los IDs de Analytics/AdSense (la regex queda escrita como extensión), la propagación a 52.9 M, el panel sistemático de citas de LLM (queda un prompt en la demo), RDAP masivo y el mapa 2D de clústeres.
- Cambiar Moz (USD 0.0067 por URL) por el spam score bulk de DataForSEO (USD 0.024 por llamada de hasta 1,000 dominios), y BigQuery por los CSV de zakird/crux-top-lists.
- Agregar el tráfico histórico bulk de DataForSEO (USD 0.12 por 1,000 dominios, mensual desde oct 2020). Sustituye buena parte del panel de citas para H3 y además fecha la reanimación por el salto de tráfico.
- Cambiar la etiqueta de recall: en lugar de '~50 casos de prensa', usar dominios marcados `url-status=usurped` en Wikipedia (155,564 artículos los contienen, licencia CC BY-SA). Una muestra de 2-5 k artículos por API da cientos o miles de positivos.
- Bajar las promesas. 'Prevalencia en el top 1M' pasa a 'prevalencia en el universo de 300 k hosts centrales, con IC'. 'Pocos segundos' pasa a 'menos de 45 s con resultados por etapas'. 'Precisión ≥70 % @1,000' pasa a una meta de piloto, y el número real se reporta salga como salga.
- No usar WebOrganizer/TopicClassifier: su tarjeta no declara licencia. El tema se obtiene con Haiku en lote o zero-shot con bge-small.
- No meter en la ruta crítica el modo 'cualquier dominio de los 52.9 M'. En vivo se cubren los ~2 M hosts guardados; si el dominio queda fuera, se dice 'sin vista de enlaces' y se muestra solo la línea de tiempo.
- Mínimo para que la demo impresione. Precalculado: scores del universo, 30-50 casos revisados a mano con evidencia, caché de Wayback para ~1,500 candidatos, lift contra los baselines y la gráfica de autoridad contra audiencia. En vivo (menos de 1 min): el dominio que proponga el profesor recorrido por etapas, un `docker compose kill worker` seguido de su reanudación, y un prompt comercial con citas pasado por el detector.

### Costo estimado usd

Total realista del MVP: USD 60-100 sin hardware. Con colchón, un VPS y repeticiones, el techo es ~USD 200. Desglose: (1) Datos abiertos (embeddings y grafo de CC, índice y WARC, Tranco, CrUX por CSV, Wayback, RDAP, Wikipedia): USD 0. (2) claude-haiku-5-5 por Message Batches (USD 0.10 por M de tokens de entrada y 0.50 de salida, con 50 % de descuento en lote): etiquetar tema y sumidero comercial de 300 k portadas actuales cuesta ~USD 14 (240 M de tokens de entrada + 9 M de salida, ya con descuento), las 300 k históricas otros ~USD 14, y las explicaciones de ~2 k candidatos menos de USD 5. Subtotal ~USD 30-35, siempre que el thinking vaya apagado o con effort bajo; si no, los tokens de razonamiento se cobran como salida. (3) DataForSEO vía treg: spam score bulk de 300 k en 300 llamadas a USD 0.024 (una reseña de treg reporta un costo real del doble) da USD 7-15; tráfico actual bulk de 300 k en 300 llamadas a USD 0.0124 da ~USD 4; tráfico histórico de 10-20 k dominios a USD 0.124 por cada 1,000 da USD 1-3. Subtotal USD 12-22. (4) Claude web search para la demo y pruebas (USD 10 por 1,000 búsquedas + tokens): menos de USD 10. (5) AWS Athena como respaldo para consultar el índice columnar: menos de USD 5 (estimación). (6) Hosting: USD 0 con la laptop más un túnel o un Space Docker gratuito de HF (no lo verifiqué); un VPS de 4-8 GB costaría ~USD 10-25 al mes (estimación, no verificada). (7) Disco: USD 0 si se libera espacio; un SSD externo cuesta ~USD 50-90 (estimación). Correcciones al costo de la propuesta: Moz sobre 3,000 dominios (USD 20) y BigQuery (USD 10) sobran. Etiquetar con claude-opus-5-5 (USD 4/20) costaría ~USD 570 por pasada en lote sobre 300 k, no USD 500, y no hace falta.

### Riesgos tecnicos

- La validez de la señal es el riesgo número uno. El README de los embeddings dice que son 'direction-blind': mezclan enlaces entrantes y salientes. Un zombi que funciona como nodo de una PBN enlaza hacia casinos, y entonces su vista de enlaces también 'habla de casinos' y el desacuerdo desaparece. Además, la sonda de tema de CC solo llega a macro-F1 0.388 en 24 temas, así que el tema que predicen los enlaces es ruidoso en hosts de grado bajo. Mitigación: la puerta del día 1 con dominios usurpados de Wikipedia, restringir a hosts de grado alto, combinar con la deriva temporal y comprometerse a reportar un resultado negativo.
- La novedad es más estrecha de lo que dice la propuesta. El propio README de CC ya evaluó una señal de spam sobre estos embeddings (gold-AUROC 0.937 contra 0.865 de Anti-TrustRank). Hay trabajo previo sobre dominios re-registrados: Lever et al., 'Domain-Z' (IEEE S&P 2016) y So et al., 'Domains Do Change Their Spots' (IEEE S&P 2022). Lo nuevo defendible es el desacuerdo entre vista de enlaces y vista de contenido para dominios reutilizados con fines de SEO, más la medición de atención. Hay que citar esos trabajos y comparar contra la señal de spam de CC o un proxy.
- Hardware: M2 con 8 GB de RAM y 21 GB libres. El plan de 'disco ~40 GB' no cabe. Los 52.9 M vectores en float16 ocupan 13.5 GB y no caben en RAM. Mitigación: streaming shard por shard (1 GB), conservar solo los subconjuntos, borrar los intermedios y liberar disco el día 0. Docker Desktop no respondía al momento de la verificación.
- Leer el índice columnar es caro: 300 archivos de ~500 MB, ordenados por SURT. Ubicar portadas obliga a leer `url_path` de todas las filas (~51 MB por archivo), unos 20-35 GB por crawl y 1-2 h cada uno; con el crawl histórico son dos corridas. Se vio un 503 pasajero en data.commoncrawl.org. Mitigación: correrlo de noche, reintentos con backoff y Athena como respaldo.
- Hosts sin portada en CC (robots, muestreo), redirects de apex a www o de http a https, sitios que solo renderizan con JS, páginas de parking y muros de cookies. Mitigación: seguir `fetch_redirect`, una clase explícita 'parking/sin texto' y una descarga directa como respaldo, con User-Agent honesto y respeto a robots.txt.
- Desfase temporal: los embeddings salen del grafo nov 2025-ene 2026 (crawls 2025-47, 2025-51 y 2026-04) y el contenido es de nov 2026. Un dominio que murió en 2026 parece 'zombi' si queda estacionado. Mitigación: separar las clases parking, zombi, rebranding y pivote.
- Wayback: el límite no oficial es de ~24 por minuto, una consulta midió 7.3 s y hay protecciones desde sep 2026 que pueden bloquear IPs de datacenter. Mitigación: Wayback solo para el top 1,500, caché persistente, token bucket conservador, nada de evadir bloqueos y el 'antes' desde CC histórico.
- Demo en vivo dependiente de la red del salón: CC CDX, Wayback y la API de Claude pueden tardar o fallar. Mitigación: etapas con timeout que muestran el resultado parcial, caché precalculada para 10-20 dominios probables, hotspot propio y video de respaldo.
- Tasa base baja y falsos positivos: en hosts centrales abundan las plataformas, CDN, acortadores, universidades con contenido diverso, agregadores y medios. La precisión de ≥70 % @1,000 es optimista. Mitigación: listas de exclusión por categoría, estratificación y reportar la precisión medida.
- Fuga en la evaluación: ajustar umbrales sobre los mismos 200 casos validados infla la precisión. Mitigación: partir ajuste y prueba antes del día 6.
- Costo oculto del LLM: Haiku 5.5 tiene el thinking encendido por defecto (effort medium) y esos tokens se cobran como salida. Las respuestas errored o refusal en contenido de apuestas o adulto no tienen fallback del lado del servidor. Mitigación: thinking apagado o effort bajo, manejo de errored en el lote y reintento.

### Riesgos legales y de terminos

- Difamación al nombrar dominios como 'zombi', 'spam' o 'granja'. La sección 2(a) de los Terms of Use de Common Crawl prohíbe expresamente usar el servicio o el contenido en actividades 'defamatory... libelous'. Además, la política de Google exige intención ('primarily to manipulate search rankings') y contenido de 'little to no value', y eso no se mide desde fuera. Mitigación: hablar de 'cambio de identidad detectado' o 'candidato a dominio reutilizado' y nunca de 'abuso' o 'fraude'; mostrar la evidencia con fechas y fuente; revisar a mano todo nombre que aparezca en la demo o el tablero; publicar estadísticas agregadas, no listas; ofrecer una vía de corrección (plantilla de issue o correo) y un aviso visible.
- Redistribución de los embeddings: la licencia es 'commoncrawl-tou' (verificada en la tarjeta de HF), un permiso limitado, intransferible y que no se puede sublicenciar. No se suben al repo ni los vectores ni el índice FAISS, porque el índice contiene los vectores. El repo trae el script que los baja de HF y, como mucho, scores derivados con atribución.
- Contenido rastreado (CC y Wayback): no republicar páginas. Se guardan hashes, títulos y fragmentos muy cortos, y se enlaza a la captura original. Respetar los términos del Internet Archive sobre tasa y redistribución, y no evadir bloqueos ni protecciones, lo que además cae en la línea de alcance del proyecto.
- Datos comerciales (DataForSEO vía treg): los términos de este tipo de proveedor suelen prohibir redistribuir los datos crudos. Por eso el spam score y el tráfico estimado se quedan en archivos ignorados por git y solo se publican agregados.
- Licencias de las listas: Tranco exige atribución y mezcla fuentes CC BY-NC 4.0 (Radar) y CC BY-SA 4.0 (CrUX), según su propio sitio. El repo zakird/crux-top-lists no trae archivo de licencia. CrediBench es CC BY 4.0 y las marcas de Wikipedia son CC BY-SA. Se descargan en tiempo de ejecución, no se re-alojan, y se citan en el README.
- Doble uso: una lista de dominios muertos que conservan autoridad y todavía rankean sirve como lista de compras para dropcatchers y SEO black-hat. Mitigación: nada de exportación masiva ni ranking público de 'mejores zombis', límite de tasa en /domain y el producto presentado como verificación para quien compra menciones y para brand safety.
- Exposición a contenido de apuestas, farmacia o adulto: en el tablero, los dominios van sin hipervínculo o con rel='nofollow ugc' para no pasarles autoridad ni tráfico, y en la demo se filtra el contenido adulto.
- Datos personales: RDAP casi siempre viene redactado, pero no se guardan contactos. La rúbrica pide que el repo público no tenga datos personales. Las llaves de API van en .env ignorado y con escaneo de secretos.
- Descarga directa de sitios (solo como respaldo): User-Agent honesto con URL de contacto, respeto a robots.txt y una petición por host. La API de Wikipedia pide un User-Agent con contacto: André pone el suyo.

### Mapeo al curso

- Pipelines de datos: capa de lote con etapas idempotentes (ingest-embeddings, ingest-content del presente y del histórico, score, confirm, exposure), Parquet y DuckDB, todo reproducible con `make batch`. El servicio reutiliza las mismas funciones para un solo dominio.
- Terminal y bash: descargas por rango con curl, filtrado en streaming del archivo de ranks de 5.6 GB con zcat y awk, verificación SHA-256 contra el manifest.json del dataset y un Makefile como orquestador.
- Regex: extraer de wikitext las citas con `url-status=usurped`, normalizar hosts y SURT, parsear encabezados WARC y líneas CDX, detectar firmas de páginas de parking y palabras de sumidero comercial, y (como extensión) los IDs UA-, G- y ca-pub-.
- Git y GitHub: repo público con Apache-2.0, issues y PR por etapa, BITACORA.md, Actions que validan `docker compose config` y construyen las imágenes, y el PR con proyecto.yaml en la rama tarea-12-proyecto-final.
- Contenedores: Compose con api (FastAPI), worker, redis, postgres y web, más un perfil `batch` separado. Volúmenes para FAISS y DuckDB, healthchecks e imágenes arm64/amd64. Demo de `docker compose kill worker` con reanudación.
- Python: trafilatura, sentence-transformers (bge-small), FAISS, DuckDB, pyarrow, FastAPI y el SDK de Anthropic para Batches.
- APIs: peticiones HTTP Range (206) a data.commoncrawl.org, CDX de CC y de Wayback, RDAP, API del Hub de HF, API de Wikipedia, DataForSEO vía treg y Claude (Message Batches y web search). Manejo de 429 y 503, backoff y token bucket.
- Concurrencia: asyncio con semáforo para miles de peticiones por rango y asyncio.gather con timeouts para las etapas de la consulta en vivo (I/O). multiprocessing/ProcessPool para trafilatura y embeddings (CPU, por el GIL). Un hilo de fondo para el token bucket del worker, si se quiere mostrar threading.
- Arquitectura de sistemas: cola confiable con Redis Streams (consumer groups y ack, reanudación sin duplicados), caché Redis con TTL para respuestas de Wayback y CC, Postgres como OLTP (candidatos, validaciones, evidencia) frente a DuckDB como OLAP del lote, FAISS como almacén vectorial y la separación entre capa de lote y capa de servicio.

### Plan de demo en vivo

Duración: 8-10 min, sin código. (1) Una diapositiva con el problema: la política de Google de expired domain abuse, citada literal con su ejemplo 'Casino-related content on a former elementary school site' (página actualizada el 2026-11-23), y la idea de que las métricas de autoridad heredan los enlaces del muerto. (2) Una diapositiva de arquitectura con la capa de lote (CC, embeddings, índice columnar, WARC, crawl histórico, score, cola de Wayback) y la capa de servicio. (3) En vivo, un caso preparado y revisado a mano (elegido entre los confirmados, por ejemplo un dominio citado en Wikipedia como usurpado). La pantalla se llena por etapas mediante SSE: vecinos de enlaces (instantáneo, desde FAISS local) → portada actual desde CC-MAIN-2026-47 por rango (1-3 s) → portada de 2019 desde CC histórico (1-3 s) → serie de Wayback CDX con la brecha marcada (7-30 s, con timeout y caché) → veredicto con títulos antes y después lado a lado y la explicación de Haiku (3-5 s). Meta: menos de 45 s. (4) En vivo, el dominio que diga el profesor. Lo más probable es que sea un sitio legítimo, y el sistema debe decir 'sin cambio de identidad' con evidencia; eso también demuestra que el detector funciona. Si el dominio no está en los ~2 M guardados, se muestra 'sin vista de enlaces' y solo la línea de tiempo. (5) En vivo, la robustez: con la cola de confirmación corriendo, `docker compose kill worker`, se levanta de nuevo y se ve que reanuda sin repetir peticiones (contador en el tablero). (6) Precalculado: la tabla de candidatos revisados por categoría, la curva de precisión@k con IC contra los baselines (spam score, deriva sola) y la gráfica 'autoridad sin audiencia' (percentil de HC contra tier de CrUX y tráfico histórico). (7) Cierre con un prompt comercial a Claude con web search; cada dominio citado pasa por el detector. Si la red falla, se muestra la corrida grabada. Respaldo general: caché para 10-20 dominios probables, hotspot propio y video completo de la demo.

### Cumple rubrica

Repo público, open source y con licencia: sí. El código va con Apache-2.0. Ojo: los vectores de CC (Terms of Use de CC, no sublicenciables), los datos de DataForSEO y las páginas rastreadas no se suben; el README explica cómo bajarlos. Docker/Compose con README corto: sí, con dos perfiles. `demo` levanta api, web, postgres y redis con resultados derivados precalculados. `batch` reconstruye todo, pero tarda horas y pide 15-20 GB de descarga, así que no es 'fácil en cualquier máquina'. La rúbrica revisa 'que el Compose sea válido y la demo responda, si declaras una': si se declara una URL, tiene que estar arriba el día de la revisión. Accesible desde la web o fácil de correr: el modo demo sí. La consulta en vivo de dominios nuevos necesita bajar los embeddings una vez (~10 min, 13 GB). El hosting puede ser la laptop con túnel, un Space Docker gratuito de HF (no lo verifiqué) o un VPS barato; el profesor ofrece buscar una opción gratis. Evitar datos simulados: es un punto fuerte, todo es real (CC, Wayback, CrUX, Wikipedia, DataForSEO). Demo en vivo sin código: sí, por etapas, con respaldo. 'No vibe coding el día antes': depende de que haya commits diarios desde el 26 nov, BITACORA.md y de que André pueda explicar las decisiones (las puertas de los días 1 y 6 son buen material para 'qué fue difícil'). Autorización del profesor: pendiente, es el paso del día 0. Entrega: PR propio con estudiantes/<login>/proyecto-final/proyecto.yaml en la rama tarea-12-proyecto-final. Complejidad técnica real: alta (pipeline de lote, cola resistente, índice vectorial, dos vistas y validación). Narrativa: conecta de forma natural con el internet muerto ('cadáveres reanimados para vender'), aunque mide autoridad reciclada y no texto sintético; conviene decirlo abiertamente.

### Verificaciones hechas

- API de HF, commoncrawl/web-graph-embeddings: existe, público, sin gate, creado el 2026-07-27, última modificación el 2026-09-07, 227 descargas. Licencia 'other' con license_name 'commoncrawl-tou', es decir, los Terms of Use de CC.
- Tamaño real de los embeddings: 14 Parquet que suman 13.15 GB (12.25 GiB), en float16 y normalizados L2, con 52,913,544 filas (4 M por shard). La cifra de '~27 GB float32' de la propuesta es incorrecta.
- README de los embeddings: grafo cc-main-2025-26-nov-dec-jan (crawls 2025-47, 2025-51 y 2026-04), grado ≥ 8, 'direction-blind', transductivo (sin vector para hosts nuevos), 'experimental... additional versions are currently not planned'. Ya reporta una sonda de spam (gold-AUROC 0.937 contra 0.865 de Anti-TrustRank) y una de tema (macro-F1 0.388 en 24 temas).
- Estructura del Parquet (metadatos con DuckDB 2.0.1): 4 grupos de ~1 M de filas por shard, con ~245 MB de embedding por grupo. Las filas van ordenadas por host invertido, así que no se puede podar por host_key y hay que bajar todo una vez. DuckDB lee el float16 como FLOAT[] sin problema.
- Ancho de banda medido: 100 MB en 4.2 s desde HF (~25 MB/s) y en 3.5 s desde data.commoncrawl.org (~30 MB/s). Bajar los embeddings completos toma unos 9 min.
- Space commoncrawl/web-graph-knn (búsqueda kNN pública): en PAUSA, no sirve de respaldo. El Space del mapa 2D sí está activo. El repo de código commoncrawl/web-graph-embeddings es Apache-2.0.
- Ranks del grafo (curl -sI, HTTP 200): para nov-dic-ene, que es el grafo de los embeddings, hosts 5.57 GB y dominios 2.40 GB; para may-jun-jul 2026, 4.82 y 2.35 GB; para ago-sep-oct 2026, 4.81 y 2.54 GB.
- Índice de CC-MAIN-2026-47: collinfo lo da como el último crawl. cc-index-table.paths trae 900 rutas (300 en el subset warc), de ~504 MB cada archivo, con 4 grupos de ~1.65 M de filas ordenados por SURT; url_path pesa ~51 MB por archivo. El CDX devolvió la portada de wikipedia.org en el crawl.
- Petición por rango a un WARC de CC-MAIN-2026-47: HTTP 206, 30,205 bytes en 0.22 s, con un registro WARC válido y su <title>.
- Crawls históricos: el índice columnar de CC-MAIN-2016-50, 2019-51 y 2022-49 existe, y el CDX de 2016-50 responde. El 2022-49 dio un 503 una vez y luego 200 en tres reintentos: hay throttling pasajero.
- Wayback CDX: una consulta (nasa.gov, colapso mensual) devolvió 324 capturas en 7.3 s, con HTTP 200 y sin 429. El límite de ~24 por minuto no lo verifiqué.
- RDAP (rdap.org): responde en 0.38 s con eventos registration, expiration y last changed.
- Tranco top-1m.csv.zip: 9.7 MB. Su sitio indica las fuentes y licencias: Radar con CC BY-NC 4.0 y CrUX con CC BY-SA 4.0.
- CrUX sin BigQuery: zakird/crux-top-lists (863 ★, último push el 2026-11-10) trae CSV mensuales hasta 202610 más current.csv.gz (8.8 MB). El repo no tiene archivo de licencia.
- CrediBench: credi-net/CrediBench en HF, CC BY 4.0, 1,015 descargas.
- Modelos de texto en HF: BAAI/bge-small-en-v1.5 (MIT, 133 MB) y all-MiniLM-L6-v2 (Apache-2.0, 91 MB) corren en CPU (no los ejecuté). WebOrganizer/TopicClassifier pesa 550 MB, usa gte-base y no declara licencia.
- Laptop: Apple M2, 8 GB de RAM, 8 núcleos y 21 GB libres de 228 GB. Docker 29.1.3 está instalado, pero `docker info` devolvió error 500 (daemon no disponible).
- Catálogo de treg (catalog_get, sin llamadas): spam score bulk de DataForSEO a USD 0.02436 por llamada de hasta 1,000 objetivos (una reseña reporta un costo real ~2×); tráfico bulk a USD 0.01236 por 1,000; tráfico histórico bulk (mensual desde oct 2020) a USD 0.1236 por 1,000; Moz a USD 0.006667 por URL; SE Ranking a USD 0.002685.
- Skill claude-api (tabla en caché al 2026-11-03): claude-haiku-5-5 existe, cuesta USD 0.10/0.50 por M de tokens hasta 100K de prompt, Batches da 50 % de descuento y el thinking viene encendido por defecto. claude-opus-5-5 cuesta USD 4/20.
- Política de Google (spam-policies, actualizada el 2026-11-23): el texto de 'Expired domain abuse' incluye el ejemplo de casino en una antigua escuela primaria y exige 'primarily to manipulate search rankings' más 'little to no value'.
- Terms of Use de CC (7 mar 2024): licencia 'limited, non-assignable, non-transferable, non-sublicensable'; la sección 2(a) prohíbe usos 'defamatory... libelous'; la 9 trae indemnización.
- Trabajo previo (Crossref y Semantic Scholar): Lever et al., 'Domain-Z' (IEEE S&P 2016, 83 citas), y So et al., 'Domains Do Change Their Spots' (IEEE S&P 2022; residual trust medido con honeypots, sin SEO). En arXiv, 'Zombies in Alternate Realities' (2605.06880, may 2026) trata de integraciones DNS (PKI, ENS, Maven), no de SEO. arXiv no devolvió nada sobre 'expired domain' más SEO ni sobre 'private blog network'. No revisé Google Scholar ni las actas de USENIX y CCS fuera de arXiv.
- Etiqueta gratuita: 155,564 artículos de Wikipedia en inglés contienen `url-status=usurped`. De 43 artículos extraje 24 dominios (por ejemplo kotaku.com.au, highbeam.com, findarticles.com, royal-navy.org).
- Cobertura de esa etiqueta: 18 de 24 dominios usurpados (75 %) tienen al menos un host con vector en los embeddings de CC. Se comprobó leyendo solo las columnas host_key y domain_key de los 14 shards en 24.7 s.

### Veredicto general

Factible en ~2 semanas con recortes. La plomería está comprobada: los embeddings existen y pesan 13 GB, no 27; el índice columnar, los rangos WARC, Wayback CDX, RDAP y las listas responden; los costos son bajos. Lo que de verdad pone en riesgo el proyecto es otra cosa. (1) No se sabe si la señal entre vistas funciona: los embeddings no distinguen la dirección de los enlaces, así que un zombi usado como nodo de PBN hereda vecinos comerciales, y la sonda de tema de CC es moderada (F1 0.388). (2) Las restricciones de la laptop: 8 GB de RAM, 21 GB libres y Docker caído hoy. (3) El calendario: el examen puede caer desde el 7 de diciembre y la autorización sigue pendiente. Hay que cambiar tres cosas del diseño. Primero, el 'antes' debe salir en lote de crawls históricos de CC y no de Wayback, que queda solo para la serie de capturas del top ~1,500 y para la demo. Segundo, la etiqueta de terreno gratuita y real son los dominios `url-status=usurped` de Wikipedia: 155 k artículos, con 75 % de cobertura en los embeddings según la muestra. Tercero, H3 se puede responder barato con el tráfico histórico bulk de DataForSEO. También hay que acotar la novedad. CC ya probó una señal de spam con estos mismos vectores (AUROC 0.937), y existe trabajo previo sobre dominios re-registrados (Domain-Z 2016; So et al. 2022). Lo nuevo y defendible es el desacuerdo entre la vista de enlaces y la de contenido aplicado a dominios reutilizados para SEO, la estimación abierta con precisión medida y el cruce con atención; esos trabajos deben citarse. Recomiendo seguir con dos puertas explícitas: el día 1 (vecindarios de los usurpados) y el día 6 (precisión@100 y lift sobre la deriva sola). Si la señal falla, el proyecto se sostiene igual como un detector de deriva temporal con validación honesta y un resultado negativo documentado. En lo legal, el cuidado principal es el lenguaje y la publicación: 'cambio de identidad', no 'abuso'; evidencia, revisión manual y nada de listas masivas, porque los propios Terms of Use de CC prohíben el uso difamatorio. Los vectores y los datos comerciales no van en el repo.

