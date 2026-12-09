# Ouroboros (Eco): medidor del colapso en tiempo de recuperación

> Pone nombre y número al bucle que nadie ha medido: respuesta de IA -> página nueva que la copia -> esa página vuelve a ser citada. Cruza lo que los motores recuperan y citan hoy con la fecha de nacimiento de cada página, respuestas históricas fechadas y lo que el modelo ya dice sin buscar.

Origen: huecos, datos

## Ficha de la idea

### Problema y usuario

Toda la literatura de model collapse trata del entrenamiento. Pero un motor de respuesta no necesita reentrenarse para degradarse: basta con que el corpus que recupera se llene de derivados de sus propias respuestas. El frente G lo deja como hueco 'sin nombre ni medición' (pregunta abierta 3) y el D como el 'bucle sintético', el hueco con la evidencia más débil. Las piezas están medidas por separado: los recuperadores prefieren texto de LLM (Dai et al., KDD 2024), cerca de 16 % de las fuentes citadas muestra señales de IA (Allaham y Diakopoulos, cota inferior) y los sitios nuevos tienen menor diversidad semántica (Dolezal et al.).
Usuarios: (1) equipos que construyen buscadores con IA o RAG sobre la web, que necesitan saber cuánta de su evidencia es su propio reflejo y qué filtro lo frena; (2) investigadores de recuperación y de LLM, que hoy no tienen métrica ni banco de pruebas; (3) editores y founders: la misma maquinaria da un 'chequeo de eco' de una página o un borrador (qué aporta que el modelo no diga ya), criterio legítimo para decidir qué vale la pena escribir.
Sin la narrativa se defiende como instrumento de medición reproducible con resultado propio: la primera estimación con intervalo de la tasa de eco y del sesgo hacia texto de IA en motores en producción.

### Pregunta o hipotesis central

¿Qué fracción de lo que hoy citan los motores de IA es eco de respuestas anteriores de motores de IA, y el motor lo premia?
Definiciones operativas. Colapso en tiempo de recuperación: sin reentrenar el modelo, las respuestas pierden fuentes independientes y afirmaciones de cola porque el corpus recuperable se llena de derivados de respuestas anteriores. Página-eco: página nacida después de una respuesta fechada y alineada con ella muy por encima de lo esperable al azar.
H1 (el eco existe): la tasa de eco entre páginas posteriores supera la de un placebo (respuestas a otros prompts de la misma vertical) y la de páginas anteriores, que no pudieron copiar.
H2 (qué son): las páginas-eco son más sintéticas, más periféricas en el grafo y aportan menos afirmaciones nuevas respecto de lo que el modelo responde a libro cerrado.
H3 (cierre del bucle, sesgo de fuente en producción): entre las páginas que un motor recupera para una misma consulta, las de eco o con mayor probabilidad de IA se citan más de lo que predice su posición en la lista recuperada. Es el source bias de Dai et al. medido en producción, que ellos dejan como trabajo futuro.
H4 (tramo opcional, lazo cerrado): si las respuestas se reinyectan al corpus, el número efectivo de fuentes independientes cae generación tras generación cuando lo nuevo desplaza a lo viejo y se estabiliza cuando se acumula y se filtra por procedencia (el análogo de Shumailov frente a Gerstgrasser).
Un nulo bien medido en H1 o H3 también es hallazgo: el filtro de recuperación aguanta.

### Fuentes de datos

- Panel de 200 prompts en inglés en 4 nichos (software B2B, finanzas personales, salud de consumo, reseñas de producto). Se eligen primero los que tienen respuesta histórica fechada; se completa con las 7,392 consultas de reseñas de Bevendorff et al. (repo webis-de/ECIR-24) y con ideas de keywords con volumen de DataForSEO Labs.
- Respuestas históricas con citas y fecha: AI Search Arena de LMArena (366 mil citas de OpenAI, Perplexity y Google, 2025), los datos liberados de Chen y Koudas (158,099 respuestas y 468,037 citas en 90 días) y geo-citation-lab (602 prompts, 21 mil citas). Acceso, licencia y si traen el texto completo de la respuesta: por verificar los días 1-2.
- Respaldo si esos datos no sirven: respuestas a libro cerrado de modelos con fecha de corte conocida; cuentan como 'posteriores' las páginas nacidas después del corte, que no pudieron estar en el entrenamiento.
- OpenAI Responses API con web_search e include=web_search_call.action.sources: todas las URLs consultadas (conjunto recuperado), las anotaciones url_citation (subconjunto citado) y normalmente las sub-consultas. USD 10 por 1,000 llamadas más tokens.
- Claude Messages API con la herramienta de servidor web_search (tipo web_search_20260209 en Opus y Sonnet; la variante básica en Haiku): el bloque web_search_tool_result trae la lista recuperada (url, title, page_age) y las citas traen cited_text. USD 10 por 1,000 búsquedas más tokens. Modelo por defecto claude-opus-5-5; bajar a claude-sonnet-5-5 o claude-haiku-5-5 es decisión de costo de André.
- Respuestas a libro cerrado (sin búsqueda) de esos mismos modelos, 3 muestras por prompt: línea base de lo que el modelo ya dice.
- Google: top 20 por prompt con Serper (USD 1 por 1,000) para comparar rankeado, recuperado y citado con un solo detector y en una sola fecha (lo que le falta a la comparación de Graphite); profundidad 50 con DataForSEO (desde USD 0.0006 por página) en una submuestra para ampliar las candidatas a eco.
- Páginas: descarga con httpx y extracción con trafilatura. Fecha de nacimiento con tres relojes: primera captura en Wayback CDX (unas 24 peticiones por minuto), primera aparición en el índice de Common Crawl (cdx_toolkit sobre crawls sucesivos) y fecha en página con htmldate.
- Detector abierto de Pangram que usó Pew (editlens_Llama-3.2-3B, umbral 0.2) corrido en local; la disponibilidad de los pesos quedó sin verificar y, si faltan, se sustituye por Fast-DetectGPT o Binoculars. Calibración con la API de Pangram en 400 páginas (USD 0.05 por 100 palabras, primeras 500 palabras de cada una).
- Control negativo temporal: 300 páginas por nicho de crawls de Common Crawl de 2020-2021, humanas por construcción, para medir los falsos positivos del detector en cada nicho.
- Ranks de dominio de Common Crawl (harmonic centrality) y Tranco, para la posición en el grafo.
- Solo para el lazo cerrado (tramo opcional): los corpus reales ya descargados de 10-30 prompts, BM25 (bm25s) y un recuperador denso abierto (bge-small-en-v1.5).

### Arquitectura

Docker Compose con siete servicios: api (FastAPI con SSE para el tablero), worker (asyncio con httpx, un limitador por proveedor y por host), dating (cola lenta hacia Wayback con token bucket de 24 por minuto, reanudable, más la datación en Common Crawl), detector (pool de multiprocessing para la inferencia local), redis (colas y caché de respuestas de API y de páginas por hash), postgres con pgvector (JSON crudo, tablas limpias y embeddings) y web (tablero).
Flujo: carga de respuestas históricas normalizadas (prompt, motor, fecha, texto, citas) -> selección del panel -> re-ejecución hoy en 2 motores, con búsqueda y a libro cerrado -> se guarda el JSON crudo y se separan URLs recuperadas, URLs citadas y sub-consultas -> SERP de Google -> tres colas con ritmos distintos: descarga (rápida), datación (lenta, unas 6 horas para 8 mil URLs) y detector -> segmentación en oraciones y embeddings (ProcessPool) -> alineación respuesta-página y pruebas de permutación (multiprocessing) -> extracción de afirmaciones con un modelo barato -> métricas con intervalos -> API con /echo?url= y tablero con vista lado a lado.
Todo se reproduce desde caché con docker compose up, así la demo no depende de que las APIs respondan ese día.

### Algoritmo central

Lo difícil es la dirección causal: una página se parece a una respuesta porque la respuesta salió de ella o porque ella salió de la respuesta. Se ataca con cinco piezas.
(1) Reloj: solo cuentan como posibles ecos las páginas cuya fecha de nacimiento es posterior a la respuesta según al menos dos de los tres relojes. Las anteriores son el control.
(2) Alineación respuesta-página: se emparejan oraciones por similitud de embeddings y se calculan cobertura (fracción de la respuesta reproducida) y preservación de orden (subsecuencia creciente más larga de los emparejamientos). Como refinamiento, la señal 'compuesto': lo emparejado mezcla material de dos o más de las fuentes que la respuesta original citó, la firma de haber copiado la síntesis y no una fuente.
(3) Nulo por permutación: la misma página contra respuestas placebo (otros prompts de la misma vertical y motor) da la distribución nula; p-valor por página y control de FDR (Benjamini-Hochberg). La tasa de eco se reporta como exceso sobre el placebo y sobre el control anterior, con IC por bootstrap a nivel de prompt.
(4) Procedencia a nivel de afirmación: respuesta, respuesta a libro cerrado y los tres pasajes más relevantes de cada página se descomponen en afirmaciones atómicas emparejadas con embeddings. De ahí salen la novedad o ganancia de información de una página (fracción de sus afirmaciones que el modelo no dice ya a libro cerrado; cercana a cero es el modelo citando su reflejo) y el número efectivo de fuentes independientes de una respuesta (número de Hill sobre los grupos de páginas citadas que comparten afirmaciones, texto casi duplicado o dominio).
(5) Sesgo de fuente en producción: logit condicional dentro de cada consulta, donde la variable es si una página recuperada fue citada y los regresores son posición en la lista recuperada, probabilidad de IA, bandera de eco, novedad, antigüedad y autoridad del dominio, con errores agrupados por consulta. La parte sintética se corrige por el error del detector con las tasas medidas en el control 2020-2021 y en la muestra calibrada (Rogan-Gladen con bootstrap; bayesiano jerárquico al estilo de Visokay como extensión).
Tramo opcional, lazo cerrado: sobre el corpus real de cada consulta se itera recuperar, responder y 'publicar' m documentos derivados dentro del índice local, nunca en la web, en tres regímenes (desplazar, acumular, acumular con filtro de procedencia). Se mide por generación la parte sintética del top 8, la supervivencia de afirmaciones de cola y un número reproductivo del eco, R_e: cuántas posiciones del top ocupa en la siguiente generación la descendencia de un documento sintético. Si R_e pasa de 1, el eco toma el control.

### Que es nuevo

Apuesta de novedad alta. No aparece en ninguna sección de 'Ángulos de proyecto': el frente G la deja como pregunta abierta 3 y como concepto sin nombre.
Trabajos más cercanos: Shumailov et al. (Nature 2024) y Gerstgrasser et al. (2024) estudian el colapso al entrenar; Dai et al. (KDD 2024) y Laurito et al. (PNAS 2025) muestran la preferencia por texto de IA solo en benchmarks y en elecciones de laboratorio; Allaham y Diakopoulos (AIES 2026) dan una foto de cuánto de lo citado parece IA (cerca de 16 %, temas cívicos, un solo detector, sin intervalo ni dirección temporal); Dolezal et al. miden menor diversidad semántica en sitios nuevos; CHASE (COLM 2026) simula creadores que optimizan contra un ranker, sin el paso de respuesta a página ni anclaje en datos observados; Chen y Koudas (2026) explican la cita por la recuperación pero no miran si la página es sintética; Graphite compara publicado contra rankeado con detectores y periodos distintos.
Qué agrega: una definición operativa del fenómeno; un diseño de identificación con reloj, placebo y control anterior; la primera estimación con intervalo de la tasa de eco y del cierre del bucle; la primera medición del sesgo de fuente en motores en producción usando el conjunto recuperado contra el citado que exponen las APIs; y dos métricas reutilizables (ganancia de información de una fuente citada y fuentes efectivas independientes). Hasta donde muestran los reportes, no existe como paper, producto ni repo.

### Demo en vivo

El profesor dicta una consulta o elige una del panel. En vivo, en 60 a 90 segundos: salen en paralelo las llamadas a dos motores, con búsqueda y a libro cerrado; la tabla de URLs recuperadas y citadas se llena; cada página recibe fecha de nacimiento, probabilidad de IA y novedad; aparece el veredicto de esa respuesta, por ejemplo 'nueve citas que equivalen a tres fuentes independientes' con su intervalo.
Segundo momento: vista lado a lado de la respuesta histórica de 2025, una página nacida en 2026 y la respuesta de hoy, con las oraciones alineadas resaltadas y la flecha del tiempo respuesta -> página -> cita.
Tercer momento: /echo sobre una URL que alguien proponga: fecha por tres relojes (consulta a Wayback en vivo), score de eco con su p-valor y ganancia de información.
Si el tramo opcional entró: botón 'correr el lazo', cinco generaciones sobre el corpus real de esa consulta con dos interruptores (acumular o desplazar, filtro de procedencia).
Precalculado: el panel de 200 prompts con unas 8 mil páginas descargadas y fechadas, la calibración del detector, la distribución nula y las gráficas de tasa de eco por cohorte de nacimiento, nicho y motor. Si una API falla, la misma consulta corre desde caché.

### Mvp 2 semanas

Días 1-2 (punto de decisión): bajar los datasets históricos y comprobar que traen texto de respuesta, fecha y prompts útiles (si no, respaldo por corte de entrenamiento); confirmar los pesos del detector abierto y los campos de las dos APIs.
Días 3-6: panel de 200 prompts x 2 motores (OpenAI y Claude) x 3 corridas = 1,200 llamadas con búsqueda, más libro cerrado; SERP; descarga de unas 8 mil páginas; las dos colas de datación; detector, calibración en 400 páginas y control 2020-2021.
Días 7-10: alineación, nulo por permutación y FDR; afirmaciones emparejadas solo con embeddings; novedad y fuentes efectivas; logit condicional del sesgo de fuente; validación manual de 100 pares marcados como eco.
Días 11-14: tablero, vista lado a lado, /echo, Compose, snapshot y README.
Se recorta: el lazo cerrado (entra reducido a 10 consultas solo si la semana 1 termina a tiempo; si no, pasa a extensión), el juez de implicación, la señal 'compuesto', el bayesiano jerárquico, Gemini y Perplexity, las interfaces de consumo, la comparación de versiones de una misma URL en Wayback y cualquier serie de tiempo.

### Extensiones

Lazo cerrado completo en 30 consultas, 8 generaciones y 3 regímenes, con R_e por régimen. Panel prospectivo: guardar las respuestas de hoy y volver cada mes a buscar sus ecos, lo que convierte la estimación retrospectiva en la primera serie de tiempo del eco. Comparar las versiones de 2021 y 2026 de una misma URL en Wayback para ver si las páginas citadas se reescribieron hacia el estilo del modelo. AI Overviews y AI Mode con los scrapers de treg. Reordenador que penaliza fuentes de ganancia cero o sin procedencia, empaquetado como librería para quien construye RAG. Banco de pruebas público y preprint.

### Metricas de exito

Validez del instrumento: precisión de 80 % o más en 100 pares marcados como eco y revisados a mano; nulo calibrado (cerca de 5 % de falsos positivos en pares placebo); acuerdo entre relojes de 85 % o más en 300 URLs de fecha conocida; falsos positivos del detector de 2 % o menos en el control 2020-2021 de cada nicho y kappa de 0.6 o más contra Pangram en la muestra calibrada (Pew obtuvo 0.61).
Resultado: tasa de eco en páginas posteriores menos placebo con IC 95 %; fracción de las citas actuales que son eco, por motor; razón de momios del sesgo de fuente con IC 95 %; diferencia de score sintético y de centralidad entre eco y no eco. Placebo: las páginas anteriores no deben mostrar exceso de eco.
Ingeniería: una consulta de punta a punta en menos de 90 segundos; 8 mil URLs fechadas en menos de 8 horas sin intervención; /echo en menos de 15 segundos; panel completo reproducible desde caché.
Criterio honesto de fracaso: si el exceso sobre el placebo no se distingue de cero con 200 prompts, se reporta la cota superior y el proyecto queda como instrumento de medición.

### Riesgos

- Los datasets históricos pueden no traer el texto completo de las respuestas, tener licencia restrictiva o pocos prompts comerciales; por eso los días 1-2 son punto de decisión con respaldo definido.
- Dirección causal y fuente común: una página generada con un LLM con búsqueda sobre el mismo tema se parece a la respuesta sin haberla copiado. Se declara como eco en sentido amplio (salida de motor que reingresa como fuente), se separa del eco estricto con la señal 'compuesto' y se presenta como indicio, no como prueba.
- Fechar páginas es impreciso: solo 10-15 % trae fecha en página según Pew y la primera captura de Wayback es cota superior de la fecha de nacimiento. Mitigación: regla de dos relojes y análisis de sensibilidad. Wayback además limita y a veces bloquea; la cola puede tardar más de lo previsto.
- Detector: casi toda la literatura depende de la familia Pangram y las páginas citadas son largas y estructuradas, lo que cambia la tasa de falsos positivos; los pesos abiertos están sin verificar. Mitigación: control por nicho, dos detectores y cifras siempre con intervalo.
- Deriva del motor: comparar citas de 2025 con las de hoy mezcla cambios de versión con eco. Se controla con varias corridas y reportando por motor. Además, lo que recupera la API no es idéntico a lo que ve el usuario en la interfaz de consumo.
- Alcance: aun sin el lazo cerrado son tres bloques (datación, alineación, sesgo de fuente) en dos semanas. Es de las candidatas con mayor riesgo de quedar a medias; el orden de recorte está definido.
- La rúbrica pide evitar datos simulados y el lazo cerrado genera documentos derivados. Por eso queda como tramo opcional y se justifica así: solo se simulan generaciones futuras; el corpus semilla, los recuperadores y los modelos son reales.
- Resultado nulo o pequeño en 2026: sigue siendo hallazgo ('el filtro aguanta'), pero la demo pierde fuerza. Hay que cuidar que la demo muestre el sistema y no solo gráficas.

### Conexion narrativa

Es la teoría del internet muerto convertida en mecanismo medible: máquinas que escriben para máquinas y se citan entre sí. La frase de Kan entra directa: producir contenido ya no cuesta, y lo que decide quién existe es entrar al circuito de recuperación. La presión por vender alimenta el lazo, porque cada respuesta citada se vuelve la plantilla que copia el siguiente equipo de marketing. La manipulación de decisiones aparece como consecuencia: nueve citas que en realidad son tres fuentes dan una apariencia de consenso que no existe. Le da a la presentación su imagen final y su número: de cada 100 fuentes que hoy cita una IA, cuántas son su propia voz de regreso.

### Costo estimado

MVP: USD 250 a 450. Motores, 1,200 llamadas con búsqueda: USD 70 a 120 con claude-opus-5-5 (USD 4 y 20 por millón de tokens), menos con Sonnet o Haiku. Calibración con Pangram: unos USD 100. Extracción de afirmaciones: desde unos USD 5 con claude-haiku-5-5 (USD 0.10 y 0.50 por millón) hasta unos USD 130 con claude-opus-5-5; la Batch API lo baja a la mitad. SERP: menos de USD 20. GPU rentada opcional para el detector: USD 20 a 30. Versión completa (300 prompts, 3 motores, 5 corridas y lazo cerrado): USD 500 a 700.

## Prueba de novedad (revisor independiente)

### Veredicto

existe_parcialmente

### Trabajos mas cercanos

- **nombre**: Druck y Smith (Graphite), 'RAG Collapse: LLM Responses Collapse When Retrieved Documents Are Self-Authored' (arXiv 2608.22118, 22 ago 2026; versión web 'AI Search Collapse', 11 jun 2026); **tipo**: paper; **url**: https://arxiv.org/abs/2608.22118; **que_hace**: Simula el bucle completo: la respuesta del modelo se reescribe como artículo web (sin citas) y vuelve a entrar como referencia. Usa tres diseños (Replace All, Replace One y Search, con vector store de OpenAI sobre un pool fijo), GPT-5.2, Gemini 3 Pro y Claude Sonnet 4.5, 1,019 prompts y 1,528 simulaciones, con referencias originales de ChatGPT y AI Overviews de enero de 2026. El 79.6 % de las simulaciones colapsa. Las referencias autoescritas se citan 38.9 %, contra 7.4 % de las humanas y 9.4 % de otras de IA, y unas 2.9 veces más con la calidad controlada. Con GPTZero reportan que 38.9 % (ene) y 42.7 % (jun 2026) de las referencias de ChatGPT parecen IA. Liberan los datos crudos en Google Drive.; **diferencia_con_la_nuestra**: Ya le pone nombre y definición operativa al fenómeno ('RAG collapse' o 'AI search collapse'), así que la premisa de que es un hueco 'sin nombre' es falsa. Todo es simulación: los autores dicen de forma explícita que no prueban que ya ocurra en producción, y el 42.7 % es proporción de IA, no de páginas derivadas de respuestas. No usan reloj, placebo ni control anterior. La H1 de la idea es justamente la prueba de campo que les falta.
- **nombre**: Senapati, Druck, Fatima, Yilmazel, Rastogi, Zeng y Smith (UMass Amherst + Graphite), 'Does Retrieval Augmented Generation Collapse When It Retrieves AI-Generated Documents?' (GroundLM @ EMNLP 2026); **tipo**: repo; **url**: https://github.com/rag-collapse/RAG-Collapse; **que_hace**: Usa el mismo diseño recursivo con cuatro LLM abiertos (Qwen2.5-14B, Mistral-7B, Llama-3.1-8B, DeepSeek-R1-Distill) en Replace-All, Replace-One, Search y RAG agéntico, sobre 400 preguntas de comparación de entidades y HotpotQA. Las referencias autogeneradas son 12 % del contexto y reciben 26.5 % de las citas. Encuentran que la preferencia viene de que el documento deriva de la respuesta ('answer-derived') y no la explican la autoría IA, el estilo, la calidad ni la autopreferencia. Ninguna mitigación probada la frena de forma confiable: parafraseo, recuperación agéntica, re-ranking y GEPA. El código y los datos son públicos.; **diferencia_con_la_nuestra**: Cubre casi toda la H4 (lazo cerrado, regímenes y mitigaciones) con código abierto, así que el tramo opcional no aporta novedad. Además predice en laboratorio lo que la H3 quiere medir: que lo decisivo es la derivación de la respuesta y no la probabilidad de IA. No mide nada en motores comerciales ni en la web real.
- **nombre**: Kakimov, Tan (Lakehead), Gillham y Bejtic (Originality.ai), 'Auditing Citation Behavior in AI-Generated Search Summaries: A Framework and a Case Study of Google AI Overviews' (Canadian AI 2026, PMLR 318:224-235); **tipo**: paper; **url**: https://proceedings.mlr.press/v318/kakimov26a.html; **que_hace**: Es un marco observacional de citación condicionado al rank y a la procedencia. Usa 2,597 consultas YMYL de MS MARCO Web Search que disparan AI Overview, el top-100 orgánico de Google como conjunto recuperado (251,163 pares) y 39,673 citas, etiquetadas con el detector de Originality.ai. Lo IA es 6.63 % de lo recuperado y 10.34 % de lo citado. Su probabilidad de cita es 37 % mayor que la de lo humano. La brecha viene sobre todo de citas fuera del top-100 (52.7 % de las citas) y de las posiciones altas, y desaparece pasado el top-50.; **diferencia_con_la_nuestra**: Ya es la H3 medida en producción, aunque solo en AI Overviews, así que la frase 'primera medición del sesgo de fuente en producción' cae. Sus límites son los que la idea puede superar: usa el SERP como aproximación del conjunto recuperado y no el conjunto real que exponen las APIs, un detector comercial sin corregir su error y proporciones sin intervalos ni modelo agrupado por consulta. Tampoco tiene variable de eco ni datación, ni mira ChatGPT o Claude.
- **nombre**: Chen et al., 'Spiral of Silence: How is Large Language Model Killing Information Retrieval?' (ACL 2024), y Yu, Kim y Kim, 'Retrieval Collapses When AI Pollutes the Web' (WWW '26); **tipo**: paper; **url**: https://arxiv.org/abs/2602.16136; **que_hace**: Spiral of Silence (https://aclanthology.org/2024.acl-long.798) inyecta texto de LLM en el corpus de forma iterativa, en QA de dominio abierto: el texto de LLM rankea más alto y lo humano se margina, mientras la exactitud del QA no cambia. Yu et al. acuñan 'Retrieval Collapse' en dos etapas (dominio y homogeneización, luego contaminación). Con un pool de 10 mil documentos de Google para mil consultas, 67 % de contaminación del pool da más de 80 % de exposición sintética. Su código está en github.com/dongchankim-io/retrieval-collapse.; **diferencia_con_la_nuestra**: Ya existe el término 'retrieval collapse' y la idea de que la diversidad de fuentes se pierde sin reentrenar. Son simulaciones sobre pools construidos, sin el paso 'respuesta fechada → página que la copia', sin motores comerciales y sin estimar prevalencia real.
- **nombre**: Ma, Qin, Xu y Tan, 'When Content is Goliath and Algorithm is David: The Style and Semantic Effects of Generative Search Engine' (arXiv 2509.14436, 2025; SSRN 4729503); **tipo**: paper; **url**: https://arxiv.org/abs/2509.14436; **que_hace**: Con unos 10 mil sitios de la búsqueda generativa y la convencional de Google, encuentra que el motor generativo cita contenido más predecible para el LLM (menor perplejidad) y con más similitud semántica entre las fuentes elegidas. En experimentos con APIs de RAG atribuye ese efecto a la tendencia intrínseca del LLM.; **diferencia_con_la_nuestra**: Es otra evidencia en producción de que el motor premia lo que se parece a su propio estilo, el corazón de la H3, medida con perplejidad y no con detector. No separa recuperado de citado con las APIs ni tiene bandera de eco ni dirección temporal.
- **nombre**: Allaham y Diakopoulos, 'Synthetic Sources? Auditing Generative Search Engine Citations for Evidence of AI-Generated Sources' (AIES 2026); **tipo**: paper; **url**: https://arxiv.org/abs/2605.23684; **que_hace**: Usa 712 consultas reales de política, salud y ambiente en ChatGPT, Copilot, Gemini y Perplexity. Con Pangram, cerca de 16 % de las fuentes citadas que se pudieron descargar muestran señales de IA. Lo presentan como cota inferior e identifican los dominios que más aparecen.; **diferencia_con_la_nuestra**: Ya estaba en la investigación previa. Mide prevalencia de IA en lo citado, sin conjunto recuperado, sin intervalo, sin dirección temporal y sin preguntar si la fuente deriva de una respuesta anterior. La parte de la H2 que es 'cuánto de lo citado es sintético' ya está cubierta por este trabajo, por Originality.ai (10.4 % en AIO, 2025) y por Graphite (38.9 % → 42.7 % en ChatGPT).
- **nombre**: Strauss, Yang, O'Reilly, Rosenblat y Moure, 'The attribution crisis in LLM search results: Estimating ecosystem exploitation' (Data & Policy 8, e15, abr 2026); **tipo**: paper; **url**: https://arxiv.org/abs/2508.00838; **que_hace**: Con unas 14 mil conversaciones de LMArena (mar-abr 2025, 11 modelos de OpenAI, Perplexity y Google) mide la brecha entre páginas visitadas y citadas, con modelos de conteo por proveedor.; **diferencia_con_la_nuestra**: Ya usa trazas de producción con un conjunto 'visitado' frente a uno 'citado', lo mismo que la H3 pretende explotar como novedad, pero para atribución y no para procedencia sintética ni eco. Le resta novedad al argumento de usar el conjunto recuperado de la API, aunque nadie lo ha cruzado con autoría IA ni con eco.
- **nombre**: Ahrefs, 'AI Overviews cite AI-generated content more than human writing' (14 jul 2025), y Searchbloom 'Information Gain Score' (2026); **tipo**: producto; **url**: https://ahrefs.com/blog/ai-overviews-cite-ai-generated-content-more-than-human-writing/; **que_hace**: Ahrefs analiza unas 500 mil URLs citadas en AI Overviews con su detector: 87.8 % mixto, 3.6 % IA pura y una correlación de 0.017 entre la proporción de IA y el orden de cita. Le llama al bucle 'the ouroboros problem'. Searchbloom (https://searchbloom.com/blog/information-gain-score/) vende un 'Information Gain Score' de publicación, igual a 1 menos la similitud coseno máxima contra las páginas mejor rankeadas. EPFL ('Is This Collection Worth My LLM's Time?', arXiv 2502.13691) mide el 'information potential' de un corpus contra el modelo a libro cerrado con preguntas de opción múltiple.; **diferencia_con_la_nuestra**: 'Ouroboros' ya está usado para este mismo bucle desde 2025, así que el nombre no es distintivo. El 'chequeo de eco' para editores existe en versiones más burdas: Searchbloom compara contra competidores, no contra la respuesta a libro cerrado del mismo motor, y EPFL trabaja a nivel corpus, no página ni afirmación. La novedad de la ganancia de información por afirmación es real pero modesta.

### Que agrega la nuestra

Varias piezas de la idea ya no son nuevas.
- El concepto y su nombre: 'RAG collapse' o 'AI search collapse' (Graphite 2026) y 'Retrieval Collapse' (WWW '26).
- El lazo cerrado completo (H4) con regímenes y mitigaciones, con código abierto (Senapati et al., EMNLP 2026).
- El sesgo hacia texto de IA medido en un motor de producción condicionado al rank (Kakimov et al. en AI Overviews; Ma et al. con perplejidad).
- La prevalencia de IA en lo citado: 16 % (Allaham), 10.4 % (Originality.ai) y 38.9 % → 42.7 % (Graphite).
- La menor diversidad y la periferia (Dolezal, Visokay).

Lo que sí parece nuevo después de unas 20 formulaciones de búsqueda:
(1) H1, la primera estimación en la web real de la tasa de páginas-eco, es decir, páginas nacidas después de una respuesta fechada y alineadas con ella. La dirección se identifica con un reloj de dos de tres fuentes, un placebo de otros prompts y el control de páginas anteriores. Es exactamente lo que Druck y Smith dicen que no pueden probar, y no encontré a nadie que lo haga.
(2) Una H3 que discrimina: en producción, ¿el motor premia la autoría IA (lo que midió Kakimov) o la derivación de una respuesta (lo que Senapati encontró en laboratorio)? Se mide con el conjunto recuperado real que exponen las APIs de OpenAI y Claude, no con el SERP como aproximación, con logit condicional, errores agrupados e intervalos, y corrigiendo el error del detector.
(3) El eco cruzado entre motores (Claude cita ecos de respuestas de ChatGPT y al revés). Druck y Smith lo dejan como trabajo futuro y con dos motores sale casi gratis.
(4) Dos métricas reutilizables que no encontré formuladas así: la ganancia de información de una fuente por afirmación contra la respuesta a libro cerrado del mismo motor, y el número efectivo de fuentes independientes (Hill) de una respuesta.

El aporte se sostiene como instrumento de medición y prueba de campo de una predicción ya publicada, no como descubrimiento de un fenómeno sin nombre.

Dato útil para los días 1-2: los pesos pangram/editlens_Llama-3.2-3B sí están en Hugging Face (acceso con aprobación automática, licencia CC BY-NC-SA 4.0, publicados el 17 mar 2026), así que el detector abierto deja de ser 'sin verificar'.

### Como reformular para ser mas nueva

1. Cambiar el encuadre de 'hueco sin nombre' a prueba de campo: '¿Ya está pasando el RAG collapse? Primera medición en la web real del eco respuesta → página → cita'. Hay que adoptar y citar los términos de Druck y Smith (2026), Senapati et al. (2026) y Yu et al. (2026), y dejar 'Ouroboros' solo como apodo de la presentación, porque Ahrefs ya lo usó en 2025 para este bucle.
2. Poner al centro la H1 y una H3 discriminante. En el logit condicional entran a la vez la probabilidad de IA, la bandera de eco y su interacción, con una predicción escrita antes de correrlo: según el laboratorio, el eco pesa más que la autoría IA. Así el resultado es informativo salga como salga, y se contrasta con los números de Kakimov en AI Overviews.
3. Añadir el eco cruzado (motor A cita ecos de respuestas del motor B). Es barato y es trabajo futuro declarado por Graphite.
4. Respuestas históricas fechadas, en orden de prioridad:
   - Los datos crudos de Graphite: referencias de ChatGPT y AI Overviews de enero de 2026 en su Google Drive. Hay que verificar licencia y si traen el texto de la respuesta.
   - lmarena-ai/search-arena-24k en Hugging Face (2025, trazas completas).
   - Las capturas de AI Overviews y respuestas de ChatGPT que el Internet Archive guarda desde finales de 2025: son respuestas fechadas por construcción.
   - Los datos de Chen y Koudas.
5. Recortar la H4 a una réplica de un día con el código de rag-collapse/RAG-Collapse sobre los corpus reales del panel, presentada como demo atribuida y no como aporte. Los días liberados van a la validación manual de los pares eco y al análisis de sensibilidad de los relojes.
6. Subir la señal 'compuesto' al MVP (lo emparejado mezcla dos o más fuentes citadas por la respuesta original). Es la única evidencia de eco estricto frente al confusor de fuente común, y sin ella un revisor puede descartar la H1 como 'las dos copiaron la misma fuente'.
7. Concentrar el panel donde el eco es más probable y medible: listicles 'best X' de software B2B y reseñas, con páginas nacidas en 2026. Hay que reportar de antemano la cota superior si el exceso sobre el placebo sale nulo.

### Confianza

alta

### Limitaciones de la busqueda

- La API de arXiv limitó la tasa: varias búsquedas por frase y dos lotes de abstracts volvieron vacíos. Compensé con OpenAlex y búsqueda web.
- No usé Scholar Gateway (el frente G ya había recibido ACCESS_DENIED) ni Semantic Scholar, y tampoco las herramientas SERP de treg.
- Kakimov et al. sí lo leí en texto completo. De Druck y Smith leí el HTML de arXiv y la página de Graphite; de Senapati et al., solo el README y el abstract, no el PDF.
- No revisé el texto completo de Allaham y Diakopoulos para descartar un análisis temporal secundario.
- No verifiqué el contenido ni la licencia de los datos crudos de Graphite.
- Pueden existir estudios privados o no publicados de proveedores con interés en el tema: Graphite, Originality.ai, GPTZero, Pangram, Profound, Ahrefs.
- WebSearch es solo de EE. UU. y busqué solo en inglés, sin literatura china de GEO.
- Papers de las últimas 2-4 semanas (noviembre de 2026) o workshops de EMNLP 2026 no indexados pueden haber quedado fuera.
- No busqué patentes, más allá de saber que existe la de Google sobre 'information gain'.
- La afirmación de que 'nadie ha medido la H1 en la web real' se apoya en unas 6 búsquedas dirigidas y en la declaración explícita de Druck y Smith (ago 2026). Si hubiera un trabajo así, el veredicto pasaría a 'ya_existe'.

## Revisión de factibilidad (revisor independiente)

### Factible en 2 semanas

si_con_recortes

### Ruta critica

- Día 0 (25-26 nov): mandar el tema al profesor hoy, en un párrafo con la pregunta, los datos reales y la demo; sin su autorización no se construye nada. Confirmar la fecha del final: si cae el 7 de diciembre quedan 12 días, no 14. Crear el repo público con licencia MIT (código) y CC-BY-4.0 (datos derivados) y hacer el primer commit con docker-compose vacío. Pedir acceso en HF a pangram/editlens_roberta-large (aprobación automática) y, por si acaso, a meta-llama/Llama-3.2-3B (aprobación manual: puede tardar días). Poner topes de gasto en las llaves de Anthropic y OpenAI.
- Día 1: cargar Search Arena 24k (ya verificado: 400 MB, 24,069 filas) en Postgres con dos capas, JSON crudo y tablas limpias (prompt, motor, timestamp, respuesta, URLs citadas). Filtrar inglés y primer turno (10,174) y clasificar nicho con regex. Curar a mano entre 120 y 200 prompts comerciales genéricos; los idiosincráticos tipo 'boba shop at berkeley' no generan páginas-eco.
- Día 2 (PUNTO DE DECISIÓN): runner asyncio con un semáforo por proveedor y caché en Redis por hash de la petición. Probar 5 prompts por motor: Claude con web search y allowed_callers=['direct'] para que el conjunto recuperado sea el que el modelo vio (con el filtrado dinámico de web_search_20260209 no lo es), y OpenAI Responses con include=['web_search_call.action.sources']. Si las fuentes de OpenAI no traen orden o rank usable, H3 corre solo con Claude.
- Día 3: corrida completa de N prompts × 2 motores × 3 corridas con búsqueda, más libro cerrado (3 muestras), por Batch donde se pueda. Serper top 20. Arrancar el descargador (httpx + trafilatura, robots.txt y límite por host). Hay que esperar que entre 25 y 30 % de las páginas no se pueda descargar.
- Día 4: cola de datación reanudable con token bucket de 20 por minuto contra Wayback CDX y htmldate. Corre de noche: 8k URLs tardan unas 6 horas, 11 si hay 429. El reloj de Common Crawl solo entra con una consulta batch en Athena (USD 1-5); el CDX público dio 504 en 3 de 3 intentos.
- Día 5: detector en lote nativo en macOS con MPS, fuera de Docker: EditLens-RoBERTa más desklib (MIT) como segundo detector. Control negativo: snapshots 2020-2021 de Wayback de las mismas URLs o dominios, humanos por construcción y del mismo nicho. Calibración con la API de Pangram en 400 páginas (plan Professional de USD 65).
- Día 6: oraciones, embeddings bge-small (133 MB) con ProcessPool y pgvector, cobertura y LIS, y la señal discriminante barata: solapamiento de entidades o cifras idiosincráticas de la respuesta 2025 que no aparecen en las respuestas de otros motores ni en las páginas anteriores. Permutación contra placebo y BH-FDR con multiprocessing.
- Día 7: colchón. Validación manual de 100 pares marcados como eco (2-3 h). Revisión honesta: si el exceso sobre el placebo es igual en páginas que también se parecen a cualquier respuesta LLM, se reporta como convergencia de estilo y no como eco.
- Día 8: H3 con logit condicional dentro de cada consulta (citada ~ posición + p(IA) + bandera eco + novedad + antigüedad + Tranco) y errores agrupados por consulta. Fuentes efectivas independientes con número de Hill sobre clústeres de dominio, casi-duplicado y oraciones compartidas.
- Día 9: corrección Rogan-Gladen con las tasas medidas, IC por bootstrap a nivel de prompt y congelar cifras. pg_dump del snapshot como asset de un GitHub Release.
- Día 10: API FastAPI con SSE para la consulta en vivo y /echo?url=, ambos con caché y tiempo límite por etapa.
- Día 11: tablero web con tabla recuperado/citado, vista lado a lado (respuesta 2025 / página 2026 / respuesta de hoy) y 3 gráficas con IC.
- Día 12: Compose de 5 servicios con perfiles 'demo' (sin llaves, desde el snapshot) y 'live'. README de 10 líneas. Deploy en un VPS de 4 vCPU y 8 GB con autenticación básica y límite de consultas en vivo.
- Día 13: tres ensayos completos, simulacro de falla (API caída: se sirve desde caché) y video de respaldo grabado.
- Día 14: colchón y presentación (qué es, arquitectura, qué fue difícil, proceso con la bitácora de decisiones y los commits diarios).

### Recortes recomendados

- Cortar entero el lazo cerrado (H4 y R_e): son datos simulados que choca con la rúbrica, y no cabe. Pasa a extensión.
- Bajar el detector Llama-3.2-3B: el adaptador necesita el base gated manual de 6.4 GB y en CPU tarda de 20 a 65 s por página. Usar EditLens-RoBERTa (1.42 GB) más desklib (MIT) y calibrar con la API de Pangram. Binoculars y Fast-DetectGPT tampoco son de laptop: usan modelos de 2.7B a 7B.
- Tercer reloj de Common Crawl: opcional, solo vía Athena. El MVP usa Wayback + htmldate y un análisis de sensibilidad.
- Afirmaciones atómicas con LLM: sustituirlas por novedad a nivel oración (embeddings contra las respuestas a libro cerrado) y por entidades y cifras extraídas con regex. El LLM extractor (Haiku 5.5) se queda solo para las 20-30 consultas que se muestran en la demo.
- Mantener una versión barata de la señal 'compuesto/idiosincrática' (entidades y fuentes de la respuesta 2025 ausentes en otros motores y en páginas anteriores). Recortarla deja al H1 sin forma de separar el eco de 'cualquier texto LLM se parece a otro texto LLM del mismo tema'.
- Profundidad 50 de DataForSEO: fuera. Basta Serper top 20.
- Bajar el panel de 200 a 120-150 prompts en 3 nichos si la curación del día 1 no da para más. No bajar de 3 corridas por prompt, porque H3 necesita estabilidad.
- Bayesiano jerárquico, Gemini/Perplexity, interfaces de consumo, versiones de Wayback de la misma URL y series de tiempo: fuera.
- Bajar de 7 a 5 servicios (api+web, worker asyncio con descarga/datación/motores, detector con perfil opcional, postgres+pgvector, redis), porque la laptop tiene 8 GB de RAM. Las tres colas de ritmos distintos se conservan dentro de Redis.
- Las fechas por tres relojes en vivo de todas las URLs no caben con 24 peticiones por minuto. En vivo solo se fecha la URL de /echo y las URLs nuevas, con tope de 3; el resto sale de caché.

### Costo estimado usd

MVP: USD 250 a 400, con un punto medio de unos 330. Desglose: (1) Claude claude-opus-5-5 con búsqueda, 600 llamadas: cada búsqueda directa mete unos 5-8k tokens de entrada y una llamada con 2-4 búsquedas suma 20-30k de entrada (USD 4/M) más ~1k de salida (USD 20/M) más USD 0.01 por búsqueda, unos USD 0.15 por llamada, o sea USD 60-150. Batch reduce los tokens a la mitad pero limita las búsquedas. Con claude-sonnet-5-5 (USD 2/10) queda en la mitad, pero bajar de modelo es decisión de André. (2) OpenAI Responses con web search, 600 llamadas: USD 10/1k llamadas más el contenido de búsqueda cobrado a tarifa del modelo. Con gpt-5.4 (USD 2.50/15) son USD 30-50; con gpt-6.2-astra (USD 8/40), USD 90-130. (3) Libro cerrado, 2 modelos × 3 muestras × 200 prompts = 1,200 llamadas: USD 25-35. (4) Pangram: plan Professional de USD 65 al mes con USD 200 de crédito API, que cubre 400 páginas × 500 palabras (USD 100 a precio de lista). (5) Serper: menos de USD 1, o gratis con los 2,500 créditos iniciales. (6) Haiku 5.5 para afirmaciones de la demo: menos de USD 5. (7) Athena para el reloj de Common Crawl: USD 0-5. (8) GPU rentada solo si se insiste en Llama-3B: USD 0-15. (9) VPS de 4 vCPU y 8 GB por un mes (Hetzner desde EUR 5.49 para los planes compartidos más chicos; el de 8 GB ronda EUR 10-20): USD 10-25. (10) Colchón de 30 % para reintentos y depuración: USD 50-80. El estimado original del idea (USD 250-450) es razonable; lo optimista era el costo de motores de USD 70-120, porque la búsqueda directa de Claude carga el contenido de las páginas como tokens de entrada.

### Riesgos tecnicos

- Confusión de identificación en H1, el riesgo más grave. Las páginas posteriores a 2023 tienen más probabilidad de haberse escrito con LLM, y un texto LLM sobre el mismo tema se parece a cualquier respuesta LLM aunque no la copie. El placebo 'otros prompts de la misma vertical' controla el tema solo a medias. Además, las respuestas de Search Arena eran privadas del usuario: ninguna página pudo copiar ESA respuesta, a lo sumo una parecida. Mitigación: definir eco como 'salida de motor para esta consulta que reingresa'; usar como control adicional respuestas de otros motores y a libro cerrado al mismo prompt; y medir el exceso de contenido idiosincrático (entidades, cifras, mezcla de fuentes citadas) de la respuesta 2025 frente a esas respuestas. Presentarlo como indicio con intervalo, no como prueba.
- Población de prompts. Verifiqué en el parquet 10,174 prompts en inglés de primer turno y 8,389 no creativos. Con regex: B2B 270, finanzas 285, salud 115, estilo reseña 1,073; 1,267 con intención Recommendation. Muchos son long-tail idiosincrático, que difícilmente tiene páginas-eco. Mitigación: curar prompts de cabeza comercial y aceptar un panel de 120-150.
- Sesgo de datación justo donde vive el eco. Las páginas-eco probables están en la periferia del grafo, que es la que menos archiva Wayback; la regla de dos relojes puede descartarlas casi todas. El CDX de Common Crawl dio 504 en 3 de 3 consultas hoy. Mitigación: Wayback + htmldate, Athena como tercer reloj en batch y reporte de cuántas páginas quedaron sin fecha por cohorte.
- Hardware: la laptop es un M2 con 8 GB de RAM y 22 GB libres, y el daemon de Docker devolvió 500 en la prueba. Siete servicios más Llama-3B no caben. Docker en Mac no usa MPS: RoBERTa-large en CPU tarda unos 2-7 s por página (4-16 h para 8k), contra menos de 1 h nativo con MPS. Mitigación: el lote del detector corre fuera de Docker o en el VPS; el contenedor del detector solo sirve /echo en vivo.
- Detector sin calibración externa. Pew usó la variante Llama-3B con umbral 0.2; la variante RoBERTa no tiene esa calibración publicada (0 descargas en HF). Las páginas citadas son largas y estructuradas. Mitigación: control 2020-2021 por nicho, segundo detector (desklib) y kappa contra Pangram en 400 páginas. Si el kappa sale menor a 0.5, todas las cifras sintéticas van solo con corrección y amplio IC.
- H3 depende de cómo cada API expone lo recuperado. En Claude, web_search_20260209 filtra resultados con código antes de que lleguen al modelo, así que lo recuperado no es lo que el modelo vio; hay que usar allowed_callers=['direct'], que sube el costo en tokens. En OpenAI, 'sources' es la lista de URLs consultadas sin rank garantizado, y las queries salen 'usually (but not always)'. Así, la variable posición puede no estar definida para OpenAI.
- Novedad sobreestimada en H3. Chen y Koudas (2610.15033) ya reprodujeron preguntas vía API y analizaron recuperado contra citado ('every page ChatGPT cites is one its own search retrieved'). Lo nuevo es solo meter p(IA) y eco como regresores en ese paso. Hay que decirlo así para que no lo desmientan en la presentación.
- Deriva de motor. gpt-4o-search-preview, el principal de Arena 2025, se apagó el 2026-07-23, y las respuestas de hoy salen de otros modelos. Comparar 2025 con 2026 mezcla versión con eco; reportar por motor y no vender la comparación como serie de tiempo.
- Descarga: entre 23 y 27 % de las páginas citadas no se pudo descargar en geo-citation-lab (76 %) y en Allaham (73 %), y suelen ser los sitios grandes con Cloudflare, lo que sesga la muestra. Mitigación: reportar la tasa de fallo por dominio y no imputar.
- Latencia de la demo. Claude Opus 5.5 con thinking adaptativo y 2-4 búsquedas tarda de 20 a 60 s; OpenAI con razonamiento, de 10 a 40 s. Mitigación en la ruta en vivo: effort low, max_uses 3, streaming por SSE, timeout por etapa y caché de respaldo.
- Alcance: aun recortado son tres bloques (datación, alineación, sesgo de fuente) y una persona. El punto de no retorno es el día 3; si la corrida de motores no termina ese día, H1 pasa a ser 'instrumento + caso de estudio en 30 prompts' y el resultado principal es H3 más las fuentes efectivas.

### Riesgos legales y de terminos

- Difamación al nombrar dominios como 'eco', 'IA' o 'granja'. Un detector con falsos positivos, aplicado a sitios chicos con nombre propio, puede generar daño reputacional, demanda por daño moral en México o defamation en EE. UU. Mitigación: nunca usar 'spam', 'granja' ni 'copió'; reportar 'puntaje de similitud con IC y p-valor' y 'probabilidad estimada de texto IA'; presentar resultados agregados por nicho y cohorte; no publicar rankings de dominios; en la demo, las URLs de ejemplo deben ser casos validados a mano y con lenguaje probabilístico; incluir en el README la metodología, sus límites y un canal de corrección o retiro.
- Redistribución de texto de terceros en un repo público. No se suben HTML ni texto completo de las páginas. Se guardan URL, hash, métricas y fragmentos cortos para la vista lado a lado (cita para investigación). El snapshot público lleva solo derivados; el texto completo queda en el volumen local o en el VPS privado.
- Search Arena: los prompts son CC-BY-4.0 y las respuestas se rigen por los términos de cada proveedor (README del dataset). Los usuarios consintieron uso para investigación y hay redacción de PII con DLP. Mitigación: el repo publica conv_id y un script de descarga en lugar de copiar las respuestas, y cita el paper de ICLR 2026.
- EditLens (los dos tamaños) es CC-BY-NC-SA-4.0 y tiene acceso restringido. Está bien para uso académico, pero (a) no se pueden meter los pesos en la imagen Docker pública: se descargan en runtime con HF_TOKEN; (b) NC prohíbe la extensión comercial 'reordenador como librería' con ese detector; (c) un modelo derivado tendría que publicarse con la misma licencia. Llama 3.2 agrega su propia licencia y AUP si se usa el 3B.
- Anthropic exige mostrar las citas a la fuente original cuando se enseñan sus respuestas a usuarios finales, y OpenAI tiene términos similares. El tablero tiene que mostrar siempre las URLs citadas junto a cada respuesta.
- Scraping de unas 8k páginas: respetar robots.txt, User-Agent identificable genérico, 1 petición por host a la vez y sin evadir Cloudflare ni CAPTCHAs (esto también es la línea de alcance del proyecto). Wayback sufre 'olas de tráfico automatizado' (IA, 15 sep 2026): limitar a 20 por minuto y parar ante 429.
- Términos de Pangram: no verifiqué si permiten publicar comparaciones del detector (algunos proveedores prohíben el benchmarking). Leer los ToS antes de publicar el kappa contra Pangram; si lo prohíben, reportar solo la corrección agregada.
- Common Crawl: los ToU obligan a respetar derechos de terceros y a indemnizar. Solo se usa como reloj (fetch_time) y ranks, sin republicar contenido.
- Datos de Tranco y Cloudflare Radar: algunas fuentes son CC BY-NC; atribuir y no usarlos comercialmente.
- Llaves de API en un demo público: si el modo 'live' queda abierto en el VPS, cualquiera puede gastar el presupuesto. Mitigación: autenticación básica, límite de consultas por día, topes de gasto en la consola y modo demo sin llaves como predeterminado.

### Mapeo al curso

- Pipelines de datos → etapas idempotentes y reanudables: Arena (parquet) → panel → motores → URLs recuperadas y citadas → descarga → datación → detector → alineación → estadística. Capas raw (JSONB) y limpia en Postgres, y snapshot reproducible con pg_dump.
- Terminal/bash → Makefile (make ingest, make run-panel, make snapshot, make demo), curl para sondear Wayback y CC CDX, jq sobre el JSON crudo de las APIs y scripts de respaldo y restauración.
- Regex → clasificación de nicho de prompts, normalización de URLs (quitar utm_ y fragmentos, unificar www), extracción de marcadores [n] y URLs en las respuestas de Arena, extracción de entidades, cifras, precios y porcentajes para la señal idiosincrática, y fechas de respaldo cuando htmldate falla.
- Git/GitHub → repo público con licencia MIT, issues por etapa, commits diarios (evidencia contra la sospecha de 'vibe coding el día antes'), GitHub Actions que construye las imágenes y Release con el snapshot de datos derivados.
- Docker/Compose → 5 servicios (api+web, worker, detector, postgres+pgvector 0.8.7-pg17, redis) con perfiles 'demo' (sin llaves, desde el snapshot) y 'live', healthchecks y volúmenes.
- Python → todo el sistema: httpx, trafilatura, htmldate, pyarrow, sentence-transformers, statsmodels (logit condicional) y FastAPI.
- APIs → Anthropic Messages con web_search (recuperado contra citado, page_age, cited_text), OpenAI Responses con action.sources, Serper, Wayback CDX, HF Hub, Pangram, CC index/Athena y Tranco. Incluye manejo de 429, reintentos con backoff y errores dentro de respuestas 200 (web_search_tool_result_error).
- Concurrencia → asyncio + httpx para motores y descargas, con un semáforo por proveedor y por host; un token bucket de Wayback en su propia cola lenta; ThreadPool para la extracción con trafilatura (lxml); ProcessPool/multiprocessing para embeddings, alineación y 10k permutaciones del nulo; lote del detector en paralelo.
- Arquitectura → tres colas de Redis con ritmos distintos (descarga rápida, datación lenta, detector) como backpressure; caché por hash de la petición para que la demo no dependa de las APIs; Postgres como fuente de verdad; pgvector para el vecino más cercano oración-oración; SSE para empujar el progreso al tablero.

### Plan de demo en vivo

Duración total: unos 8 minutos, sin mostrar código.

(1) Gancho, 30 s: la cifra del panel ya calculada, '9 citas = K fuentes independientes', con su IC, y la razón de momios de H3.

(2) Consulta en vivo, menos de 60 s: el profesor elige una consulta del panel o dicta una nueva. Salen en paralelo Claude (búsqueda directa, effort low, max_uses 3) y OpenAI, más las dos respuestas a libro cerrado, con streaming por SSE. La tabla recuperado/citado se llena fila por fila. Cada URL recibe de caché, si ya se conoce, su fecha, su p(IA) y su novedad; si es nueva, se descarga y pasa por RoBERTa en CPU con ProcessPool, unos 15 s para 20 páginas. Al final aparece el veredicto de fuentes efectivas independientes. Wayback en vivo se llama solo para un máximo de 3 URLs nuevas.

(3) Lado a lado, precalculado: respuesta de Arena de abril de 2025, página nacida después según Wayback y htmldate, y respuesta de hoy que la cita. Oraciones alineadas resaltadas y entidades idiosincráticas marcadas. Solo casos validados a mano.

(4) /echo en vivo, menos de 15 s: una URL propuesta por alguien. Se consulta la primera captura en Wayback (unos 2 s medidos), se corre el detector, se alinea contra las respuestas del panel y el p-valor sale del nulo precalculado.

(5) Arquitectura y 'qué fue difícil', 2 min: la dirección causal (reloj, placebo, control anterior), la datación (CDX de CC caído y sesgo de Wayback) y el detector (calibración y kappa).

Precalculado: panel completo, unas 8k páginas fechadas, distribución nula, calibración y gráficas con IC.

Respaldo: si una API falla, la misma consulta sale de caché sin que se note. Si cae la red, el perfil 'demo' corre en la laptop desde el snapshot. Hay además un video grabado.

Lo que más impresiona y es seguro: ver lo recuperado contra lo citado llenarse en vivo y que el número de fuentes efectivas salga menor que el de citas.

### Cumple rubrica

Repo público con licencia: CUMPLE si el código va con MIT, los datos derivados con CC-BY-4.0 y no se versionan pesos gated ni texto completo de páginas.

Docker o Compose con README corto: CUMPLE con el recorte a 5 servicios y dos perfiles. El riesgo es la RAM de 8 GB de la laptop de desarrollo, no la del evaluador.

Accesible desde la web o fácil de correr: CUMPLE solo si (a) se despliega en un VPS con autenticación básica y (b) el perfil 'demo' arranca sin llaves desde el snapshot del Release. Sin (b), quien no tenga llaves de Anthropic y OpenAI no puede correrlo, y eso falla el 'fácil de correr en cualquier máquina'.

Evitar datos simulados: CUMPLE al recortar el lazo cerrado. Todo el MVP sale de datos reales: Arena 2025, motores de hoy, páginas reales, Wayback, Tranco y Pangram.

Demo en vivo sin código: CUMPLE, con consulta en vivo menor a 60 s, /echo menor a 15 s y respaldo de caché.

No vibe coding del día antes: CUMPLE si hay commits diarios desde el 26 de noviembre, una bitácora de decisiones (por qué allowed_callers direct, por qué RoBERTa y no Llama, CDX caído) e issues cerrados. Hay que construir esa evidencia desde el día 0.

Autorización del profesor: NO CUMPLE TODAVÍA. Es bloqueante y hay que pedirla hoy.

Problema real y defendible sin la narrativa: SÍ, como instrumento de medición (fuentes efectivas independientes y sesgo hacia texto IA en el paso recuperado → citado) para equipos de RAG e investigadores.

Novedad: real pero más estrecha de lo que dice el idea. 'Eco' con dirección temporal no tiene precedente que haya encontrado, pero el análisis recuperado contra citado vía API ya lo hicieron Chen y Koudas. Lo nuevo ahí son los regresores p(IA) y eco.

### Verificaciones hechas

- HF API lmarena-ai/search-arena-24k: público, no gated, 1 parquet de 400,678,009 bytes (lo bajé en 10 s a (tmp)/scratchpad/dl_arena/arena24k.parquet). 24,069 filas con timestamp del 2025-03-18 al 2025-05-09. Columnas: messages_a/b (respuesta completa), system_*_metadata.web_search_trace (URLs citadas), primary_intent y languages. Licencia en el README: prompts CC-BY-4.0, salidas según los términos de cada proveedor.
- Conteo sobre el parquet: 18,674 conversaciones de primer turno; 10,174 en inglés de primer turno; 8,389 no creativas. Regex por nicho: B2B 270, finanzas 285, salud 115, estilo reseña 1,073; Recommendation en inglés 1,267. Respuesta mediana de 2,105 caracteres. En una muestra de 4k filas, URLs por respuesta: sonar mediana 10; gpt-4o-search mediana 2, con 23 % sin URL. Muchos prompts son long-tail idiosincrático.
- Chen y Koudas (arXiv 2610.15033): el abstract dice 'We release data and code', pero no hay enlace en el HTML de arXiv ni en la búsqueda de GitHub. NO LOCALIZADO. El mismo abstract dice que ya compararon recuperado contra citado reproduciendo preguntas vía API.
- geo-citation-lab (yaojingang/geo-citation-lab, 809 estrellas, código MIT y contenido CC BY 4.0, unos 649 MB): 602 prompts. Los CSV traen prompt, dominio citado y metadatos de DataForSEO, pero no texto de respuesta ni fecha. NO SIRVE para H1.
- webis-de/ECIR-24 es solo un índice (README de 948 bytes, sin licencia). El código de Bevendorff está en webis-de/ecir24-seo-spam-in-search-engines (Apache-2.0, 8.5 MB, solo código: serp_crawler y warc_analysis). No verifiqué la lista de 7,392 consultas.
- Detector de Pangram: pangram/editlens_Llama-3.2-3B EXISTE, pero es un adaptador PEFT de 49 MB, gated 'auto', CC-BY-NC-SA-4.0, con 10,030 descargas. Requiere meta-llama/Llama-3.2-3B, que es gated MANUAL y pesa 6.4 GB en bf16. pangram/editlens_roberta-large: 1.42 GB, gated auto, misma licencia, 0 descargas. No pude leer las model cards sin autenticarme.
- Hardware local: Apple M2 con 8 GB de RAM, 8 núcleos y 22 GB libres; Docker 29.1.3 instalado, pero el daemon devolvió 500 en `docker info`. Cálculo: Llama-3B a 512 tokens en CPU toma de 20 a 65 s por página (inviable); RoBERTa-large de 2 a 7 s por página en CPU; los dos caben en menos de 1 h por lote con MPS nativo.
- Alternativas abiertas: desklib/ai-text-detector-v1.01 (MIT, 1.74 GB, no gated) y BAAI/bge-small-en-v1.5 (MIT, 133 MB), ambas viables en laptop.
- Common Crawl: collinfo.json lista 130 crawls, el último CC-MAIN-2026-47, y existen CC-MAIN-2020-50 y CC-MAIN-2021-04. El servidor CDX index.commoncrawl.org devolvió 504 Gateway Time-out en 3 de 3 consultas (10 s cada una) el 2026-11-25. Archivos de rank may-jun-jul 2026: domain-ranks de 2,349,720,599 bytes y host-ranks de 4,818,390,949 bytes (HTTP 200).
- Wayback CDX: consulta de primera captura con HTTP 200 en 1.95 s (ejemplo: primera captura 2018-04-21). Con 24 peticiones por minuto, 8k URLs tardan 5.6 h; con 12 por minuto por backoff, 11.1 h.
- Tranco: lista JZW4Y generada el 2026-11-24 y disponible (crux, farsight, majestic, radar, umbrella).
- Docs de Anthropic (web search): USD 10 por 1,000 búsquedas más tokens; una búsqueda fallida no se cobra. Los resultados traen url, title, page_age y encrypted_content; cited_text llega hasta 150 caracteres. Funciona en la Batch API al mismo precio, con throttling. Versiones 20250305, 20260209 (filtrado dinámico vía code execution) y 20260318; allowed_callers ['direct'] desactiva el filtrado. Claude-haiku-5-5 está en la lista de modelos soportados. Exigen mostrar las citas al usuario final. Precios (caché de la skill al 2026-11-03): Opus 5.5 USD 4/20, Sonnet 5.5 USD 2/10 y Haiku 5.5 USD 0.10/0.50 por M de tokens (hasta 100K de prompt).
- Docs de OpenAI: include=['web_search_call.action.sources'] da 'the complete list of URLs the model consulted' (solo URLs); url_citation trae start/end_index, url y title; las queries salen 'usually (but not always)'. gpt-4o-search-preview se apagó el 2026-07-23. Precios: web search USD 10/1k llamadas con el contenido cobrado a tarifa del modelo; gpt-6.2-astra USD 8/40, gpt-5.4 USD 2.50/15 y gpt-5.4-mini USD 0.75/4.50; Batch al 50 %.
- Pangram: USD 0.05 por 100 palabras y 20 % de descuento en bulk. Plan Professional de USD 65 al mes con USD 200 de crédito API; las pruebas gratuitas no incluyen crédito API. Los términos sobre publicar resultados no aparecen en la página de precios.
- Licencias de librerías: trafilatura Apache-2.0, htmldate Apache-2.0, bm25s MIT, wayback (EDGI) BSD-3, cdx_toolkit Apache-2.0. Imagen pgvector/pgvector:0.8.7-pg17 publicada el 2026-11-12.
- Hetzner Cloud: planes compartidos desde EUR 5.49 al mes. La página no lista RAM ni CPU por plan, así que el costo del VPS de 8 GB es estimado.
- No hice ninguna llamada de pago ni usé créditos de Serper, DataForSEO, Pangram, Anthropic ni OpenAI.

### Veredicto general

Se puede construir en 2 semanas solo si se recorta en serio y se replantea qué es el resultado principal.

Lo sólido y novedoso que sí cabe: un instrumento reproducible que, con dos motores en producción, separa lo recuperado de lo citado, fecha cada página, estima su probabilidad de IA con calibración y entrega (a) el número de fuentes efectivas independientes por respuesta y (b) la razón de momios de citar texto IA dado lo recuperado (source bias en producción).

Lo frágil es el titular 'tasa de eco'. Las respuestas de Arena eran privadas, las páginas escritas con LLM se parecen a cualquier respuesta LLM del mismo tema, Wayback archiva poco la periferia donde vivirían los ecos y el CDX de Common Crawl estaba caído hoy. H1 puede dar un 'positivo' que en realidad es convergencia de estilo. Debe ir con controles más fuertes (respuestas de otros motores y a libro cerrado, contenido idiosincrático) y presentarse como indicio con intervalo. La novedad de H3 es más estrecha de lo que dice el idea, porque Chen y Koudas ya compararon recuperado contra citado vía API; lo nuevo son p(IA) y eco como regresores.

Restricciones duras verificadas: la laptop tiene 8 GB, así que nada de Llama-3B ni 7 servicios; los pesos de EditLens son NC-SA y gated; y el profesor aún no autoriza.

Plan: autorización hoy, punto de decisión el día 2, corrida de motores cerrada el día 3. El lazo cerrado sale del alcance. La demo se sostiene con la consulta en vivo (recuperado contra citado y fuentes efectivas en menos de 60 s) y /echo, no con la cifra de eco. Si la cifra de eco sale nula o ambigua, el proyecto sigue siendo defendible como instrumento.

