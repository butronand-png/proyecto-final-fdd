# Fanout Atlas: las consultas que ningún humano teclea y la curva de CTR de máquina

> Cosecha las sub-consultas ocultas (query fan-out) que los motores de respuesta lanzan al contestar preguntas de compra, estima con captura-recaptura cuántas existen, mide quién ocupa ese espacio (demanda humana, centralidad en Common Crawl, texto sintético) y cuánto pesa la posición en lo recuperado para acabar citado.

Origen: datos, distribucion

## Ficha de la idea

### Problema y usuario

Los motores de respuesta no buscan lo que el usuario escribió: lo reescriben en varias sub-consultas y citan lo que esas sub-consultas recuperan. Chen y Koudas (2026) midieron que la recuperación explica 32 % de qué página se cita dentro de un mismo sitio, contra 2.8 % de las propiedades de la página (mercado de consumo), y que esas sub-consultas rara vez coinciden con Google o Bing. Jiang et al. muestran que los proxies externos recuperan solo ~1/4 de las URLs que cita ChatGPT. Google confirma que AI Overviews y AI Mode usan query fan-out. Ese espacio es invisible: Search Console no lo reporta, las herramientas de keywords miden demanda humana y los trackers comerciales (Promptwatch, Profound) lo guardan como dato propietario y sin barras de error.
Usuarios: (1) responsable de contenido o SEO de una startup, o founder, que planea su inbound con palabras clave humanas y quiere saber qué busca de verdad la máquina, quién ocupa esos resultados y en qué intenciones ganar posición le da más citas; (2) investigador o equipo de calidad de un buscador que quiere auditar si ese espacio es un 'data void' por donde entra contenido periférico o sintético. SEO-Bench (WWW 2026) ya documenta el 'rewritten-query stuffing' como táctica que duplica la manipulación, así que es la superficie que hay que vigilar.

### Pregunta o hipotesis central

¿El fan-out es la puerta por la que la periferia sintética llega a la atención, y ser recuperable ahí vale más que rankear para la consulta humana?
H1: la mayoría de las sub-consultas de los LLM no tiene volumen de búsqueda humano medible (consultas 'solo de máquina').
H2 (data void): lo que rankea para esas sub-consultas es menos central en el grafo (percentil de harmonic centrality), tiene menos tráfico humano y más texto de IA que lo que rankea para la consulta humana original. Si resulta falsa también hay hallazgo: el filtro de recuperación protege a las respuestas de la periferia sintética que midieron Visokay et al.
H3: la recuperabilidad sobre las intenciones del fan-out predice la cita en prompts no vistos con un AUC al menos 0.10 mayor que la posición en Google para el prompt literal, y existe una curva de 'CTR de máquina', P(citado | posición en la lista recuperada), decreciente pero más plana que la curva humana de clics.
H4: el espacio de sub-consultas por prompt es pequeño y de cola pesada: con 15 repeticiones o menos se cubre 90 % o más de la masa de probabilidad. Eso daría el estándar que el frente E no encontró ('¿cuántas repeticiones por prompt?').

### Fuentes de datos

- Claude API (claude-opus-5-5 por defecto, herramienta de servidor web_search tipo web_search_20260209; USD 10 por 1,000 búsquedas más tokens): bloque server_tool_use con la consulta lanzada, web_search_tool_result con la lista ordenada de resultados que vio el modelo (url, title, page_age) y citas con cited_text. Es la única fuente con verdad de terreno de 'recuperado pero no citado' y de su orden.
- Gemini API con grounding de Google Search: groundingMetadata.webSearchQueries y groundingChunks (5,000 prompts gratis al mes, luego USD 14 por 1,000 consultas; precio por verificar). Las URLs llegan como redirecciones que hay que resolver.
- OpenAI Responses API con web_search (USD 10 por 1,000 llamadas más tokens): consulta de cada web_search_call y anotaciones url_citation. Tercer motor, solo para ampliar el universo de sub-consultas.
- Serper (USD 1 por 1,000; llave existente) o DataForSEO SERP en cola estándar (USD 0.0006 por página): top 10-20 de Google para el prompt semilla y para cada sub-consulta única. Línea base y medida del traslape motor-Google (réplica en otro motor del ~1/4 de Jiang et al.).
- Demanda humana de cada sub-consulta: DataForSEO Keywords Data (volumen de Google Ads, hasta 1,000 keywords por tarea; precio por verificar), AI Keyword Data (USD 0.01 por tarea + 0.0001 por keyword) y DataForSEO Labs (USD 0.012 por tarea + 0.00012 por ítem) para dificultad como proxy de esfuerzo.
- Panel de prompts desde demanda real: autocomplete y People Also Ask de Serper + AI Keyword Data; 150 preguntas de compra en 6 verticales.
- Common Crawl: archivos de ranks de dominios y hosts con harmonic centrality y PageRank (2.2 y 4.5 GiB, release ago-oct 2026), cargados en DuckDB. Tranco top 1M y, si BigQuery no se atrasa, CrUX (chrome-ux-report, experimental.popularity.rank) para tráfico humano real por origen.
- Páginas rankeadas y citadas: descarga propia con httpx + trafilatura (longitud, fecha, JSON-LD); detector abierto de Pangram (editlens_Llama-3.2-3B, umbral 0.2, el método de Pew) y Binoculars como segundo detector; Pangram API (USD 0.05 por 100 palabras) solo para calibrar con ~300 páginas.
- Control negativo de falsos positivos: ~2,000 páginas de crawls de Common Crawl de 2019-2021, humanas por construcción.
- Verdad de terreno opcional para un sitio propio: 'grounding queries' de Bing Webmaster AI Performance (solo interfaz, sin API).

### Arquitectura

Docker Compose con 7 servicios: api (FastAPI), worker-llm, worker-serp, worker-fetch, redis (Redis Streams como cola + caché), postgres (hechos y JSON crudo) y web (tablero). DuckDB/Parquet en un volumen para las tablas grandes (ranks de Common Crawl, Tranco, CrUX).
Flujo: panel-builder arma los prompts semilla -> worker-llm lanza K corridas por prompt y motor con asyncio y un semáforo por proveedor (reintentos con backoff ante 429) -> la respuesta cruda se guarda inmutable (JSON comprimido, llave = hash de motor + modelo + prompt + corrida) -> el parser extrae sub-consultas, resultados recuperados con su orden y citas -> normalizador (regex para minúsculas, años y operadores como site:, que se guardan como rasgo; URL a dominio registrable) -> embedder local y clustering en intenciones -> un controlador decide cuántas repeticiones más pedir por prompt según la cobertura estimada -> cola de enriquecimiento: SERP y volumen por sub-consulta (caché en Redis por hash con TTL de 7 días), resolución de redirecciones de Gemini, descarga de páginas (asyncio para red, ProcessPool para extracción de texto y detector) -> join por host contra DuckDB -> modelos (cobertura, void score, modelo de cita) -> API y tablero con el atlas por nicho, la curva de CTR de máquina y el reporte por dominio.
Cada paso es idempotente y reanudable. La demo en vivo usa el mismo camino que el lote, solo con prioridad alta en la cola.

### Algoritmo central

Lo difícil es que el objeto medido es estocástico y no tiene identidad: dos corridas del mismo prompt lanzan sub-consultas distintas y redactadas distinto; además hay que separar el efecto de la posición del atractivo del documento.
(1) Canonicalización: regex para separar operadores (site:, comillas, años) como rasgos; embedding local (bge-small) y clustering aglomerativo con umbral calibrado contra 300 pares etiquetados a mano. Cada clúster es una 'especie' o intención de consulta.
(2) Riqueza y cobertura con captura-recaptura: cada corrida es una ocasión de muestreo. Estimador de incidencia Chao2/ICE para el total de especies por prompt y motor, cobertura de Good-Turing (masa no vista) e intervalo por bootstrap. Es además la regla de paro del pipeline: un prompt deja de repetirse cuando su cobertura estimada pasa de 0.9 o llega a 15 repeticiones.
(3) Void score por sub-consulta: volumen humano, mediana del percentil de harmonic centrality de los hosts del top 10, fracción fuera de Tranco 1M (tier de CrUX si está) y prevalencia sintética del top 10 corregida por el error del detector (Rogan-Gladen con la tasa de falsos positivos medida en el control 2019-2021; versión bayesiana jerárquica como extensión).
(4) Modelo de cita como modelo de clics para máquinas: Position-Based Model, P(citado) = θ_posición x α_documento, ajustado por EM sobre el conjunto realmente recuperado por Claude. Se identifica porque el mismo documento aparece en posiciones distintas entre corridas, sub-consultas y días (LIVE-GEO ya reporta sensibilidad al orden). α se modela con rasgos (tipo y tier del host, frescura por page_age, similitud título-sub-consulta, centralidad, score sintético), lo que pone a prueba el hallazgo entre sitios de Chen y Koudas. Salida: θ_k con intervalos bootstrap, la curva de CTR de máquina. Respaldo si queda mal identificado: logit condicional con efectos fijos por prompt e indicadores de posición.
(5) Backtest: entrenar con 80 % de los prompts y predecir citas en el 20 % restante contra dos líneas base (posición en Google para el prompt literal; popularidad del dominio).
(6) Salida de decisión para un dominio: recuperabilidad por intención y, en versión mínima, un optimizador voraz de cobertura con presupuesto (submodular, garantía 1-1/e): la ganancia esperada de una pieza es la suma, sobre las intenciones que cubre, de frecuencia x α x (θ_nueva - θ_actual); el costo es la dificultad.
Extensión: inyección de marca, las entidades que aparecen en las sub-consultas y no en el prompt (marcas que el modelo trae de memoria).

### Que es nuevo

Combinación nueva (cruza D, G y E); novedad alta en el mapa y media-alta en el método. Ninguna sección de 'Ángulos de proyecto' propone el fan-out como unidad de análisis.
Trabajos más cercanos: Chen y Koudas 2026 (las sub-consultas reescritas explican la cita; datos de ChatGPT, datos y código liberados, sin cruce con demanda humana ni con el grafo); Jiang et al. 2026 (los proxies externos recuperan ~1/4 de las URLs que cita ChatGPT); Promptwatch (seguimiento propietario del fan-out; reportó que site: pasó de ~0.4 % a ~17 % de las sub-consultas); SEO-Bench, WWW 2026 (el fan-out como superficie de ataque); SparkToro (varianza entre corridas, sin estimador); Tian et al. AgentGEO (repara fallos de cita editando la página); la guía de Google de mayo de 2026 (fan-out; 'still SEO'); y las herramientas comerciales (Profound, Peec, Brand Radar), que miden menciones por prompt.
Qué agrega: (a) un mapa abierto y multi-motor del espacio de fan-out con estimación de riqueza, cobertura e intervalos, y una regla de paro por cobertura de especies; (b) el cruce con demanda humana, que produce la métrica 'consultas solo de máquina'; (c) la composición de esos SERP por centralidad, tráfico real y texto sintético, que prueba la hipótesis del data void; (d) la transposición de los modelos de clics de recuperación de información a las citas de LLM, con la primera curva abierta de 'CTR de máquina' con intervalos; (e) una lista priorizada de jugadas legítimas (ser recuperable). Queda por verificar si alguna herramienta comercial ya expone recuperabilidad por sub-consulta.

### Demo en vivo

1) En vivo: alguien del público dicta una pregunta de compra ('best payroll software for a 10-person startup'). El sistema lanza 2 motores x 6 corridas en paralelo y la pantalla muestra las búsquedas que la máquina tecleó de verdad (con año, marcas que ya conoce, a veces site:) llegando una por una y agrupándose en especies, con el contador 'vistas 19, estimadas 31 ± 7, cobertura 78 %' actualizándose. El contraste entre lo que escribió el humano y lo que buscó la máquina es el momento central. Al terminar (~60-90 s, menos de USD 3) aparece la tabla de sub-consultas con su volumen humano (la mayoría en cero), su void score, los hosts que rankean con insignia de centralidad y cuáles resultados terminaron citados. El detector corre en vivo sobre las 5 páginas más citadas.
2) Precalculado: el atlas de 150 prompts con las gráficas de H1-H4, las curvas de cobertura y la curva de CTR de máquina junto a la curva humana de referencia (Ahrefs, Seer), y el backtest (AUC del modelo contra las líneas base).
3) En vivo: se escribe un dominio real y el sistema devuelve en menos de 10 s su recuperabilidad por intención y las jugadas con más citas esperadas por cada 100 respuestas, con intervalo (lee de Postgres y de la caché).
Si la red falla, el mismo flujo se reproduce desde las respuestas crudas guardadas.

### Mvp 2 semanas

Alcance: Claude como motor principal (conjunto recuperado real y su orden) y Gemini para ampliar sub-consultas (nivel gratuito); 150 prompts en 6 verticales, 6 corridas base por prompt y motor y hasta 15 donde la cobertura no llegue a 0.9 (unas 1,800 a 2,700 llamadas).
Semana 1: día 1, criterio de muerte: confirmar que cada API expone la consulta emitida y la lista ordenada (la variante de web_search con filtrado dinámico puede envolver las búsquedas en código; si estorba, probar la variante básica). Después colector, almacenamiento crudo, parser, canonicalización con su conjunto de validación, estimador de cobertura con bootstrap y controlador de repeticiones, SERP con Serper, volumen con DataForSEO y join con ranks de dominio de Common Crawl y Tranco en DuckDB.
Semana 2: descarga de páginas y detector abierto sobre el top 10 de una muestra estratificada de hasta 3,000 sub-consultas, void score, PBM primero sin rasgos y luego con 4 rasgos, backtest, tablero, reporte de recuperabilidad por dominio, Compose, snapshot y README.
Se recorta, en este orden si hay retraso: el optimizador voraz (queda la recuperabilidad por intención), OpenAI como tercer motor, CrUX (lo sustituye Tranco), la dificultad de DataForSEO (proxy con centralidad), el modelo bayesiano jerárquico (queda Rogan-Gladen + bootstrap), la inyección de marca, la captura de interfaces, la verdad de terreno de Bing y la serie longitudinal.

### Extensiones

Panel semanal con detección de changepoints (reproducir de forma abierta el salto de site: que reportó Promptwatch, asociado a la caída de Reddit). Brecha API contra interfaz con cloro o el LLM Scraper de DataForSEO. Versión multilingüe. 'Monitor de voids' que avisa cuando una granja ocupa una sub-consulta de tu categoría o un competidor entra a una intención. Cohorte de lanzamientos Show HN para modelar qué marcas inyecta el modelo desde su memoria. Validación prospectiva con Search Console y Bing AI Performance de un sitio propio. Verificación causal de las jugadas principales con la ablación de dominios de Quitafuentes.

### Metricas de exito

Medición: F1 de 0.9 o más de la canonicalización en 300 pares etiquetados; cobertura estimada de 0.9 o más en al menos 80 % de los prompts con mediana de 15 repeticiones o menos; fracción de consultas solo de máquina con IC 95 %; diferencia semilla contra fan-out en percentil de centralidad y en prevalencia sintética con IC por bootstrap; traslape motor-Google reportado con intervalo.
Modelo de cita: ΔAUC de 0.10 o más frente a la línea base del prompt literal en prompts no vistos; intervalo de θ para las posiciones 1-5 con semiancho de 5 puntos o menos y mejor verosimilitud fuera de muestra que un logit sin posición; Jaccard de 0.6 o más entre las 10 jugadas calculadas con dos mitades de prompts.
Sistema: 1,800 llamadas a LLM en menos de 1 hora con menos de 1 % de fallos tras reintentos; 60 % o más de aciertos de caché en re-corridas; costo por prompt menor a USD 1 de mediana; reporte por dominio en menos de 10 s; docker compose up deja el tablero con el dataset de muestra en menos de 10 minutos.

### Riesgos

- La forma en que cada API expone las consultas puede cambiar o depender de la versión de la herramienta (el filtrado dinámico de web_search puede envolver las búsquedas en código; OpenAI puede cobrar 2-3 búsquedas por llamada). Verificar los parsers el día 1; el MVP depende de Claude, cuyos campos url, title y page_age sí están documentados.
- La API no es la interfaz: el fan-out que se ve por API puede diferir del que usa el producto de consumo. Se declara y la comparación queda como extensión.
- Google Ads devuelve rangos o nulo en la cola larga: 'volumen cero' significa 'por debajo del umbral medible' y así debe decirse.
- El SERP de Google no es necesariamente el índice que usa cada motor (los proxies recuperan ~1/4 de lo citado). Mitigación: con Claude se usa el conjunto realmente recuperado que devuelve la API.
- PBM mal identificado si los documentos casi no cambian de posición; alternativa ya prevista: logit condicional con indicadores de posición.
- Error del detector en páginas cortas o muy estructuradas y dependencia de la familia Pangram (kappa 0.61 entre el modelo abierto y el comercial): reportar prevalencias con intervalo y con dos detectores.
- Alcance: son dos cabezas de análisis (auditoría del void y curva de CTR con jugadas) sobre un mismo pipeline. El orden de recorte está fijado para que el núcleo (cosecha, cobertura, cruce con demanda y grafo, modelo de cita) no dependa del resto.
- El proxy de costo de las jugadas es débil: la salida es un orden con incertidumbre, no una promesa de tráfico, y solo se valida por backtest.
- Doble uso: un mapa de voids también le sirve a un spammer. Se publican agregados y la herramienta analiza, no genera contenido.
- La novedad del dato es menor que la del método: Promptwatch y quizá otras herramientas ya miran el fan-out; hacer la prueba de novedad antes de proponerlo. Dependencia de proveedores de SERP con litigios abiertos (Google v. SerpApi, Reddit v. SerpApi): proveedor intercambiable (Serper, DataForSEO, treg).

### Conexion narrativa

El inbound nació como 'get found using Google': la palabra clave era la unidad de distribución y HubSpot la optimizó quince años. Kan: la distribución decide; en 2026 una parte de la distribución se decide en consultas que ningún humano escribe ni ve. El founder primerizo optimiza el producto y el prompt; el de segunda vez pregunta qué busca la máquina. Es la imagen más literal del internet muerto que se puede medir: máquinas haciendo preguntas que solo hacen las máquinas, respondidas por páginas que (si H2 se cumple) cada vez más escriben otras máquinas, para un humano que solo lee el resumen y hace clic 8 % de las veces contra 15 %. Y es donde la presión por vender ya opera (rewritten-query stuffing, listicles autopromocionales): el proyecto ilumina ese espacio con datos, no lo explota.

### Costo estimado

MVP: USD 250 a 450; tope USD 500. Claude: 900 a 1,350 llamadas a ~USD 0.15-0.25 cada una (≈3 búsquedas + 15-30 mil tokens de resultados a precio de claude-opus-5-5) ≈ USD 135-340; Gemini dentro de la cuota gratuita; SERP de 5 a 8 mil consultas ≈ USD 5-10; volumen de keywords menos de USD 10 (DataForSEO Labs USD 20-30 si se usa dificultad); calibración con Pangram ≈ USD 75; BigQuery menos de USD 10. El detector de 3B y los embeddings corren en la laptop. Versión completa (300 prompts, 3 motores): USD 700 a 1,000. Palanca de ahorro, a decisión de André: correr el panel masivo con un modelo más barato y dejar Opus 5.5 para una submuestra.

## Prueba de novedad (revisor independiente)

### Veredicto

existe_parcialmente

### Trabajos mas cercanos

- **nombre**: Chen y Koudas (2026), 'What Drives AI Citations? Content, Retrieval and Model Knowledge in GEO', arXiv 2610.15033; **tipo**: paper; **url**: https://arxiv.org/abs/2610.15033; **que_hace**: Usan 158,099 respuestas y 468,037 citas, más un replay por API (gpt-5.4-nano con web_search y gemini-3.1-flash-lite con grounding), 13 veces en 11 días sobre 651 preguntas. Observan las sub-consultas, la lista rankeada que recupera el motor y cuáles se citan. Ya reportan una curva de cita por rango (Tabla 3, ChatGPT): 43.8 % en rango 1, 35.5 % en rango 2, 12.2 % en 6-10 y 3.5 % en 11-20, con IC por bootstrap. Corrieron un experimento de posición aleatorizada con 9,600 respuestas: una fuente se cita 60 % si va primera y 43 % si va última en ChatGPT, y en Gemini no hay efecto de posición. Miden el traslape con Google y Bing para las consultas del motor (0.5-0.7 % en el top 10; 97 % de lo recuperado no está en el top 50 de Google). Encuentran que la Jaccard de las consultas entre dos corridas del mismo día es 2.7 %, que ChatGPT mete marcas en 28 % de sus consultas y que la autoridad, medida con harmonic centrality y PageRank de Common Crawl, Majestic, Tranco y CrUX, se asocia con más citas (Apéndice C). Liberan datos, logs de replay y código.; **diferencia_con_la_nuestra**: Cubre buena parte de H3 y de los puntos (c) y (d) de la idea: ya existen la curva de 'CTR de máquina' con intervalos, la separación entre posición y atractivo por aleatorización y el cruce con el grafo de Common Crawl, Tranco y CrUX. La idea dice que Chen y Koudas no cruzan con el grafo, y eso es falso. Lo que no hacen: no cruzan con volumen de búsqueda humano, no miden texto sintético en lo recuperado o citado, no estiman la riqueza ni la cobertura del espacio de sub-consultas y no usan Claude.
- **nombre**: CITECHOICE: A Causal Audit of How Document Presentation Redistributes Citation Credit in Agentic Search (Selvam y Ghosh, arXiv 2609.15164); **tipo**: paper; **url**: https://arxiv.org/abs/2609.15164; **que_hace**: Usan transcripts reales de un agente GPT-5.4 con búsqueda de Exa (129 preguntas) y los reproducen controlando el orden de pares de documentos. La brecha observacional de cita entre el rango 1 y el 5 es de 42.3 puntos, pero al reordenar de forma controlada el efecto baja a +7.9 puntos (no significativo) y a 0.0 en el conjunto retenido. También miden un piso de ruido: 15 % de las decisiones citar/no citar cambian al re-decodificar. Código en github.com/selvamsriram/CiteChoice.; **diferencia_con_la_nuestra**: Ya responde la pregunta de fondo del PBM: cuánto de la curva por posición es efecto causal de la posición y cuánto es calidad del documento. Su conclusión es que la curva observacional exagera mucho el efecto de la posición. Un PBM ajustado por EM sobre variación natural sería un estimador más débil que este diseño experimental.
- **nombre**: Jiang et al. (2026), 'Understanding ChatGPT Citations: Evidence from Production Web Search Across Model Generations', arXiv 2610.15382; **tipo**: paper; **url**: https://arxiv.org/abs/2610.15382; **que_hace**: Capturan trazas SSE de ChatGPT Web en 4 configuraciones (5.2 a 5.5), con 20 corridas por consulta sobre 80 consultas. Extraen las consultas ejecutadas, los candidatos recuperados y las citas. Los candidatos que se recuperan en más corridas se citan más. Google y la Responses API como proxies recuperan ~1/4 de las URLs citadas, y un modelo supervisado con señales externas llega a AUC > 0.74. En rondas posteriores, site: sube de 25 % a 55 %.; **diferencia_con_la_nuestra**: Cubre la recurrencia entre corridas y la predicción de la cita con AUC (cerca de H3), además del uso de site: y años. Lo hace solo en ChatGPT por la interfaz, sin demanda humana, sin grafo, sin texto sintético y sin estimador de riqueza.
- **nombre**: AirOps: 'The Influence of Retrieval, Fan-out and Google SERPs on ChatGPT Citations' (mar 2026) y 'The Fan-Out Effect' (abr 2026, con Kevin Indig); **tipo**: reporte; **url**: https://www.airops.com/research/the-fan-out-effect-what-happens-between-a-query-and-a-citation; **que_hace**: El primer reporte usa 15,000 prompts, 43,233 consultas originales más fan-out y 548,534 páginas recuperadas. Separa lo recuperado de lo citado (15 % de lo recuperado se cita) y afirma que 95 % de las consultas de fan-out tienen volumen cero, sin decir con qué herramienta. 55.8 % de lo citado está en el top 20 de Google para alguna consulta original o de fan-out, y analiza el DA. El segundo reporte usa 16,851 consultas con 3 corridas cada una, capturadas de la interfaz de ChatGPT, y da la curva de cita por posición en lo recuperado: 58.4 % en el rango 1, 54.4 % en el 2, 35.5 % en el 3, 24.6 % en el 6 y 14.2 % en el 10.; **diferencia_con_la_nuestra**: Ya publicó, como dato propietario, la métrica de 'consultas solo de máquina' (H1), la curva de cita por posición recuperada y el cruce con el SERP de Google por sub-consulta. No da intervalos, no estima cobertura, no mide centralidad con un grafo abierto ni texto sintético, y no usa Claude ni Gemini.
- **nombre**: Estudios de fan-out de proveedores: Seer Interactive (Gemini 3), Ahrefs (15 M de consultas), Surfer y Peec AI; **tipo**: reporte; **url**: https://seerinteractive.com/insights/gemini-3-query-fan-outs-research; **que_hace**: Seer (nov 2025) usó la API de Gemini 3 con grounding forzado en 501 prompts: 10.7 sub-consultas por prompt, 95 % con volumen global cero, ~1 % de traslape entre consultas, 21 % con año y 26 % con marca. Ahrefs (oct 2026) analizó 66.6 M de respuestas de ChatGPT: 14.4 % con fan-out, 6.8 % con site: y '2026' como el término más frecuente. Surfer usó 10 k keywords y 33 k fan-outs de Gemini: solo ~27 % de los fan-outs se repiten entre corridas, y las páginas que rankean para el fan-out tienen más probabilidad de cita (Spearman 0.77). Peec reporta 5 M y 20 M de fan-outs, con su longitud por motor.; **diferencia_con_la_nuestra**: H1 ya está reportado (95 % con volumen cero en Gemini y en ChatGPT), igual que la inestabilidad entre corridas que motiva H4. Ninguno da intervalos, estimadores de riqueza ni regla de paro, y ninguno cruza con centralidad o texto sintético.
- **nombre**: Herramientas comerciales: Profound Query Fanouts, Semrush Enterprise Query Fan-Out Analysis y DataForSEO LLM Mentions API (fan_out_queries + AI search volume); **tipo**: producto; **url**: https://www.semrush.com/news/442193-query-fan-out-analysis-comes-to-semrush-enterprise-ai-optimization-revealing-the-search-signals-behind-ai-responses/; **que_hace**: Profound (desde oct 2025) muestra las sub-consultas por prompt monitoreado, la frecuencia de cada variante y las palabras añadidas ('best', '2025'), y publicó que la primera consulta concentra la cita. Semrush Enterprise (ene 2026) muestra qué dominios rankean para cada consulta de fan-out y las brechas contra competidores. DataForSEO expone fan-outs de ChatGPT a escala (estudio de 100 k prompts) y les asigna un 'AI search volume' propietario.; **diferencia_con_la_nuestra**: La idea dejó pendiente si alguna herramienta ya expone la recuperabilidad por sub-consulta: sí, Semrush Enterprise lo hace y Profound da la frecuencia por variante. Son datos cerrados, sin barras de error, sin estimación de lo no visto y sin auditoría del data void.
- **nombre**: Fuentes sintéticas y data voids en búsqueda generativa: Allaham y Diakopoulos (AIES 2026, arXiv 2605.23684), Originality.ai (citas de AIO) y Guerra et al., 'Data-Void Exploits in Web-Searching LLMs' (arXiv 2610.30365); **tipo**: paper; **url**: https://arxiv.org/abs/2605.23684; **que_hace**: Allaham y Diakopoulos auditaron 712 consultas en 4 motores: ~16 % de las fuentes citadas parecen generadas por IA (con Pangram), y plantean explícitamente el riesgo de que los motores llenen data voids con fuentes sintéticas. Originality.ai reporta 10.4 % de citas de AIO generadas por IA: 7.7 % entre las que están en el top 100 del SERP y 12.8 % entre las de fuera. Guerra et al. muestran de forma experimental que una sola página atacante en un data void aparece en 31 % de las respuestas.; **diferencia_con_la_nuestra**: Miden solo lo citado (o un ataque controlado), no el conjunto recuperado y no citado, no las sub-consultas y no la centralidad. La señal de Originality (más IA fuera del SERP) apunta en la dirección de H2, pero no la prueba.
- **nombre**: Cosechadores abiertos y pilotos de estabilidad: gerp, Fanout Explorer, Query Fanout Viewer, el dataset de Moeller en HF (Claude Code) y Sielinski (arXiv 2603.08924); **tipo**: repo; **url**: https://huggingface.co/datasets/marcmoeller/ai-search-fanout-citation-stability; **que_hace**: gerp (topicalgravity) normaliza las consultas emitidas y las citas de Anthropic, Gemini y OpenAI por API. Los bookmarklets (oritsimu-new/fanout-explorer, LorenzoSchiff/query-fanout-viewer) muestran consultas, páginas devueltas y citadas en ChatGPT, Claude y Gemini. Moeller (21 nov 2026) corrió 300 preguntas de NQ-Open con 3 repeticiones en el WebSearch de Claude Code, midió la Jaccard de consultas, clústeres por embedding y hosts, con bootstrap, y vio ~1.01 consultas por respuesta. Sielinski da tamaños de muestra para estimar la cuota de citas con IC.; **diferencia_con_la_nuestra**: La cosecha ya es una herramienta común. El piloto en Claude es factual, chico y sin estimador de especies no vistas. Sielinski estima la cuota de citas, no la riqueza del espacio de consultas.

### Que agrega la nuestra

Después de esta búsqueda, de la idea quedan cuatro aportes, de mayor a menor peso:

(1) Riqueza y cobertura del espacio de fan-out con estimadores de especies (Chao2/ICE, Good-Turing) por prompt y motor, usados como regla de paro. No encontré a nadie que lo haga. Los proveedores solo reportan inestabilidad sin estimador: Surfer encuentra ~27 % de consultas que se repiten y 0.6 % presentes en todas las corridas; Seer, ~1 % de traslape; Chen y Koudas, Jaccard de 2.7 %. Sielinski da tamaños de muestra para la cuota de citas, no para la riqueza de consultas. El antecedente más cercano está fuera del dominio: estimadores de especies no vistas aplicados al conocimiento de un LLM (arXiv 2506.02058). Con esto se responde directamente la pregunta abierta del frente E ('¿cuántas repeticiones por prompt?').

(2) Embudo de contenido sintético y periférico en tres etapas, sobre listas recuperadas reales: SERP humano de la semilla, lo recuperado por fan-out (incluido lo no citado) y lo citado. Se mide la prevalencia sintética corregida por el error del detector (Rogan-Gladen con un control de 2019-2021) y el percentil de centralidad en Common Crawl. Allaham (16 %) y Originality miden solo lo citado. Visokay mide la periferia sintética sin mirar citas. Chen y Koudas miden la autoridad sin texto sintético. Nadie separa si el filtro contra la periferia sintética está en la recuperación o en la selección. Este es el aporte de contenido más defendible.

(3) Claude por API como motor con lista ordenada observable (web_search_tool_result con url y page_age). Chen y Koudas usaron ChatGPT y Gemini; para Claude solo hay el piloto factual de Moeller en Claude Code y afirmaciones de proveedores de que Claude usa el top 10 de Brave sin re-rankear. Es un aporte incremental.

(4) H1 como refinamiento y no como hallazgo: fracción de la masa de probabilidad del fan-out, ponderada por la frecuencia de cada especie, que cae en consultas con demanda humana medible, con IC, y diciendo que 'cero' significa 'debajo del umbral'. El '95 % con volumen cero' ya lo publicaron Seer y AirOps.

Lo que ya no es nuevo: la 'primera curva abierta de CTR de máquina con intervalos' (Chen y Koudas, AirOps, CITECHOICE), separar posición de atractivo (lo hicieron por aleatorización Chen y Koudas y CITECHOICE), el cruce con el grafo, Tranco y CrUX (Chen y Koudas, Apéndice C), el traslape motor-Google (Chen y Koudas, Jiang), la recuperabilidad por sub-consulta (Semrush Enterprise, Profound) y predecir la cita desde la recuperación (Jiang, AUC > 0.74). Aplicar formalmente un PBM a las citas no aparece en la literatura, pero la pregunta de fondo ya tiene respuesta experimental, así que su valor sería solo metodológico. Ojo: la investigación previa (G_literatura_academica.md) resumió Chen y Koudas sin notar que ya traen la curva por rango, el experimento de posición y las medidas de autoridad de Common Crawl.

### Como reformular para ser mas nueva

Propuesta: 'Fanout Atlas: un censo con cobertura certificada del espacio de búsqueda de máquina y un embudo de contenido sintético de la producción a la recuperación y a la cita'. Cambios concretos:

1) Hacer de H4 el núcleo metodológico y validarlo de forma predictiva. Las especies son clústeres de intención. Se estima Chao2/ICE con 6-10 corridas y se comprueba, en una submuestra de ~30 prompts con 30 corridas, si la estimación predice las especies que aparecen después. Se compara la riqueza entre motores: Gemini da ~10 sub-consultas por prompt, mientras que en el piloto de Moeller Claude da ~1 por respuesta factual, así que con Claude H4 podría salir trivial. Conviene usar Gemini como motor de riqueza y Claude como motor de lista ordenada. Entregable: un protocolo publicable de cuántas repeticiones hacen falta por prompt.

2) Reformular H2 como embudo y medirla sobre lo realmente recuperado, no sobre el SERP de Google de cada sub-consulta. Chen y Koudas muestran que 97 % de lo que recupera ChatGPT no está en el top 50 de Google, así que el plan de Serper por sub-consulta mide un objeto equivocado. Serper queda solo para la semilla humana. La pregunta es: ¿la periferia sintética se queda fuera en la recuperación o en la selección?

3) Quitar la promesa de la 'primera curva de CTR de máquina'. Si se conserva la posición, que sea como validación: un experimento aleatorizado chico en Claude (orden barajado con contexto congelado, al estilo de Chen y Koudas o CITECHOICE) y la pregunta de si un PBM por EM sobre variación natural recupera el efecto medido por aleatorización. Si no hay tiempo, se recorta primero.

4) Reutilizar datos para bajar costo y sumar un motor: los logs de replay de Chen y Koudas (listas rankeadas de ChatGPT, 13 corridas × 651 preguntas) sirven para aplicar el estimador de riqueza y el embudo sin pagar llamadas. La LLM Mentions API de DataForSEO con fan_out_queries da escala en ChatGPT, y el dataset de Moeller da una línea base de Claude.

5) Bajar H1 a una métrica calibrada: la masa ponderada con demanda medible, más la comparación entre el volumen de Google Ads y el 'AI search volume' propietario de DataForSEO sobre las mismas consultas, como auditoría abierta de una métrica cerrada.

6) En la narrativa, citar a Chen y Koudas, AirOps y CITECHOICE como punto de partida y presentar el proyecto como lo que les falta: cobertura certificada, Claude y el embudo sintético. Hay que corregir en el texto de la idea la frase 'sin cruce con el grafo'.

### Confianza

alta

### Limitaciones de la busqueda

Tengo confianza alta en que la idea existe al menos en parte, porque los solapes son directos y los verifiqué en texto completo (Chen y Koudas, Jiang, CITECHOICE) o en el reporte original (AirOps, Seer). Mi confianza baja a media en que los aportes (1) riqueza/cobertura y (2) embudo sintético estén de verdad sin hacer.

Qué no pude buscar o verificar:
- La API de arXiv respondió 429 al final y quedaron sin correr dos búsquedas: 'executed queries + citas' y 'contenido sintético + centralidad + búsqueda con IA'.
- Scholar Gateway respondió ACCESS_DENIED.
- Search Engine Land (403) y el blog de Profound sobre fan-out (404) no se dejaron leer, así que los datos de Claude y Brave (86.7 % de traslape, 36.6 % de prompts con búsqueda, 'no re-rankea') son de segunda mano.
- No encontré la URL del repositorio de datos de Chen y Koudas: el enlace no está en el HTML de arXiv y hay que sacarlo del PDF.
- No pude revisar las interfaces de pago de Profound, Peec, Semrush Enterprise ni Ahrefs Brand Radar para confirmar que no calculan cobertura, riqueza o prevalencia sintética por sub-consulta.
- No leí el texto completo de Allaham y Diakopoulos (podría incluir algo de lo recuperado) ni de Visokay.
- No busqué directamente en SSRN, ACM DL ni ACL Anthology, y OpenAlex no devolvió nada relevante para 'query fan-out'.
- No usé treg.
- Las cifras de proveedores (AirOps, Seer, Surfer, Peec, Ahrefs, Originality) no están auditadas, y AirOps no dice qué herramienta usó para el volumen.
- Casi todos los papers de 2026 son preprints recientes que leí solo por el abstract, salvo los tres mencionados arriba.

## Revisión de factibilidad (revisor independiente)

### Factible en 2 semanas

si_con_recortes

### Ruta critica

- Día 0, hoy 25 nov, 1 h: mandar el tema al profesor para que lo autorice y pedir acceso a meta-llama/Llama-3.2-3B en Hugging Face (el acceso es 'manual' y puede tardar días). Crear el repo público con licencia MIT o Apache-2.0, un README esqueleto y un .gitignore que excluya .env, data/raw y los JSON de SERP. Desde hoy, un commit diario: es la evidencia contra la sospecha de 'vibe coding' del último día.
- Día 1, 26 nov (criterio de muerte, unos USD 5): 10 llamadas a Claude con web_search_20260209. Probar el modo por defecto, que ejecuta la búsqueda desde code execution, contra allowed_callers:['direct']. Medir cuántos resultados ordenados trae cada búsqueda, cuántas búsquedas hace cada respuesta, si cada cita trae su URL y el costo real según usage. Hacer 5 llamadas a OpenAI con include web_search_call.action.sources. Fijar modelo, effort y max_uses. Si cada búsqueda trae 5 resultados o menos, la curva de posición se limita a 5 posiciones y así se declara.
- Día 2, 27 nov: Docker Compose con postgres, redis, api y worker, con healthchecks y Makefile. Colector async con un semáforo por proveedor, backoff ante 429 y tope de gasto. Almacén crudo inmutable con llave = hash(motor, modelo, prompt, corrida). Parser hacia las tablas run, subquery, result(posición) y citation. Tests del parser con respuestas reales guardadas.
- Día 3, 28 nov: armar el panel con autocomplete y PAA de DataForSEO: 120 a 150 preguntas de compra en 4 a 6 verticales, curadas a mano. Lanzar esa noche las 6 corridas base por prompt con la Batch API (50 % menos en tokens; admite web search).
- Día 4, 29 nov: normalizador con regex (site:, comillas, años, operadores) y paso de URL a dominio registrable con la Public Suffix List. Embeddings con bge-small vía fastembed/ONNX, sin torch en la imagen. Clustering aglomerativo. Etiquetar 300 pares a mano (2-3 h) y calibrar el umbral para F1.
- Día 5, 30 nov: estimadores Chao2/ICE y cobertura de muestra (Good-Turing/Chao-Jost) con bootstrap. Controlador de repeticiones (para al llegar a cobertura 0.9 o a 12-15 corridas). Lanzar en batch las corridas extra para los prompts con baja cobertura.
- Día 6, 1 dic: enriquecimiento. SERP de DataForSEO en cola estándar para las semillas y las sub-consultas únicas, con caché en Redis por hash y TTL de 7 días. Volumen de Google Ads (lotes de 1,000) y AI Keyword Data. Script en bash que baja los ranks de dominio de Common Crawl (2.37 GiB), los filtra y los convierte a Parquet ordenado. Join con Tranco en DuckDB.
- Día 7, 2 dic (corte: datos completos): H1 con un control emparejado de cola larga humana (PAA y autocomplete de longitud parecida) y H4 con las curvas de cobertura. Congelar dataset v1. Escribir el diario del proceso (qué falló y por qué), que alimenta la parte de 'qué fue difícil'.
- Día 8, 3 dic: fetcher async con httpx, que respeta robots.txt, y trafilatura en ProcessPool sobre una muestra estratificada de 600 a 1,000 sub-consultas (top 10). Correr EditLens en lote en una GPU (Colab T4 o Modal), no en la laptop. Calibrar con la API de Pangram sobre 300 páginas.
- Día 9, 4 dic: void score y H2 con bootstrap. Modelo de posición: logit condicional con indicadores de posición y efectos de documento como principal, PBM por EM como secundario, θ_k con IC bootstrap. Si la entrega cae el 7-8 dic, aquí se congela el alcance analítico.
- Día 10, 5 dic: backtest no circular (rasgos calculados solo con los prompts de entrenamiento y el SERP de Google de las intenciones aprendidas, no con lo que Claude recuperó para el prompt evaluado). Líneas base. Endpoint de reporte por dominio que responda en menos de 10 s desde Postgres y caché.
- Día 11, 6 dic: tablero en FastAPI (HTML del servidor más Plotly o ECharts): atlas, curva de CTR de máquina y H1-H4. Vista en vivo por SSE donde llegan las sub-consultas, se agrupan en especies y se actualiza el contador Chao2.
- Día 12, 7 dic: camino de la demo de punta a punta con cola de alta prioridad y modo replay desde las respuestas crudas. Despliegue en un VPS de 4 GB con el tablero de solo lectura y la consulta en vivo protegida con clave. CI en GitHub Actions (tests más docker build).
- Día 13, 8 dic: README corto. Dataset de muestra (tablas derivadas, sin SERP crudo) como asset de un GitHub Release. Probar 'docker compose --profile demo up' en otra máquina limpia. Archivos DATA_LICENSE/NOTICE con atribuciones y contacto para retiros. Láminas de la narrativa.
- Día 14, 9 dic: dos ensayos completos con cronómetro, grabar un video de respaldo de la demo, congelar el código. Del 10 dic al examen queda colchón; en esa misma ventana André tiene otros finales.

### Recortes recomendados

- Sacar Gemini de la recolección (obligatorio, no opcional). Sus términos prohíben 'cache, analyze… or otherwise learn from Grounded Results', recolectar Links con medios automatizados, construir un índice con ellos o usarlos para rastrear páginas. Eso es exactamente lo que hace el proyecto. Además su respuesta no trae la lista recuperada y puede omitir las consultas que no se citan. Para tener un segundo motor, usar OpenAI Responses con action.sources.
- Sacar Binoculars: necesita falcon-7b y falcon-7b-instruct, 7.2 mil millones de parámetros cada uno (unos 29 GB en bf16), y la laptop es una M2 con 8 GB de RAM. Como segundo detector, usar la API comercial de Pangram sobre una submuestra.
- Correr el detector abierto (EditLens 3B) fuera de Docker y en lote en una GPU de Colab o Modal. En la demo en vivo, usar la API de Pangram sobre 3 a 5 páginas.
- Bajar la muestra del detector de 3,000 a 600-1,000 sub-consultas estratificadas (unas 4 a 8 mil páginas únicas).
- Cambiar el control de crawls 2019-2021 por un acuerdo EditLens contra Pangram en 300 páginas. El control de Common Crawl 2021 queda opcional si sobra un día.
- Usar solo los ranks de dominio (2.37 GiB) y no los de host (4.48 GiB). El disco libre es de 21 GB.
- Bajar de 7 a 5 servicios: postgres, redis, api+web y worker-llm/worker-enrich desde la misma imagen.
- CrUX se reemplaza por Tranco.
- El optimizador submodular se reduce a un ranking de recuperabilidad por intención.
- El modelo bayesiano jerárquico se reduce a Rogan-Gladen más bootstrap.
- Quedan fuera la inyección de marca, la captura de interfaces, la verdad de terreno de Bing y la serie longitudinal.
- OpenAI como segundo motor solo entra si el día 1 confirma que sale barato. Si no, el MVP es de un solo motor y así se declara.
- Panel de 120 prompts en 4 verticales si hay retraso; con 6 corridas base y hasta 12 adaptativas ya hay algo que mostrar.
- Usar el logit condicional como estimador principal de la curva de posición y el PBM-EM como secundario. Es más robusto y existe en statsmodels.

### Costo estimado usd

Central: USD 330-420. Rango USD 250-650; tope recomendado USD 700.

Desglose:
- Claude, panel: 1,000-1,400 llamadas por Batch API con Opus 5.5 a effort bajo y max_uses 4. Cada llamada cuesta unos USD 0.09-0.14: búsquedas a USD 10 por mil, unos 30 mil tokens de entrada a USD 2/M y unos 2 mil de salida a USD 10/M. Total USD 110-200. Sin batch serían USD 190-350.
- Claude, desarrollo, depuración y ensayos de la demo (200-300 llamadas síncronas): USD 40-75.
- OpenAI como segundo motor, opcional (600-900 llamadas a USD 10 por mil más tokens; el precio del modelo no está verificado): USD 0-110.
- DataForSEO: SERP estándar unas 6,000 × 0.0006 = 3.6; SERP en vivo para la demo unas 500 × 0.002 = 1; volumen de Ads unos 10 lotes × 0.09 = 0.9; AI keyword, dificultad en Labs y armado del panel unos 3. Total menos de USD 10, que cubre el saldo actual de USD 32.11.
- Serper: 0 si se usa DataForSEO en vivo; 50 si se recarga.
- Pangram: plan Professional de USD 65 al mes, que trae USD 200 de créditos de API (calibración con 300 páginas y demos).
- GPU para EditLens: USD 0 en Colab gratis o 5-10 en Modal/RunPod.
- Hosting: VPS de 4 GB por un mes, USD 5-15 (Fly.io, máquina shared-cpu-2x de 2 GB: USD 13.39 al mes, verificado).
- Common Crawl y Tranco: 0.
- Imprevistos: 20-30 %.

### Riesgos tecnicos

- Filtrado dinámico de Claude. En web_search_20260209, allowed_callers es por defecto ['code_execution_20260120']: Claude filtra los resultados con código antes de leerlos, así que 'lo recuperado' ya no es 'lo que vio el modelo'. Mitigación: allowed_callers:['direct'] (documentado) o la versión básica 20250305. Comparar los dos modos el día 1.
- Lo que no se ve de Claude. encrypted_content no se puede leer: solo hay url, title y page_age, y las citas traen como máximo 150 caracteres. La documentación no dice cuántos resultados devuelve cada búsqueda ni cuál es el buscador detrás. Mitigación: medirlo el día 1 y declarar que la 'posición' es la del orden que devuelve la herramienta.
- Gemini muestra un fan-out censurado: la documentación admite que la metadata puede omitir las consultas que no se citan y que se cobran más consultas de las que se listan. Además tiene un tope de 1,500 solicitudes de grounding al día en el nivel de pago. Mitigación: sacarlo (ver riesgos legales).
- OpenAI incluye la consulta en action solo 'usually (but not always)', y sources no trae un orden documentado. Mitigación: usarlo solo para ampliar la riqueza de sub-consultas, no para la curva de posición.
- Hardware. M2 con 8 GB y 21 GB de disco libre: Llama-3.2-3B en bf16 pesa unos 6.4 GB, Docker en Mac no usa la GPU Metal y Binoculars no cabe. Mitigación: inferencia en lote en una GPU en la nube, Pangram API en vivo y fastembed/ONNX en lugar de torch dentro de las imágenes.
- Acceso a Llama-3.2-3B: el gating es 'manual' y el adaptador EditLens tiene gating 'auto'. No pude leer el README del adaptador por el gate. Mitigación: pedir acceso hoy. Plan B: el detector con la API de Pangram en una muestra menor, o editlens_roberta-large (existe, pero tiene 0 descargas y no está validado por Pew).
- Supuestos de Chao2 que se rompen: la población cambia entre días, las capturas no son independientes (las consultas dependen de los resultados anteriores) y la probabilidad de captura es heterogénea. Con 6 a 15 ocasiones y muchos singletons el estimador es inestable. Mitigación: correr las réplicas de cada prompt en una ventana corta, reportar el total como cota inferior con IC bootstrap y la cobertura de muestra como métrica principal de la regla de paro.
- H3 puede quedar circular. Toda página citada fue recuperada (Chen y Koudas), así que usar 'recuperado por Claude en ese prompt' para predecir su cita da un AUC alto por construcción. Además Jiang et al. ya reportan AUC por encima de 0.74 con señales externas. Mitigación: un backtest con rasgos calculados solo con los prompts de entrenamiento y el SERP de Google de las intenciones aprendidas.
- H1 puede ser una tautología: las consultas largas y con año casi siempre caen bajo el umbral de Google Ads. Mitigación: compararlas contra un control humano emparejado por longitud (PAA y autocomplete) y reportar 'bajo el umbral medible', no 'cero'.
- H2 tiene un confusor: las consultas más específicas devuelven páginas menos centrales sin importar quién las escribió. Mitigación: el mismo control emparejado y un modelo con la longitud y la especificidad como covariables.
- Identificación de la curva de posición. Una misma consulta exacta devuelve el mismo orden, así que la posición se confunde con el documento. La variación tiene que venir de sub-consultas distintas, y el supuesto de independencia del PBM se rompe porque Claude cita eligiendo dentro de un conjunto. Mitigación: logit condicional con efectos de documento y regla de deduplicación (posición mínima). Comparar con la curva humana de clics (Ahrefs, Seer) solo en forma normalizada, porque son unidades distintas.
- Latencia de la demo: cada llamada a Opus con 3 a 5 búsquedas tarda 20-60 s, y la red del salón es incierta. Mitigación: streaming por SSE, max_uses 3, effort bajo, 6 corridas en paralelo de un solo motor, objetivo de 45-75 s y replay desde las respuestas crudas.
- Costo desbocado por bucles del servidor o pause_turn. Mitigación: max_uses y max_tokens, guardia de gasto acumulado leída de usage y Batch para el panel.
- Un dominio cualquiera que dicte el público casi seguro no aparece en el panel, y el reporte saldría vacío. Mitigación: pedir uno de los nichos cubiertos o presentar 'no aparece en ninguna intención' como hallazgo.
- Alcance y tiempo: una persona, dos cabezas de análisis y otros finales en la misma ventana. Mitigación: congelar el alcance el día 9 y seguir el orden de recortes.

### Riesgos legales y de terminos

- Términos de Gemini (verificados en ai.google.dev/gemini-api/terms). Prohíben 'cache, frame, syndicate, resell, analyze, train on, or otherwise learn from Grounded Results', recolectar Links con medios automatizados, construir un índice con ellos o usarlos para identificar páginas a rastrear. Solo permiten guardarlos para mostrarlos al usuario que hizo el prompt. Usarlo en este proyecto violaría los términos. Mitigación: sacarlo.
- Serper: su licencia prohíbe 'Mirror the materials on any other server as-is with no-value-added'. Es un servicio B2B. DataForSEO es comercial. Mitigación: el SERP crudo nunca va al repo ni al release (queda en .gitignore). Solo se publican tablas derivadas: host, posición, fecha y un hash o texto de la sub-consulta.
- Litigio de los proveedores: la enmienda de Google contra SerpApi vence alrededor del 30 nov 2026 y Reddit contra SerpApi sigue pendiente. Mitigación: proveedor de SERP intercambiable (DataForSEO, Serper o treg), revisar el expediente antes de presentar y decir en la presentación que el SERP viene de proveedores con litigios abiertos.
- Common Crawl: la licencia es limitada y no sublicenciable, e incluye cláusula de indemnización. Mitigación: no redistribuir sus archivos. El repo trae un script de descarga y publica solo percentiles derivados de los dominios que aparecen, con atribución.
- Tranco combina fuentes con licencias distintas: Cloudflare Radar CC BY-NC 4.0, CrUX CC BY-SA 4.0 y Majestic CC BY 3.0. Mitigación: uso académico no comercial, atribución, un script de descarga en lugar del archivo y una alerta si después hay una extensión comercial.
- EditLens: CC-BY-NC-SA-4.0 más la licencia comunitaria de Llama 3.2, con gating. Mitigación: no meter los pesos en la imagen (el usuario los baja con su token) y publicar solo los puntajes agregados. Un uso comercial necesitaría la API o una licencia de Pangram.
- Difamación, el mayor riesgo reputacional: llamar 'spam', 'granja' o 'escrita por IA' a un dominio con nombre a partir de un detector probabilístico. Mitigación: (a) publicar la prevalencia sintética solo agregada por tier o intención, nunca como etiqueta de un tercero con nombre; (b) en la demo en vivo, anonimizar las páginas de terceros ('Sitio A') en el panel del detector y mostrar el puntaje con su FPR medido e intervalo; (c) lenguaje neutro ('señal del detector', 'no implica mala fe'); (d) documentar el método y el error, y dar un contacto de retiro y corrección; (e) el reporte por dominio solo muestra hechos verificables (apareció en la posición k para la intención q en la fecha d).
- Derechos de autor de las páginas descargadas: no guardar ni publicar el texto completo, solo rasgos y hashes. User-agent identificable, respetar robots.txt y limitar la tasa.
- Atribución obligatoria: Anthropic exige incluir las citas cuando se muestran sus resultados a usuarios finales, y OpenAI exige citas en línea como enlaces clicables. El tablero muestra la respuesta junto con sus enlaces. La salida de Claude y OpenAI pertenece al cliente según sus términos comerciales (verificado), así que publicar derivados es viable.
- Doble uso: un mapa de voids también le sirve a un spammer. Mitigación: publicar agregados, no un 'buscador de huecos' consultable por nicho para terceros. La herramienta mide y no genera contenido.

### Mapeo al curso

- Pipelines de datos: etapas idempotentes y reanudables (colecta, parseo, normalización, clustering, enriquecimiento, join, modelo), almacén crudo inmutable con llave por hash, versión congelada del dataset (v1) y regla de paro por cobertura como control de flujo.
- Terminal y bash: scripts de descarga de Common Crawl y Tranco con curl (rangos y reanudación) y filtrado en streaming con zcat/awk, Makefile con los objetivos (up, seed, batch, demo, replay), revisión de logs y healthchecks.
- Regex: normalizar sub-consultas (site:, comillas, operadores, años con \b(19|20)\d{2}\b), parsear page_age ('April 30, 2025', '3 days ago'), limpiar URLs antes de la Public Suffix List y detectar marcas o entidades en las sub-consultas.
- Git y GitHub: repo público con licencia, commits diarios, issues y milestones por día, CI en Actions (tests y docker build), Releases con el dataset de muestra y ADRs de las decisiones (por qué se sacó Gemini, por qué el modo direct).
- Docker y Compose: postgres, redis, api+web y worker-llm/worker-enrich desde una sola imagen, healthchecks, volúmenes para DuckDB/Parquet, perfil 'demo' con datos de muestra que no pide llaves y .env.example.
- Python: SDK de Anthropic, httpx, trafilatura, fastembed, scikit-learn (clustering), statsmodels (logit condicional), numpy (bootstrap, Chao2), DuckDB y FastAPI.
- APIs: consumo de Claude Messages con web_search y Batch, OpenAI Responses, DataForSEO (SERP, Ads, Labs), Serper y Pangram, con backoff ante 429 y tope de gasto. Además el proyecto expone su propia API REST y SSE.
- Concurrencia, asyncio: colector y fetcher con un semáforo por proveedor; las 6 corridas en vivo van en paralelo con asyncio.gather.
- Concurrencia, multiprocessing: ProcessPoolExecutor para la extracción con trafilatura, los embeddings y los miles de remuestreos del bootstrap (trabajo de CPU, fuera del GIL).
- Concurrencia, threading: consultas a DuckDB y lectura de archivos desde FastAPI con asyncio.to_thread o un ThreadPool, y descompresión del .gz en un hilo productor con una cola hacia el filtro.
- Arquitectura, colas: Redis Streams con consumer groups, ack, reintentos, dead-letter y prioridad alta para la demo.
- Arquitectura, caché: Redis con TTL de 7 días por hash de consulta para SERP y volumen; el 60 % o más de aciertos en re-corridas es una métrica del sistema.
- Arquitectura, bases de datos: Postgres para hechos y transacciones (OLTP) contra DuckDB/Parquet para la analítica de 135 M de dominios (OLAP), con índices y un Parquet ordenado para búsquedas puntuales.

### Plan de demo en vivo

La demo dura unos 8 minutos y se muestra sin código.

1) Apertura (30 s): una frase de Kan y la pregunta 'qué busca la máquina cuando tú le preguntas'.

2) En vivo, la cosecha (unos 90 s; objetivo de 45-75 s de cómputo):
- Alguien del público dicta una pregunta de compra dentro de uno de los nichos del panel.
- Se lanzan 6 corridas de Claude en paralelo con web_search en modo direct, max_uses 3, effort bajo y streaming por SSE.
- En pantalla aparecen a la izquierda lo que escribió el humano y a la derecha las búsquedas que tecleó la máquina, que llegan una por una (con año, marcas que trae de memoria, a veces site:).
- Las búsquedas se agrupan en especies y un contador muestra 'vistas N, estimadas M ± IC, cobertura X %'.
- Al terminar aparece la tabla: volumen humano de cada sub-consulta ('bajo el umbral' en la mayoría), insignia de centralidad de Common Crawl de los hosts del top, posición de cada resultado en la lista que vio Claude y cuáles terminaron citados.
- El detector (API de Pangram) corre sobre las 3 páginas más citadas, con los nombres de terceros anonimizados y el FPR a la vista.
- Costo por demo: menos de USD 3.

3) Precalculado (unos 3 min):
- Atlas de 120-150 prompts.
- H1 contra el control humano emparejado.
- H4: curvas de cobertura y repeticiones necesarias.
- H2: composición del SERP semilla contra el de fan-out, con IC.
- La curva de 'CTR de máquina' θ_k con IC junto a la curva humana normalizada.
- AUC del backtest contra las líneas base.

4) En vivo, el reporte de dominio (menos de 10 s): un dominio real del nicho, que se lee de Postgres y la caché. Muestra recuperabilidad por intención y en qué intenciones no aparece.

5) Arquitectura en un diagrama (colas, caché, bases de datos, concurrencia) y 'qué fue difícil': identidad de consultas estocásticas, filtrado dinámico, términos de Gemini y circularidad del backtest.

Respaldo: tecla de replay desde las respuestas crudas guardadas más un video grabado el día 14. Precargar 2 preguntas ensayadas por si la red falla.

### Cumple rubrica

Repo público, open source y con licencia: SÍ. Código bajo MIT o Apache-2.0. Los datos van con condiciones: no se suben SERP crudos (licencia de Serper), archivos de Common Crawl ni pesos de EditLens. Se publican tablas derivadas con atribución y scripts de descarga.

Docker Compose con README corto: SÍ. 'docker compose --profile demo up' levanta el tablero con datos de muestra sin llaves. El modo completo pide llaves en el .env.

Accesible desde la web o fácil de correr: SÍ con recorte. Un VPS de 4 GB sirve el tablero de solo lectura (USD 5-15 al mes) y la consulta en vivo queda protegida con clave para que nadie gaste los créditos. El detector de 3B no corre en una máquina cualquiera: queda como job opcional en GPU o vía la API de Pangram.

Evitar datos simulados: SÍ. Todo sale de APIs reales (respuestas de Claude, SERP, volúmenes y grafo de Common Crawl). El panel de prompts se arma con demanda real (autocomplete y PAA), no se inventa. El único riesgo de 'simulado' sería usar Qforia, que simula el fan-out; aquí se cosecha.

Demo en vivo sin código: SÍ. Es el punto fuerte del proyecto, con fallback a replay.

Explicar arquitectura, dificultades y proceso: SÍ, con material concreto (ADRs, diario del proceso, el cambio de Gemini por términos de uso, el modo direct y el backtest no circular).

'No vibe coding el día antes': SE CUMPLE solo si se hacen commits diarios desde hoy, issues por día, tests y ADRs. André tiene que poder defender el estimador Chao2, el logit condicional y el modo direct sin leer el código.

Autorización del profesor: PENDIENTE. Es el paso del día 0 y bloquea todo lo demás.

Complejidad técnica alta y real: SÍ. Son un sistema distribuido pequeño y dos estimadores no triviales.

Novedad: MEDIA. Cosechar el fan-out ya existe (Qforia v2 con curva de descubrimiento, fanout-mcp, varios bookmarklets, Promptwatch, Chen y Koudas, Jiang et al.). Lo defendible como nuevo es: el estimador de riqueza y cobertura con regla de paro, la curva abierta de posición a cita con IC usando la lista ordenada que vio Claude, y el cruce de 'consultas solo de máquina' con la centralidad de Common Crawl y la prevalencia sintética.

### Verificaciones hechas

- Docs de Claude web search (platform.claude.com, .md descargado): existen tres versiones, 20250305 (básica), 20260209 (filtrado dinámico) y 20260318 (response_inclusion). En 20260209, allowed_callers es por defecto ['code_execution_20260120'] y ['direct'] llama a la búsqueda sin filtrado. server_tool_use.input.query expone la consulta. Cada resultado trae url, title, page_age y encrypted_content (no se puede leer). Las citas traen cited_text de 150 caracteres como máximo. Las búsquedas anidadas llevan un campo caller. Precio: USD 10 por 1,000 búsquedas; una búsqueda fallida no se cobra; los resultados cuentan como tokens de entrada.
- Precios de Anthropic (pricing.md): Opus 5.5 USD 4/20 por MTok y en Batch 2/10. Sonnet 5.5 USD 2/10. Haiku 5.5 USD 0.10/0.50. La Batch API admite todos los server tools, web search incluido. Límites del nivel inicial: Opus 5.5 con 4,000 RPM y 2 M de ITPM, así que no son cuello de botella.
- Docs y precios de Gemini: se cobra por consulta, 5,000 gratis al mes y luego USD 14 por 1,000. El nivel de pago tiene un límite por defecto de 1,500 solicitudes de grounding al día. La documentación admite que la metadata puede omitir las consultas que no se citan y que se cobran más de las que se listan. La respuesta no trae la lista ordenada de lo recuperado.
- Términos de Gemini (ai.google.dev/gemini-api/terms, sección Grounding): prohíben 'cache… analyze… or otherwise learn from Grounded Results', recolectar Links por medios automatizados, construir un índice y usarlos para rastrear. Resultado: incompatible con el proyecto.
- OpenAI (docs y pricing .md): web search cuesta USD 10 por 1,000 llamadas más tokens de contenido (la preview para modelos no razonadores, USD 25 por 1,000). La consulta aparece en action 'usually (but not always)'. include=['web_search_call.action.sources'] da la lista completa de URLs consultadas. Las citas deben mostrarse como enlaces clicables. Según el Services Agreement, el cliente es dueño del output.
- Common Crawl (curl -sI y lectura parcial): cc-main-2026-aug-sep-oct domain-ranks.txt.gz pesa 2,544,184,794 bytes (2.37 GiB) y host-ranks 4,805,334,849 bytes (4.48 GiB), last-modified 22 oct 2026. Columnas verificadas: harmonicc_pos, harmonicc_val, pr_pos, pr_val, host_rev, n_hosts (el primero es com.googleapis). Grafo de dominios: 135.0 M de nodos; grafo de hosts: 242.8 M. Se construyó con CC-MAIN-2026-34, -39 y -43. La release de may-jun-jul también existe.
- Términos de uso de Common Crawl: la licencia es limitada, no asignable y no sublicenciable, con cláusula de indemnización.
- Tranco: top-1m.csv.zip (vía redirección 307) pesa 9.7 MB, last-modified 24 nov 2026. Atribuciones: Majestic CC BY 3.0, CrUX CC BY-SA 4.0, Cloudflare Radar CC BY-NC 4.0.
- API de Hugging Face: pangram/editlens_Llama-3.2-3B existe. Es un adaptador LoRA de PEFT de 48.8 MB con gated 'auto', licencia CC-BY-NC-SA-4.0, 10,030 descargas y última modificación del 10 nov 2026. Su base, meta-llama/Llama-3.2-3B, tiene gated 'manual' y 3.21 mil millones de parámetros (unos 6.4 GB en bf16). El README quedó detrás del gate y no lo leí. También existe pangram/editlens_roberta-large (gated auto, 0 descargas).
- Binoculars: tiiuae/falcon-7b y falcon-7b-instruct tienen 7.2 mil millones de parámetros cada uno (Apache-2.0), unos 29 GB en total en bf16. No corre en la laptop. BAAI/bge-small-en-v1.5 tiene 33.4 M de parámetros y licencia MIT; corre en CPU.
- Máquina local: Apple M2 con 8 GB de RAM, 8 núcleos y 21 GB libres en disco; Docker 29.1.3.
- DataForSEO, endpoint gratuito appendix/user_data: costo 0, la llave funciona y el saldo es de USD 32.11 (de 51 depositados). Precios leídos de la API: SERP task_post estándar USD 0.0006 (prioridad alta 0.0012) y live 0.002; Google Ads search_volume live 0.09 por solicitud de hasta 1,000 keywords; AI keyword search volume 0.01 + 0.0001 por keyword; Labs bulk_keyword_difficulty 0.012 + 0.00012 por ítem; LLM responses 0.0006.
- Serper: no consulté el saldo para no gastar créditos. La nota de la skill dice 818 créditos al 8 sep 2026. Sus términos prohíben espejear los materiales 'as-is with no-value-added'.
- Pangram, página de precios: la API cuesta USD 0.05 por 100 palabras con 20 % de descuento en bulk. El plan Professional de USD 65 al mes incluye USD 200 de créditos de API.
- Prueba de novedad en la API de GitHub: 70 repos para '"query fan-out"'. Qforia v2 hace varias pasadas, frecuencia por consulta, clustering con embeddings, curva de descubrimiento y lookups de SERP, pero simula el fan-out con Gemini. También aparecen houtini fanout-mcp, cjconnorjr/query-fan-out-chatgpt (usa la API interna de ChatGPT) y varios bookmarklets. 0 repos para 'citation position bias llm search' y para 'species richness queries llm'.
- arXiv (abstracts): Chen y Koudas 2610.15033 confirman el 32 % contra 2.8 % y el replay por API. Jiang et al. 2610.15382 confirman el ~1/4 y que 'candidates retrieved more often are also more likely to be cited', con AUC mayor a 0.74; eso significa que H3 ya está parcialmente hecha.
- Hosting: en Fly.io una máquina shared-cpu-2x de 2 GB cuesta USD 13.39 al mes (verificado). La página de Hetzner no se pudo leer.
- Las copias de la documentación descargada quedaron en (tmp)/scratchpad/docs.

### Veredicto general

Sí se puede construir en unas 2 semanas, pero no como está escrito. El plan tiene tres fallas que hay que corregir antes del día 1.

(1) Gemini no se puede usar. Sus términos de grounding prohíben guardar, analizar, recolectar los enlaces y rastrear las páginas de destino, que es justo lo que hace el proyecto. Además su respuesta no trae la lista recuperada y puede omitir las consultas que no se citan.

(2) El hardware no da. La laptop es una M2 con 8 GB de RAM y 21 GB libres. Binoculars no cabe, y EditLens 3B tiene que correr en lote en una GPU en la nube. En vivo, el detector va por la API de Pangram.

(3) Dos hipótesis corren riesgo de ser triviales. H3 puede quedar circular, porque toda página citada fue recuperada y Jiang et al. ya reportan AUC por encima de 0.74. H1 puede ser una tautología, porque las consultas largas casi siempre caen bajo el umbral de Ads. Las dos necesitan controles emparejados y un backtest no circular.

Lo que sí sostiene el proyecto, y quedó verificado en la documentación oficial: Claude expone la consulta emitida y la lista ordenada de resultados (en modo direct), las citas, y un precio predecible (USD 10 por mil búsquedas, Batch al 50 %). Los ranks de Common Crawl existen (2.37 GiB por dominio), DataForSEO funciona con saldo de sobra, y todo el SERP y el volumen cuestan menos de USD 10.

La novedad es menor de lo que dice la ficha: cosechar el fan-out ya existe (Qforia, Promptwatch, Chen y Koudas, Jiang). Lo defendible como nuevo es la curva abierta de 'CTR de máquina' con IC, a partir de la lista ordenada que vio el modelo, más el estimador de riqueza y cobertura con regla de paro y el cruce con la demanda humana y el grafo.

Recomendación: MVP con Claude como único motor obligatorio (OpenAI opcional), 120-150 prompts, Compose de 5 servicios y alcance congelado el día 9. Costo central de USD 330-420, con tope de USD 700. Hoy hay que hacer dos cosas: pedir la autorización del profesor y el acceso a Llama.

