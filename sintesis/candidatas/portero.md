# Portero: quién le cierra la puerta a la IA, quién se la abre y si eso cambia a quién citan

> Censo longitudinal de robots.txt frente a más de 100 bots de IA, construido sobre el archivo de robots.txt de Common Crawl (sin rastrear nada) y cruzado con centralidad, tráfico real, texto sintético y citas de LLM, para probar si hay selección adversa: la web humana se sale y la web que vende se queda.

Origen: datos

## Ficha de la idea

### Problema y usuario

Un publisher tiene que decidir hoy si bloquea a GPTBot, ClaudeBot, OAI-SearchBot o Google-Extended, y no tiene evidencia de qué pierde. Los datos públicos son parciales: Longpre et al. auditaron 14 mil dominios hasta 2024; Cloudflare publica agregados de su propia red; Ahrefs midió llms.txt solo entre sus clientes (28 %, cota superior). No hay censo neutral y longitudinal, y nadie cruza el bloqueo con qué tipo de sitio bloquea ni con si los motores lo siguen citando.
Usuarios: (1) el responsable de SEO o de producto de un medio o un SaaS que decide su política de bots; (2) investigadores de gobernanza de datos de IA; (3) quien audita si los motores respetan lo que publican sobre sus propios bots.

### Pregunta o hipotesis central

¿El corpus que la IA puede leer se está volviendo más sintético que la web?
H1 (selección adversa): controlando por centralidad, los sitios con menos texto de IA bloquean más a los bots de IA, y los sitios con más texto de IA los dejan pasar o los invitan (llms.txt).
H2 (quién decide): una fracción grande del bloqueo no es decisión editorial sino plantilla de plataforma (robots.txt administrado por el CDN, plugins del CMS).
H3 (qué cuesta): a igual posición en Google, bloquear el bot de búsqueda de un motor reduce la probabilidad de ser citado por ese motor; bloquear solo el de entrenamiento, no.
Subproducto auditable: tasa de 'cita pese a disallow' por motor.

### Fuentes de datos

- Archivo de robots.txt de Common Crawl: cada crawl mensual publica las respuestas de robots.txt de sus ~41 M de hosts como WARC aparte (0.14 TiB por crawl) y como subconjunto 'robotstxt' del índice columnar. Fuente casi sin usar y con años de historia.
- ai.robots.txt (MIT, 4,269 estrellas): lista de user-agents de IA; se completa con la documentación oficial de OpenAI, Anthropic, Google y Perplexity para clasificar cada bot por operador y propósito (entrenamiento, búsqueda, acción de usuario).
- Tranco top 100k como panel fijo; ranks de centralidad de Common Crawl; CrUX en BigQuery para tráfico humano.
- HTTP Archive en BigQuery (httparchive.crawl.pages, columna technologies): CDN y CMS de cada origen, para atribuir plantillas.
- Cloudflare Radar API (gratis, CC BY-NC): bots de IA más bloqueados y crawl-to-refer, como contraste externo del agregado.
- Texto para el cruce sintético: 3 páginas por host desde los WET/WARC de Common Crawl para una muestra estratificada de 12 mil hosts; detector abierto de Pangram (método de Pew) y Binoculars.
- Citas: APIs de Claude (web_search, USD 10 por 1,000 búsquedas), OpenAI y Gemini sobre 200 prompts comerciales x 5 corridas, y SERP de Google por Serper para condicionar por posición.
- robots.txt y llms.txt en vivo (una petición honesta por host) en el momento de cada cita, guardados con sello de tiempo como evidencia.

### Arquitectura

Docker Compose: api, workers, redis, postgres, web; el censo vive en Parquet particionado y se consulta con DuckDB.
Dos diseños de muestreo comparten el parser. Panel: para Tranco 100k x 8 crawls (2023-2026) se consulta el subconjunto robotstxt del índice columnar con DuckDB y se bajan solo esos registros por rango (~800 mil peticiones, asyncio con semáforo y reintentos). Corte transversal: ~2 % de los archivos robotstxt del crawl más reciente (~3 GB, ~800 mil hosts), bajados con un pipeline de bash (lista de rutas -> xargs -P -> curl) y procesados con multiprocessing + warcio, un proceso por archivo.
Etapas: parse -> tabla larga host x crawl x bot x veredicto -> fingerprint de plantillas -> enriquecimiento por host (centralidad, CrUX, CDN/CMS) -> muestra de texto y detector -> panel de citas (worker asíncrono con caché en Redis) -> modelos estadísticos -> API (/domain/{d}: historia y estado en vivo) y tablero.

### Algoritmo central

Tres piezas no triviales.
(1) Parser tolerante de robots.txt a escala: implementa RFC 9309 (grupos con varios user-agent, coincidencia más específica sin distinguir mayúsculas, la regla más larga gana, comodines * y $) sobre millones de archivos sucios (BOM, HTML servido como robots, archivos truncados, codificaciones rotas) y extensiones no estándar (Content-Signal de Cloudflare, License de RSL, Crawl-delay). Salida por host, crawl y bot: permitido, parcial o bloqueado, más una clase semántica: bloquea entrenamiento pero permite búsqueda, bloquea todo, invita.
(2) Atribución de la decisión: el bloque de reglas de IA se normaliza, se convierte en shingles y se agrupa con MinHash + LSH. Las ~50 plantillas más frecuentes se etiquetan a mano (administrada por el CDN, plugin X, copia de ai.robots.txt) y se cruzan con el CDN/CMS de HTTP Archive. Da la fracción del bloqueo que decide la plataforma y no el sitio, y la fecha en que cada host del panel cerró (detección de cambio).
(3) Inferencia: prevalencia de texto de IA por celda (estado de bloqueo x tier de centralidad) con corrección del error del detector y bootstrap; logit condicional con efectos fijos por prompt para P(citado | rango en Google, bloquea el bot de búsqueda del motor, bloquea el de entrenamiento, tier); y la auditoría directa: URLs citadas cuyo robots.txt vigente prohíbe al bot de búsqueda de ese motor.

### Que es nuevo

Extiende el ángulo D-3 con tres cruces nuevos; es la candidata de menor riesgo técnico.
Más cercanos en los reportes: el ángulo D-3 ('Closing Web Census', un crawler semanal del top 100k); Longpre et al. 2024 ('Consent in Crisis', 14 mil dominios, sin cruce con contenido ni citas); el análisis de llms.txt de Common Crawl (584,107 archivos, dos tercios de plantilla) y el de Ahrefs (97 % sin lecturas); los agregados de Cloudflare Radar; y el caso Perplexity que Cloudflare midió con dominios trampa.
Qué agrega: (a) usa el archivo histórico de robots.txt de Common Crawl en lugar de rastrear, lo que da años de historia en días; (b) cruza el bloqueo con texto sintético y centralidad para probar selección adversa, cruce que une a Longpre con Visokay y que ningún reporte encontró hecho; (c) separa decisión editorial de plantilla de plataforma; (d) convierte la pregunta abierta de D ('¿los motores citan menos a los sitios que se cierran?') en una estimación condicionada por posición en Google y en una auditoría por motor.

### Demo en vivo

En vivo: (1) se escribe un dominio conocido y aparece su línea de tiempo 2023-2026 frente a cada operador (cuándo cerró a GPTBot, si deja pasar a OAI-SearchBot), la plantilla detectada ('esto lo escribió el CDN, no el sitio') y su robots.txt de este momento, descargado y analizado al instante. (2) Se lanza un prompt comercial contra tres motores y cada fuente citada aparece con su semáforo: abierta, cerrada a entrenamiento, o cerrada a búsqueda y citada de todos modos.
Precalculado: el censo (panel de Tranco x crawls y corte de ~800 mil hosts), el fingerprint de plantillas, la muestra de hosts con detector, el panel de respuestas con citas y las gráficas de H1-H3.

### Mvp 2 semanas

Días 1-4: parser con batería de pruebas (200 robots.txt reales difíciles), corte transversal del crawl de noviembre de 2026 y panel reducido (Tranco 50k x 4 crawls).
Días 5-7: taxonomía de bots, plantillas con MinHash, join con centralidad y Tranco.
Días 8-10: panel de citas con 2 motores (150 prompts x 5), robots en vivo de los hosts citados, modelo condicional.
Días 11-14: muestra de 6 mil hosts con detector abierto, tablero, consulta por dominio, Compose y README.
Se recorta: HTTP Archive (plantillas solo por texto), CrUX, llms.txt y RSL, el tercer motor, 4 de los 8 crawls y la corrección bayesiana jerárquica (queda Rogan-Gladen).

### Extensiones

Actualización mensual automática con cada crawl nuevo. llms.txt, Content-Signal, RSL y respuestas 402 (Pay Per Crawl) en el mismo censo. Contraste sistemático con Cloudflare Radar. Laboratorio propio con un dominio trampa para verificar el cumplimiento de cada bot (réplica pequeña del experimento de Cloudflare). Estudio de evento sobre la configuración recomendada que Cloudflare publicó el 15 de septiembre de 2026.

### Metricas de exito

Parser: acuerdo de 99 % o más con un parser de referencia (el de código abierto de Google) en 5,000 pares archivo-URL y cero caídas en el corte completo.
Censo: cobertura del panel de 85 % o más de los hosts por crawl; pureza de los clústeres de plantilla de 0.9 o más en 300 revisados.
Hallazgos: razón de momios de bloqueo según tercil de texto de IA, con IC 95 %; fracción del bloqueo atribuible a plantillas; efecto del bloqueo sobre la cita condicionado por rango, con IC; tasa de cita pese a disallow por motor.
Sistema: corte transversal procesado en menos de 1 hora con 8 procesos; consulta por dominio en menos de 3 s.

### Riesgos

- robots.txt no es todo el bloqueo: lo que se bloquea en el WAF o el CDN no se ve en el archivo, así que el censo subestima. Hay que decirlo y usar Cloudflare Radar como contraste.
- Sesgo de cobertura de Common Crawl: prioriza por centralidad y muchos medios bloquean a CCBot. Su robots.txt sí queda capturado, pero su texto no: la muestra sintética de esos hosts necesita descarga directa.
- Un motor puede citar sin rastrear (índices de terceros): 'cita pese a disallow' no prueba incumplimiento. Se reporta como hecho observado, no como acusación.
- El panel de citas es chico para efectos pequeños: calcular la potencia antes y, si no alcanza, presentar H3 como exploratoria.
- H1 depende de un detector de la familia Pangram: triangular con Binoculars y reportar ambos.
- Riesgo de parecer reporte y no sistema: se mitiga con la consulta por dominio en vivo, el semáforo de fuentes y la actualización automática por crawl.
- Novedad moderada: el censo ya estaba planteado como ángulo D-3; lo nuevo son los cruces (selección adversa, plantillas, efecto sobre la cita), y es lo que hay que poner al frente.

### Conexion narrativa

La distribución tiene portero. Quien tiene algo humano y valioso que proteger cierra la puerta (o se la cierra su CDN por defecto); quien necesita vender la abre de par en par y hasta le deja instrucciones a la máquina. Si H1 se cumple, el internet que leen las IA está más muerto que el internet real, y por una razón económica: la presión por distribuir selecciona quién se queda en el cuarto. Es 'Consent in Crisis' más la teoría del internet muerto, con datos.

### Costo estimado

MVP ≈ USD 100-200: censo y detector gratis salvo cómputo local y 10-40 GB de disco; panel de citas del MVP (150 prompts x 5 corridas x 2 motores = 1,500 llamadas con búsqueda) ≈ USD 100-175 con claude-opus-5-5 y un segundo motor; SERP ≈ USD 5. Versión completa ≈ USD 250-450: panel de 3,000 llamadas con tres motores ≈ USD 200-350 y BigQuery (technologies de HTTP Archive + CrUX) ≈ USD 10-30, revisando antes los bytes que escanea cada consulta.

## Prueba de novedad (revisor independiente)

### Veredicto

existe_parcialmente

### Trabajos mas cercanos

- **nombre**: Liu, Luo, Shan, Voelker, Zhao, Savage. "Somesite I Used To Crawl: Awareness, Agency and Efficacy in Protecting Content Creators From AI Crawlers" (IMC 2025); **tipo**: paper; **url**: https://arxiv.org/abs/2411.15091; **que_hace**: Usa los snapshots de robots.txt de Common Crawl de oct 2022 a oct 2024 sobre un panel estable del Tranco top 100k (51,605 dominios; 40,455 con robots.txt en todos los snapshots), los analiza con el parser de Google y clasifica 24 agentes de IA de Dark Visitors en 4 categorías (asistente, datos, búsqueda, no documentado). Valida Common Crawl contra Internet Archive y contra un rastreo propio. Encuentra que 484 sitios quitaron el bloqueo a GPTBot (varios por acuerdos de licencia) y 79 lo permiten de forma explícita (desinformación y tiendas). También mide opciones de plataforma: un clic en Squarespace (solo 17 % de los artistas lo activa), el robots.txt por defecto de Carbonmade y 'Block AI Bots' de Cloudflare. Incluye pruebas de cumplimiento de crawlers.; **diferencia_con_la_nuestra**: Es la pieza (a) de la idea ya publicada: misma fuente (archivo de robots.txt de CC), mismo panel (Tranco 100k) y mismo parser de referencia. Termina en oct 2024 y no clasifica entrenamiento contra búsqueda al estilo OAI-SearchBot/Claude-SearchBot. No cruza con texto de IA ni con centralidad más allá del tier de Tranco, no agrupa plantillas a escala y no mide citas. La afirmación de que el archivo de CC es una 'fuente casi sin usar' es falsa: también lo usan el grupo PADAS de Passau (estadísticas anuales del archivo, sesgo por user-agent) y la charla de Common Crawl en IETF MAPRG 123.
- **nombre**: Kai Zhu. "Selective Participation in the AI Data Commons" (SSRN 6438640, mar 2026); **tipo**: paper; **url**: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6438640; **que_hace**: Panel de 9,611 medios (272,458 sitio-mes) frente a 23 crawlers, separando entrenamiento de búsqueda. 47 % de los medios con alta factualidad restringe al menos un crawler de IA, contra 8 % de los de baja factualidad, y los de mejor calidad bloquean entrenamiento pero dejan pasar búsqueda. Conclusión textual: 'the remaining accessible corpus tilts toward lower-reliability sources'.; **diferencia_con_la_nuestra**: Es la tesis de selección adversa (H1) ya formulada y medida, pero usando como proxy de calidad una calificación de factualidad y solo en medios de noticias. No mide texto sintético con detector, no controla por centralidad del grafo y no cubre sitios comerciales ni SaaS. Solo leí el abstract y la guía del autor; SSRN dio 403 y no vi la fuente de los robots.txt.
- **nombre**: Bouchaud & Ramaciotti. "Web Crawler Restrictions, AI Training Datasets & Political Biases" (arXiv 2510.09031, oct 2025), y Steinacker-Olsztyn, Gosain & Dao, "Is Misinformation More Open?" (WWW 2026); **tipo**: paper; **url**: https://arxiv.org/abs/2510.09031; **que_hace**: Bouchaud & Ramaciotti miden las restricciones del top 1M desde 2023. Bloquea un cuarto del top 1k y un décimo del top 1M. 34.2 % de los medios bloquea GPTBot, 55 % entre los de alta factualidad y solo 4.1 % entre los de derecha; concluyen que el corpus de entrenamiento se sesga hacia contenido de baja calidad o polarizado. Steinacker-Olsztyn et al. (sep 2023 a may 2025): 60 % de los sitios reputados bloquea al menos un crawler de IA contra 9.1 % de los de desinformación, y prueban el bloqueo activo por user-agent.; **diferencia_con_la_nuestra**: Ya muestran el gradiente de calidad del bloqueo y su consecuencia para el corpus, que es la narrativa de 'Portero'. Les faltan la medición directa de texto de IA, el control por centralidad, la atribución a plantillas y las citas.
- **nombre**: Marcin Lawenda. "Who sets the consent signal? Platform defaults and crawl coverage in measuring opt-outs from AI training" (arXiv 2611.18213, 13 nov 2026); **tipo**: paper; **url**: https://arxiv.org/abs/2611.18213; **que_hace**: Atribuye cada opt-out de entrenamiento a quien lo puso. Rastreó en oct 2026 3,445,751 sitios alcanzables de .pl, .cz, .sk, .hu y .de, tomados de las listas de Common Crawl, más 10,000 dominios del registro eslovaco, y comparó cada señal contra plantillas de proveedores y archivos idénticos con modelos logísticos. Las plataformas y el hosting ponen entre 15 % y 78 % de los opt-outs. Los ajustes activos por defecto alcanzan 60-95 % de los sitios de un proveedor; los que activa el dueño, como mucho 2.1 %. Las listas derivadas de CC pierden cerca de un tercio de los opt-outs eslovacos. Publica los datos en Zenodo (10.5281/zenodo.23686009).; **diferencia_con_la_nuestra**: Es H2 ya hecho, con el nombre de 'delegated consent'. Es un solo corte transversal de cinco ccTLD europeos, con coincidencia exacta o por plantilla (no MinHash/LSH) y sin cruce con CDN/CMS de HTTP Archive ni con el tiempo. También confirma el riesgo de cobertura de CC que la idea menciona.
- **nombre**: Grossman, Liu, Chen, Smith, Borcea, Chen. "How Generative AI Disrupts Search: An Empirical Study of Google Search, Gemini, and AI Overviews" (SIGIR 2026); **tipo**: paper; **url**: https://arxiv.org/abs/2604.27790; **que_hace**: Con 11,500 consultas reales compara las fuentes de Google, AI Overviews y Gemini. En un modelo lineal de probabilidad con efectos fijos por consulta, tier de Tranco y 17 categorías de Cloudflare, los sitios que bloquean Google-Extended tienen una probabilidad significativamente menor de que AIO y Gemini los recuperen. Hay 21 publishers populares con cero citas en Gemini.; **diferencia_con_la_nuestra**: Es H3 para Google. No controla por la posición orgánica en la SERP (solo por tier de Tranco), mira un solo bot (Google-Extended) y no compara motores ni separa el bot de búsqueda del de entrenamiento en OpenAI, Anthropic o Perplexity. Del lado del tráfico, Zhao & Berman (arXiv 2512.24968) ya estiman con diferencias en diferencias que los medios grandes que bloquean pierden tráfico.
- **nombre**: Chen, Qazi, Canini, Fahmy. "Fetch, Read, Reuse: How AI Search Agents Bend the Web's Rules" (arXiv 2611.30546, 23 nov 2026), y Lopez-Fonseca et al., "Do Generative AI Assistants Respect robots.txt?" (arXiv 2607.14447); **tipo**: paper; **url**: https://arxiv.org/abs/2611.30546; **que_hace**: Chen et al. hacen una medición de caja negra de las APIs de búsqueda de OpenAI, Anthropic, xAI y Google y de 10 apps. OpenAI y xAI no respetan robots.txt, nadie respeta Retry-After y el contenido se comparte en caché entre usuarios. Publican código y datos. Lopez-Fonseca et al. prueban 10 asistentes con reglas controladas de robots.txt, logs del servidor y códigos secretos en 200 ensayos.; **diferencia_con_la_nuestra**: Ya cubren con diseño experimental la 'auditoría por motor' que la idea propone como subproducto. Una tasa observacional de 'cita pese a disallow' sería un complemento descriptivo, no un hallazgo nuevo. Además prueba menos, como la propia idea reconoce.
- **nombre**: Censos y monitores existentes de robots.txt frente a bots de IA: Cloudflare Radar (top 10k semanal, API), HTTP Archive robots_txt (análisis de Paul Calvano), Ahrefs (~140 M de sitios), Crawlora AI-Crawler Blocking Index (Tranco 1M, jun 2026) y AI Crawler Atlas (Majestic 300k, cambios semanales); **tipo**: producto; **url**: https://www.crawlora.net/ai-crawler-index; **que_hace**: Radar analiza cada semana los robots.txt del top 10k con la lista ai.robots.txt y lo expone por API. Calvano usa la métrica personalizada robots_txt de HTTP Archive: 12.9 M de sitios, mensual, ene 2023 a jul 2025, y sugiere que Squarespace y Cloudflare añaden bots de IA de forma automática. Ahrefs midió ~140 M de sitios entre ago 2023 y dic 2024, por categoría. Crawlora publica 998,497 dominios del Tranco 1M con licencia CC BY (9.33 % bloquea al menos un bot de IA; medios 80.6 % contra e-commerce 11 %). AI Crawler Atlas tiene páginas por sitio y cambios semanales de 22 crawlers sobre 300k sitios. Ben Welsh rastrea a diario 1,156 medios.; **diferencia_con_la_nuestra**: Refutan la premisa de que 'no hay censo neutral y longitudinal' y quitan novedad a la demo de consulta por dominio con línea de tiempo. Ninguno cruza con texto sintético, ninguno atribuye el bloqueo a plantillas con método explícito (Calvano solo lo sugiere) y ninguno mide citas. Sirven como validación externa y como fuente ya lista.
- **nombre**: BuzzStream, "Do News Publishers That Block AI Crawlers Get Cited Less Often by AI?" (abr 2026), y Hussain, "Why Blocking AI Crawlers Costs No Citations and llms.txt Earns None" (Zenodo, sep 2026); **tipo**: reporte; **url**: https://www.buzzstream.com/?p=11713; **que_hace**: BuzzStream cruza el robots.txt de los 50 principales medios con ~4 M de citas de 3,600 prompts (ChatGPT, Gemini, AIO, AI Mode). 82.4 % de los sitios que bloquean OAI-SearchBot y 70.6 % de los que bloquean ChatGPT-User siguen apareciendo citados, y ~70 % de las citas de ChatGPT vienen de sitios que bloquean bots de recuperación. Hussain estudia 1,000 despachos de abogados: el efecto del bloqueo y de llms.txt en las citas desaparece al controlar por autoridad de dominio, 55 % de los llms.txt trae huella de plugin de WordPress y 27 de 32 bloqueadores copian la misma pila de 8 bots.; **diferencia_con_la_nuestra**: Ya hay versiones descriptivas o con controles burdos de H3 y de la 'cita pese a disallow', además de evidencia de plantillas (H2) en un vertical. No hay modelo condicional con la posición en Google por prompt ni separación sistemática de bot de búsqueda contra bot de entrenamiento por motor.

### Que agrega la nuestra

Después de unas 30 formulaciones en arXiv, OpenAlex, búsqueda web y GitHub, quedan sin hacer tres cosas concretas. El resto ya existe.

(1) H1 con texto sintético medido. Zhu, Bouchaud & Ramaciotti y Steinacker-Olsztyn muestran que los sitios 'de calidad' bloquean más, pero miden la calidad con calificaciones de factualidad o listas de desinformación y solo en medios. Visokay et al. miden texto de IA según centralidad, pero no lo cruzan con el bloqueo. No encontré ningún trabajo que estime la prevalencia de texto de IA (detector con corrección de error) según el estado de bloqueo, controlando por centralidad y en todo tipo de sitio. Esa es la contribución con más novedad.

(2) H2 global y en el tiempo. Lawenda (nov 2026) es un solo corte de cinco ccTLD europeos con coincidencia exacta de plantillas. Agrupar plantillas por similitud (MinHash), cruzarlas con CDN/CMS de HTTP Archive y fechar cuándo cerró cada host del Tranco 100k entre 2023 y 2026 sería una extensión real, sobre todo como estudio de evento alrededor de los cambios de Cloudflare (robots.txt administrado, Content Signals y los ajustes por defecto del 15 sep 2026).

(3) La interacción H1×H2: si la selección adversa sobrevive al quitar el consentimiento delegado, es decir, si solo entre quienes deciden de verdad los sitios humanos se van. Nadie la ha medido.

(4) Una parte de H3: el modelo condicional por prompt con la posición orgánica en Google, que separa en cada motor el bot de búsqueda del de entrenamiento en tres motores. Grossman solo controla por tier de Tranco y mira Google-Extended; BuzzStream es descriptivo; Hussain se limita a un vertical.

Lo que NO agrega: el censo longitudinal en sí (Somesite, HTTP Archive/Calvano, Ahrefs, Radar, Crawlora, Atlas), el uso del archivo de robots.txt de CC (Somesite, PADAS), la taxonomía entrenamiento/búsqueda (Zhu, BuzzStream), la auditoría de cumplimiento por motor (Chen et al., Lopez-Fonseca et al.) ni la consulta por dominio con historia (AI Crawler Atlas, Ben Welsh).

### Como reformular para ser mas nueva

1. Poner H1 como título y darle un estimando nítido: la 'brecha sintética del corpus con consentimiento'. Es la prevalencia de texto de IA en el corpus que respeta los opt-outs menos la del corpus completo, por crawl (2023 a 2026), por bot (GPTBot, ClaudeBot, CCBot) y por tier de centralidad. Se puede hacer como Zhang & Cheng (WaC 2026), que aplicaron el robots.txt vigente de forma retroactiva a un crawl de CC. Truco de viabilidad: muchos hosts bloquean GPTBot o ClaudeBot pero no a CCBot, así que su texto sí está en los WET. Comparar 'cerrado a GPTBot pero abierto a CCBot' contra 'abierto' evita descargar en vivo la mayor parte de la muestra. La descarga directa queda solo para los que bloquean a CCBot. Presentarlo como extensión explícita de Zhu y de Bouchaud & Ramaciotti: se pasa de una calificación de factualidad a texto sintético medido, y de medios a toda la web, con el método de corrección de Visokay (Rogan-Gladen en el MVP).

2. Recolocar H2 como réplica global y longitudinal de Lawenda ('consentimiento delegado'). Hacer un estudio de evento de los cierres que mueve la plataforma (robots.txt administrado de Cloudflare en jul 2025, Content Signals en sep 2025, ajustes por defecto del 15 sep 2026) y usarlo para depurar H1: ¿hay selección adversa solo entre quienes deciden ellos mismos? Ese cruce es lo más original del proyecto.

3. Bajar H3 a exploratoria y acotarla. Comparar sitios con política dividida (bloquean entrenamiento y permiten búsqueda) contra los que bloquean ambos, con logit condicional por prompt y la posición en la SERP. Citar a Grossman (Google-Extended), BuzzStream y Hussain como antecedentes. Reportar la 'cita pese a disallow' solo como conteo descriptivo, citando a Chen et al. (nov 2026), que ya mostraron que OpenAI y xAI no respetan robots.txt.

4. Corregir el texto de 'que_es_nuevo' y de 'problema_y_usuario'. Hay que quitar 'no hay censo neutral y longitudinal' y 'fuente casi sin usar'. Hay que citar a Somesite (mismo panel y misma fuente), al análisis de HTTP Archive de Calvano, Radar, Crawlora y AI Crawler Atlas, y usar Crawlora (Tranco 1M, CC BY) y Radar como validación externa del parser y de la cobertura.

5. Viabilidad: revisar si la métrica robots_txt de HTTP Archive en BigQuery guarda el texto completo o solo conteos por user-agent. Si guarda el texto, da un panel mensual desde 2023 en la misma fila que 'technologies' (CDN/CMS), y H2 sale casi gratis. Usar el archivo de CC para lo que HTTP Archive no tenga. Validar la cobertura de CC contra una muestra en vivo, porque Lawenda reporta que las listas de CC pierden cerca de un tercio de los opt-outs.

### Confianza

alta

### Limitaciones de la busqueda

SSRN devolvió 403, así que de varios trabajos solo vi el título o, en el caso de Zhu, el abstract y una guía. El que más preocupa es Yu-Kai Lin, "Opting Out of Generative AI? Training Data, Search Visibility, and the Traffic Rankings of News Publishers" (SSRN 7518878), que podría estar cerca de H3. Los demás son Yue Fang, "Some Bots In, Some Bots Out" (SSRN 7116819); Mor & Telang, "Spillover Effects of AI Crawler Blocking" (SSRN 6730802); Mannava (SSRN 7658098); y la metodología completa de Zhu.

Scholar Gateway respondió ACCESS_DENIED. No usé Semantic Scholar ni Google Scholar ni las herramientas de treg. La API de Zenodo falló en algunas consultas, y varios 'censos' de Zenodo y Figshare son literatura gris; uno (AI Crawler Atlas) dice que lo compiló un agente de IA sin revisión humana.

De Somesite leí el texto parcial y de Grossman una sección; de Lawenda, Bouchaud, Steinacker-Olsztyn, Hoffmann et al. (CCR 2026, ~4 M dominios con ai.txt y llms.txt) y Visokay solo los abstracts. No confirmé que el abstract de Visokay omita cualquier cruce con robots.txt en el texto completo.

gh search devolvió pocos resultados (posible límite de tasa) y no busqué datasets en Hugging Face. No verifiqué el esquema de la métrica robots_txt de HTTP Archive. No busqué literatura en idiomas distintos del inglés. La falta de un trabajo que cruce texto de IA con bloqueo (H1) se basa en no haber encontrado nada en unas 30 búsquedas, no en una revisión exhaustiva.

## Revisión de factibilidad (revisor independiente)

### Factible en 2 semanas

si_con_recortes

### Ruta critica

- D0 (25-26 nov). Lo bloqueante va primero: mandar al profesor un párrafo pidiendo autorizar el tema y confirmar la fecha del examen. Si es el 7 de diciembre quedan 11 días hábiles, no 14. Crear el repo público con licencia Apache-2.0 y el esqueleto de Compose (api, worker, redis, web) y hacer el primer commit. Sacar el token gratuito de Cloudflare Radar. Si se quiere la versión de Pew del detector, pedir ya acceso en Hugging Face a pangram/editlens y a meta-llama/Llama-3.2-3B, porque Meta aprueba a mano.
- D1-D2. Parser RFC 9309 sobre protego o robotspy: grupos con varios user-agent, la regla más larga gana, * y $, 4xx/5xx según el RFC, BOM, HTML servido como robots, líneas 'user-agent' sin dos puntos (aparecieron en la muestra) y extracción de Content-Signal. Batería de pruebas con 200 archivos reales difíciles sacados de los WARC. Validar contra google/robotstxt (C++, Apache-2.0) compilado en un contenedor, en 5,000 pares archivo-URL. CI en GitHub Actions.
- D3. Corte transversal del crawl CC-MAIN-2026-47: tomar 2,000 de los 100,000 WARC de robots.txt (~2.9 GB). Bajarlos con un pipeline de bash (shuf, luego xargs -P 2, luego curl con reintentos); a ritmo secuencial medido son ~30-40 min. Parsear con multiprocessing, que en la medición ya va a ~10,000 registros/s por proceso, y generar Parquet con host x bot x veredicto x clase. Deben salir ~1.6 M de hosts.
- D4-D5. Panel longitudinal recortado: Tranco top 20k (lista fija JZW4Y) x 4 crawls (2023-40, 2024-33, 2025-30, 2026-47). Por crawl, bajar, filtrar y borrar los 300 Parquet del subconjunto robotstxt (~6 GB) con DuckDB, porque el disco solo tiene ~20 GB libres. Luego ~100k peticiones por rango con asyncio, un limitador global de 5-8 peticiones/s, backoff con jitter y puntos de control reanudables. Corre de noche (~4-6 h). Mientras tanto, armar la taxonomía de bots por operador y propósito (entrenamiento, búsqueda, acción de usuario) con ai.robots.txt y la documentación oficial.
- D6-D7. Atribución de plantillas: normalizar el bloque de IA, agrupar primero por hash exacto y después con MinHash+LSH (datasketch) para casi duplicados. Etiquetar a mano las 50 huellas más comunes (Wix, Squarespace, Cloudflare Managed, copias de ai.robots.txt, plugins de WordPress). Calcular la fracción del bloqueo que es plantilla y la que es decisión del sitio, y la fecha de cierre de cada host del panel. Cruzar con harmonic centrality de los ranks de dominio de CC (2.5 GB).
- D8. Panel de citas, y decidir si H1 sigue. 120-150 prompts comerciales reales (autocompletado o keywords reales, no inventados) y SERP top-10 por Serper, que cabe en las 2,500 consultas gratis. Dos motores, Claude con web_search y OpenAI con web search, x 3 corridas. Worker asíncrono con caché en Redis. Leer en vivo, con sello de tiempo, el robots.txt de cada host citado y de cada host del top-10. Sin Gemini: sus términos prohíben analizar los Grounded Results.
- D9. Análisis: tasa de 'cita pese a disallow' por motor con IC de Wilson o bootstrap, y logit condicional por prompt (statsmodels ConditionalLogit) para P(citado | rango, bloquea el bot de búsqueda, bloquea el de entrenamiento, plantilla). Presentarlo como exploratorio si la potencia no alcanza. Gráficas de H2 y de la evolución del panel.
- D10. Producto: API FastAPI /domain/{d}, que lee la historia precalculada en DuckDB/Parquet y lanza la lectura en vivo como job en Redis con caché de 1 h, y tablero web con semáforo y línea de tiempo. Si el examen es el 7 de dic, aquí se congelan funciones.
- D11. Piloto de H1, solo si D8 dio luz verde: 2,000-3,000 hosts estratificados por bloqueo x plataforma x tier de centralidad. Texto desde el crawl más reciente (CDX o columnar, peticiones por rango y trafilatura). Excluir los hosts con Content-Signal ai-input=no. Correr EditLens RoBERTa de forma nativa con MPS (~7 secuencias/s medidas; ~10-20 min) y corregir con Rogan-Gladen. Si no hay luz verde, H1 pasa a extensión.
- D12. Despliegue: VPS de Hetzner (desde €5.49/mes) con Compose y Caddy. Los datos precalculados se publican como assets de un GitHub Release. README corto: 'make data && docker compose up'. El endpoint que llama a los LLM va protegido con token para que nadie lo use a costa de André. Agregar una figura de contraste con Cloudflare Radar (robots_txt/top/user_agents).
- D13. Ensayar la demo tres veces y grabar un video de respaldo. Dejar respuestas de LLM en caché, con fecha visible, por si falla la red. Guion: qué es, arquitectura, qué fue difícil (503 SlowDown, semántica de grupos, plantillas) y el proceso, con commits e issues como evidencia de que no fue vibe coding.
- D14. Margen para imprevistos. Si el examen cae después del 12 de dic, D14-D18 son para extensiones: más crawls, Tranco 50k, H1 completo.

### Recortes recomendados

- Ya no presentar el proyecto como 'fuente casi sin usar' ni a H1 como la novedad principal. Liu et al. (IMC 2025, 'Somesite I Used To Crawl') ya hicieron análisis longitudinal de robots.txt con Common Crawl. Steinacker-Olsztyn et al. (arXiv 2510.10315, v4 de ago 2026) ya mostraron la versión 'confiables contra desinformación' de la selección adversa: 60 % contra 9.1 %. Lo nuevo hay que apoyarlo en H2 (plantillas) y H3 (cita condicionada por rango, auditoría por motor).
- H1 baja a piloto con decisión el día 8, o pasa a extensión. Tres razones medidas: las plantillas de plataforma dominan el bloqueo y lo confunden; los sitios que bloquean a CCBot (4.3 % de la muestra) no tienen texto en CC; y el detector no corre en Docker en Mac.
- Panel de Tranco 20k x 4 crawls, no 100k x 8 ni 50k x 4. Con 8 peticiones paralelas, 47 % recibe 503 SlowDown. Sin paralelismo se sostienen ~7-17 peticiones/s. 800k peticiones serían 15-45 h de descarga frágil.
- Quitar Gemini del panel de citas. Sus términos de Grounding with Google Search prohíben 'cache, frame, syndicate, resell, analyze, train on, or otherwise learn from Grounded Results'. Quedan Claude y OpenAI.
- Quitar Binoculars. Necesita dos Falcon-7B (~14.4 GB cada uno en safetensors) y la laptop tiene 8 GB. Si se usa detector, que sea EditLens RoBERTa-large (1.4 GB, corre en MPS). El de Pew (LoRA sobre Llama-3.2-3B, 6.4 GB en bf16) no cabe en 8 GB.
- Quitar HTTP Archive, CrUX, llms.txt, RSL, 402/Pay Per Crawl y la corrección bayesiana jerárquica. Las plantillas se atribuyen solo por texto, porque Wix, Squarespace y Cloudflare se identifican por su firma en el propio archivo.
- Quitar Postgres. DuckDB+Parquet como base y Redis como cola y caché bastan para cubrir el tema de arquitectura con menos piezas que se puedan romper.
- Ninguna consulta histórica en vivo. El CDX dio 502/504 en los crawls viejos y DuckDB tardó 40.8 s en encontrar un solo dominio en un crawl. La línea de tiempo se precalcula; lo único en vivo es el robots.txt actual y el prompt.
- No escribir el parser desde cero. Extender protego o robotspy y validar contra google/robotstxt; el tiempo se invierte en la batería de casos sucios.
- Tranco top 20k cubre el top popular. La cola larga ya la cubre el corte transversal de ~1.6 M de hosts. Más panel no cambia la historia.

### Costo estimado usd

MVP ≈ USD 100-250; tope recomendado USD 300. Desglose: (1) Panel de citas con Claude Opus 5.5 (USD 4/20 por millón de tokens; web search USD 10 por 1,000 búsquedas): 150 prompts x 3 corridas = 450 llamadas, a ~USD 0.10-0.20 cada una por los resultados de búsqueda que entran como tokens, ≈ USD 45-90. Con Sonnet 5.5 (USD 2/10) sería ≈ USD 25-45, y conviene para la parte en vivo por velocidad. (2) OpenAI web search en modelos de razonamiento: USD 10 por 1,000 llamadas más el contenido de búsqueda cobrado como tokens del modelo. 450 llamadas con gpt-5-mini (USD 0.25/2) ≈ USD 10-15; con un modelo grande ≈ USD 30-60. (3) Pruebas y depuración, +40-50 % sobre (1)+(2) ≈ USD 30-70. (4) Serper: USD 0, porque ~150-450 consultas caben en las 2,500 gratis. (5) Common Crawl, Tranco, ai.robots.txt, Cloudflare Radar: USD 0. Se transfieren ~30 GB en total (3 GB del corte, ~24 GB de Parquet que se procesan en flujo y se borran, 2.5 GB de ranks). (6) Detector EditLens RoBERTa en MPS local: USD 0. Si se quiere la versión Llama-3B de Pew, GPU rentada unas horas ≈ USD 5-15 (estimación, sin verificar precio). (7) Hosting: Hetzner desde €5.49/mes (≈ USD 6-7) por 1-2 meses, más un dominio opcional (≈ USD 10). (8) Disco externo si hace falta, porque solo quedan ~20 GB libres: USD 0-60. La versión completa de la idea (3 motores, 3,000 llamadas, BigQuery) costaría USD 250-450, pero además choca con los términos de Gemini.

### Riesgos tecnicos

- Throttling de data.commoncrawl.org (MEDIDO). El primer GET ya devolvió 503 SlowDown. Con 8 peticiones por rango en paralelo fallaron 17 de 36 (47 %); con 1-2 a la vez, 0 de 36. Mitigación: limitador global de tasa (token bucket de 5-8 peticiones/s), backoff exponencial con jitter, checkpoint por clave para reanudar, y dimensionar el panel según ese ritmo (~20-50k registros/hora).
- El servidor CDX es inestable para crawls viejos (MEDIDO): 2.7 s para CC-MAIN-2026-47, pero 502/504 a los 9-10 s para 2023-40, 2024-33 y 2025-30 en dos intentos. Mitigación: nunca depender del CDX en la demo; para el panel, usar el índice columnar en Parquet.
- La consulta remota es lenta (MEDIDO): DuckDB sobre los 300 Parquet robotstxt de un crawl tardó 40.8 s en encontrar nytimes.com. Mitigación: precalcular en lote (bajar, filtrar con un semi-join contra la lista del panel, borrar) y servir desde un DuckDB local.
- La laptop tiene 8 GB de RAM y ~20 GB libres de disco (MEDIDO). Mitigación: procesar en flujo y borrar; poner memory_limit a DuckDB dentro de Docker Desktop; publicar los datos como assets de un GitHub Release y no dentro del repo.
- El detector no corre en Docker en Mac (MEDIDO). Un modelo del tamaño de RoBERTa-large hace 7.3 secuencias/s de 512 tokens con MPS y 0.2/s en CPU. Docker en macOS no ve la GPU, así que 18k textos tardarían ~25 h dentro del contenedor contra ~40 min nativo. Mitigación: correr el detector fuera de Compose y precalcular, o rentar una GPU. El EditLens de Pew (LoRA sobre Llama-3.2-3B, 6.4 GB en bf16) no cabe en 8 GB y Meta revisa el acceso a mano.
- Nombrar un bot no es bloquearlo (MEDIDO en 16,269 hosts). 18 % de los robots.txt con 200 nombra algún agente de IA, pero solo 5.5 % bloquea a GPTBot en la raíz. La plantilla de Squarespace mete a GPTBot y ClaudeBot en el mismo grupo que '*', así que el bloqueo es parcial. La de Wix solo nombra a PetalBot, que ai.robots.txt cuenta como bot de IA. Mitigación: clasificar con la semántica del RFC 9309, no con grep, y fijar una taxonomía propia por operador y propósito.
- Las plantillas confunden a H1 (MEDIDO). Las tres huellas principales (Wix 604, Squarespace 291, Cloudflare Managed 157) son el 54 % de los archivos que nombran agentes de IA, y las 10 primeras el 60 %. Sin controlar por plataforma, H1 mediría quién usa Squarespace, no quién decide cerrar. Mitigación: meter la plataforma como estrato o efecto fijo.
- Respuestas que no son 200 (MEDIDO): 404 13 %, 301 10 %, 403 2.9 %, 429 1.5 %. Según el RFC 9309, un 4xx permite todo y un 5xx bloquea todo. Además el WAF bloquea sin que se vea en el archivo: stackoverflow.com devolvió 418 a un User-Agent honesto. Mitigación: estado 'desconocido' explícito, seguir los 301 hacia el host canónico y reportarlo como límite del censo.
- Sesgo de cobertura: los sitios que bloquean a CCBot no tienen texto en CC, que es justo la población de H1. Mitigación: bajar el texto directamente con un UA honesto que respete las reglas para '*', o declarar H1 como piloto.
- La API no es la interfaz de consumo y las respuestas no son deterministas: H3 mide lo que citan las APIs, no ChatGPT ni Claude.ai. Mitigación: hacer 3 corridas por prompt, poner IC y decirlo explícitamente.
- Poca potencia en H3: ~150 prompts x 10 resultados de Google dan ~1,500 pares, y solo una fracción bloquea el bot de búsqueda. Mitigación: calcular la potencia el día 8 y presentarlo como auditoría o resultado exploratorio.
- Falla de red durante la demo. Mitigación: respuestas en caché con fecha visible, video de respaldo y un modelo rápido (Sonnet 5.5) para la parte en vivo.
- Calendario: una sola persona, autorización pendiente del profesor y un examen que puede caer el 7 de diciembre. Mitigación: congelar funciones en D10, decidir H1 en D8 y pedir la autorización hoy.

### Riesgos legales y de terminos

- Términos de uso de Common Crawl: dan una licencia limitada con indemnización. Mitigación: no republicar páginas ni texto; publicar solo tablas derivadas (host x crawl x bot x veredicto, hashes de plantilla), citar a CC y excluir de la vista por dominio a quienes estén en su Opt-Out Registry.
- Redistribuir robots.txt: son archivos públicos para bots y con poca creatividad, pero conviene publicar veredictos y huellas, no un volcado masivo. Citar solo fragmentos breves de las plantillas (Wix, Squarespace, Cloudflare) como ejemplo.
- Tranco mezcla fuentes con licencias distintas (Cloudflare Radar es CC BY-NC). Mitigación: no subir la lista al repo; guardar su ID (JZW4Y, del 2026-11-24) y un script que la descargue.
- Cloudflare Radar es CC BY-NC 4.0: sirve para uso académico con atribución, no para una extensión comercial.
- El detector EditLens (Pangram) es CC BY-NC-SA 4.0 y de acceso restringido; Llama 3.2 tiene su propia licencia y Meta aprueba a mano. Mitigación: no meter los pesos en la imagen ni en el repo, usarlos solo para investigación y publicar únicamente resultados agregados. Si después hay versión comercial, cambiar a la API de Pangram.
- Gemini (VERIFICADO): sus términos prohíben 'analyze ... or otherwise learn from Grounded Results' y limitan guardar los resultados. Mitigación: sacarlo del panel.
- Serper y SERP de Google: el scraping sigue en litigio (Google contra SerpApi, donde Google podía volver a enmendar hasta ~30 nov 2026; Reddit contra SerpApi). Mitigación: volumen pequeño, guardar solo URL y posición, no republicar SERP crudas, y revisar el expediente antes de presentar.
- Content-Signal ai-input=no: la plantilla de Cloudflare define 'ai-input' como meter el contenido en un modelo de IA, y un detector lo es. Mitigación: excluir esos hosts de la muestra de texto de H1 y reportar el sesgo que eso introduce.
- Difamación por llamar 'sintético', 'spam' o 'granja' a un dominio: los detectores tienen FPR y FNR. Mitigación: nunca publicar etiquetas de texto IA por dominio, solo prevalencias por celda con IC. La vista por dominio muestra solo hechos verificables: qué dice su robots.txt, con fecha y fuente.
- Acusar a un motor ('cita pese a disallow'): hay explicaciones legítimas (índices de terceros, rastreo anterior al bloqueo, URL pegada por el usuario). Mitigación: reportarlo como coincidencia observada con la hora exacta del robots.txt, evitar palabras como 'violación' o 'incumple', y citar la documentación de cada operador.
- Lectura de robots.txt en vivo: una petición por host con User-Agent identificable y una URL de contacto genérica, respetando 429 y Retry-After. Riesgo mínimo porque ese archivo existe para que lo lean los bots.

### Mapeo al curso

- Pipelines de datos: CC paths → descarga → parse → tabla larga host x crawl x bot → huellas de plantilla → enriquecimiento (Tranco, harmonic centrality) → panel de citas → modelos → API y tablero. Cada etapa escribe Parquet y se puede reanudar.
- Terminal y bash: robotstxt.paths.gz | gunzip | shuf -n 2000 | xargs -P 2 curl con reintentos; curl -r para peticiones por rango; Makefile con 'make data'.
- Regex: líneas de robots.txt (user-agent, allow, disallow, content-signal) y conversión de los patrones * y $ a regex; normalización para las huellas; detección de HTML servido como robots y de líneas sin dos puntos; extracción de URLs citadas.
- Git y GitHub: repo público Apache-2.0 desde D0, commits diarios, issues y ADRs como bitácora, GitHub Actions que corre la batería del parser, y Release con los datos precalculados.
- Docker: Compose con api (FastAPI), worker, redis y web; contenedor aparte con google/robotstxt (C++) como parser de referencia; perfil opcional para el detector en Linux con GPU.
- Python: parser RFC 9309, warcio, DuckDB, datasketch (MinHash/LSH), statsmodels (logit condicional), trafilatura, transformers.
- APIs: Claude (web_search) y OpenAI (web search), Serper, Tranco, Cloudflare Radar, data.commoncrawl.org e index.commoncrawl.org; API propia /domain/{d}.
- Concurrencia: asyncio con semáforo y limitador de tasa para ~100k peticiones por rango (el 503 SlowDown medido es el caso de backpressure); multiprocessing para parsear WARC, que es trabajo de CPU, un proceso por archivo; threading para leer en paralelo el robots.txt de los hosts citados y las llamadas a LLM.
- Arquitectura de sistemas: Redis como cola de jobs (auditorías en vivo) y como caché (robots.txt con TTL de 1 h, respuestas de LLM); DuckDB y Parquet particionado como base; reintentos y backoff; separar lo precalculado de lo que corre en vivo.

### Plan de demo en vivo

Lo que va precalculado: el corte transversal (~1.6 M de hosts del crawl de nov 2026), el panel de Tranco 20k x 4 crawls con las fechas de cierre, las huellas de plantilla etiquetadas, el panel de citas (2 motores x 150 prompts x 3) con el robots.txt de cada fuente guardado con sello de tiempo, y las gráficas.

Lo que corre en vivo, todo en menos de un minuto:
(1) Escribir un dominio conocido, por ejemplo nytimes.com, que hoy bloquea a GPTBot, ClaudeBot, Google-Extended, OAI-SearchBot y PerplexityBot. En menos de 3 s aparece su línea de tiempo 2023-2026 por operador, la plantilla detectada y el robots.txt de este momento, bajado y analizado en ~0.1-1 s (medido), con lo que cambió respecto al último crawl. Mostrar después un sitio Squarespace o Wix: 'esta política la escribió la plataforma'.
(2) Una gráfica de H2. En la muestra de 16k hosts, Wix, Squarespace y Cloudflare Managed ya son el 54 % de los archivos que nombran bots de IA.
(3) Lanzar un prompt comercial contra Claude (Sonnet 5.5, por velocidad) y OpenAI en paralelo, ~20-45 s. Cada fuente citada sale con su semáforo: abierta, cerrada a entrenamiento, o cerrada a búsqueda y citada de todos modos.
(4) La tabla 'cita pese a disallow' por motor, con IC.

Respaldo: respuestas en caché con fecha visible y un video grabado. El endpoint que llama a los LLM va con token en el despliegue público.

Guion sin código: qué es; la arquitectura en un diagrama; qué fue difícil (503 SlowDown al 47 % con 8 en paralelo, nombrar no es bloquear, plantillas que se hacen pasar por decisiones, CDX caído); el proceso (commits, tests, decisiones).

### Cumple rubrica

Repo público con licencia: sí. Código Apache-2.0 y datos derivados como CC BY 4.0, sin la lista de Tranco, sin pesos del detector, sin texto de páginas y sin salidas de Gemini.

Docker o Compose con README corto: sí, con una salvedad. En Mac el detector no puede ir dentro de Compose porque Docker no ve la GPU; la demo usa resultados precalculados y hay un perfil aparte para Linux con GPU.

Accesible desde la web o fácil de correr: sí. VPS de Hetzner con Caddy, y en local 'make data && docker compose up' bajando un Release.

Evitar datos simulados: sí. Common Crawl real, robots.txt en vivo, llamadas reales a las APIs y prompts sacados de búsquedas reales, no inventados.

Demo en vivo sin código: sí; dominio en vivo y prompt en vivo, con respaldo.

No vibe coding el día antes: se cumple si el repo es público desde D0, con commits diarios, tests en CI e issues. Esa es la evidencia que hay que poder enseñar.

Autorización del profesor: PENDIENTE y bloqueante; pedirla hoy.

Complejidad técnica alta y real: sí (parser RFC 9309 a escala, ingesta con throttling, MinHash/LSH, logit condicional).

Problema real para alguien: sí. Un publisher que decide su política de bots puede ver qué hacen sitios como el suyo, si su política la escribió la plataforma y si los motores lo citan pese al bloqueo.

Se defiende sin la narrativa: sí, por H2 y H3.

### Verificaciones hechas

- Common Crawl collinfo.json: 130 crawls; el más reciente es CC-MAIN-2026-47 y hay 38 desde 2023 (de 2023-06 a 2026-47).
- CC-MAIN-2026-47/robotstxt.paths.gz: el primer GET dio 503 SlowDown y el reintento 200. Lista 100,000 WARC de robots.txt. Cuatro HEAD de muestra dieron 1.36-1.54 MB y accept-ranges: bytes, así que ~145 GB por crawl (cuadra con los 0.14 TiB). 2,000 archivos son ~2.9 GB.
- cc-index-table.paths.gz de 2026-47: 900 Parquet, 300 por subconjunto (robotstxt, warc, crawldiagnostics). Los de robotstxt pesan 14.8-23.4 MB (~6 GB por crawl); los de warc ~629 MB cada uno (~189 GB por crawl).
- El subconjunto robotstxt existe con 300 Parquet en 2023-40, 2024-33, 2025-30 y 2026-25. El panel 2023-2026 es viable.
- Parquet robotstxt part-00000: 189,429 filas, 124,078 hosts distintos, ordenado por url_surtkey. Estados: 200 61 %, 404 33 %, 301 5.5 %. Trae warc_filename, warc_record_offset y warc_record_length para leer por rango.
- Peticiones por rango a data.commoncrawl.org: con 8 en paralelo, 19 respuestas 206 y 17 respuestas 503 (47 %); con 2, 36 de 36 en 206 (6.6/s); secuenciales, 36 de 36 en 206 (16.6/s).
- CDX de index.commoncrawl.org para www.nytimes.com/robots.txt: 2026-47 respondió 200 en 2.7 s; 2024-33, 2023-40 y 2025-30 dieron 502/504 (~9-10 s) en dos intentos.
- DuckDB 2.0.1 con httpfs sobre los 300 Parquet remotos de un crawl: 40.8 s para encontrar un dominio. No sirve para consultas en vivo.
- Lectura por rango del registro de nytimes en 2026-47: bloquea a ClaudeBot, Google-Extended, GPTBot, OAI-SearchBot, PerplexityBot y Perplexity-User.
- Un WARC de robots.txt: 830 registros; warcio+protego procesan ~2,900 registros/s con 13 bots, en un proceso.
- Muestra de 20 WARC aleatorios (31 MB, 16.9 s secuencial, 0 fallos): 16,269 hosts y 10,806 robots.txt con 200. Content-Signal 2.5 %; disallow total para '*' 2.4 %; nombran algún agente de IA 18 %. Bloqueo en la raíz: GPTBot 5.5 %, ClaudeBot 5.1 %, Google-Extended 4.7 %, CCBot 4.3 %, OAI-SearchBot 2.6 %, PerplexityBot 2.7 %. Bloquea entrenamiento y permite búsqueda: 384 hosts; bloquea ambos: 314.
- Plantillas en esa muestra: 647 huellas distintas entre 1,941 archivos que nombran IA; las 10 primeras son el 60.3 %. Primera: Wix por defecto (604, solo nombra a PetalBot). Segunda: Squarespace (291, mete los bots de IA en el grupo de '*'). Tercera: Cloudflare Managed con 'Content-Signal: search=yes,ai-train=no' y la reserva de derechos del art. 4 de la directiva UE 2019/790 (157).
- ai.robots.txt (gh api): MIT, 4,269 estrellas, último push 22-nov-2026. robots.json trae 210 agentes con los campos operator, function y respect, e incluye el token '__usage_ai-training' del borrador AIPREF del IETF.
- Google anunció el 30-oct-2026 una señal conjunta de entrenamiento en robots.txt basada en AIPREF, que piensa soportar en 2027; Google-Extended no cambia. El parser debe reconocer ese token.
- google/robotstxt: Apache-2.0, 3,478 estrellas, C++. En PyPI: robotspy 0.13.0 (MIT) y Protego 0.7.0.
- Tranco: la lista más reciente es JZW4Y, creada el 2026-11-24 con CrUX, Farsight, Majestic, Radar y Umbrella.
- Ranks de CC (HEAD): dominio 2.35 GB (may-jul 2026) y 2.54 GB (ago-oct 2026); host 4.8 GB.
- Cloudflare Radar API: pide token (error 9106 sin auth). La documentación confirma dos endpoints de robots.txt: robots_txt/top/user_agents/directive, con conteos fully y partially, y robots_txt/top/domain_categories. Ya publica agregados de quién bloquea a qué bot.
- Hugging Face: pangram/editlens_Llama-3.2-3B es un LoRA de 49 MB sobre meta-llama/Llama-3.2-3B (restringido con aprobación manual, 6.4 GB en bf16); pangram/editlens_roberta-large pesa 1.4 GB. Ambos CC BY-NC-SA 4.0 y restringidos. tiiuae/falcon-7b y falcon-7b-instruct (Binoculars): ~14.4 GB cada uno en safetensors.
- Laptop: Apple M2, 8 GB de RAM, 8 núcleos, ~20-21 GB libres (89 % ocupado). Docker 29.1.3 y Python 3.13.
- Benchmark de roberta-large (sustituto con el mismo cómputo que EditLens RoBERTa) en fp16 con batch de 8 y 512 tokens: MPS 7.3 secuencias/s; CPU 0.2/s.
- robots.txt en vivo con un UA honesto, 10 dominios en paralelo: 1.05 s en total. stackoverflow.com devolvió 418, o sea bloqueo en el WAF.
- Precios: Claude Opus 5.5 USD 4/20, Sonnet 5.5 USD 2/10, Haiku 5.5 USD 0.10/0.50 por millón de tokens (skill claude-api, caché del 3-nov-2026); web search de Claude USD 10 por 1,000 (reporte E). OpenAI web search: USD 10 por 1,000 llamadas más tokens de contenido en modelos de razonamiento, USD 25 por 1,000 en no razonadores; gpt-5-mini USD 0.25/2. Gemini 3: 5,000 búsquedas gratis al mes, luego USD 14 por 1,000, con tope de 1,500 al día. Hetzner Cloud desde €5.49/mes.
- Términos de Gemini (aistudio.google.com/docs/terms): prohíben 'cache, frame, syndicate, resell, analyze, train on, or otherwise learn from Grounded Results'.
- Novedad (WebSearch y arXiv): Liu et al. IMC 2025 (arXiv 2411.15091) hicieron análisis longitudinal de robots.txt con datos de Common Crawl. Steinacker-Olsztyn et al. (arXiv 2510.10315, v4 del 12-ago-2026): 60.0 % de los sitios confiables bloquea al menos un crawler de IA contra 9.1 % de los de desinformación, de sep 2023 a may 2025. arXiv 2510.09031 cruza el bloqueo con sesgo político. Ahrefs mide bloqueo en ~140 M de sitios. No encontré estudio controlado sobre el efecto de bloquear el bot de búsqueda en la cita (H3), ni uno que cuantifique qué fracción del bloqueo viene de plantillas (H2).
- No verifiqué: la tarifa exacta por llamada con Opus (depende de los tokens de búsqueda), el precio de GPUs rentadas, el texto completo de la plantilla de Squarespace (lo vi truncado a 40 líneas) ni el expediente de Google contra SerpApi después del 9-nov.

### Veredicto general

Factible en ~2 semanas si se recorta, y técnicamente es la más sólida de las candidatas, pero la idea tal como está escrita promete de más en dos puntos.

Primero, la novedad está mal ubicada. El archivo de robots.txt de Common Crawl ya se usó para un análisis longitudinal (Liu et al., IMC 2025), y la versión 'confiables contra desinformación' de la selección adversa ya existe (60 % contra 9.1 %, arXiv 2510.10315). Lo que sigue sin hacerse, según lo que encontré, es H2 y H3. H2 mide cuánta de la 'política de IA' de la web la escriben las plataformas y no los sitios; la muestra real de 16k hosts ya lo sostiene: Wix, Squarespace y Cloudflare son el 54 % de los archivos que nombran bots de IA. H3 mide si bloquear el bot de búsqueda cambia la cita a igual posición en Google, con una auditoría por motor.

Segundo, el plan de ingesta es optimista. data.commoncrawl.org devuelve 503 a la mitad de las peticiones con 8 en paralelo, el CDX falla en crawls viejos y la laptop tiene 8 GB de RAM y 20 GB libres. Por eso el panel debe ser Tranco 20k x 4 crawls, todo lo histórico se precalcula, y H1 baja a piloto con decisión el día 8. H1 queda confundida por las plantillas, le falta texto justo de los sitios que bloquean y depende de un detector que no corre en Docker en Mac.

Con esos recortes, Gemini fuera por sus términos y Binoculars fuera por memoria, el MVP cuesta USD 100-250, cubre todos los temas del curso y tiene una demo en vivo de menos de un minuto: dominio con línea de tiempo y plantilla detectada, y prompt contra dos motores con semáforo de fuentes. La narrativa conecta sola: la puerta de la web la escribe la plataforma, y cerrarla tiene un costo de distribución que se puede medir. Lo único bloqueante hoy es fuera del código: la autorización del profesor y la fecha exacta del examen.

Scripts de la verificación: (tmp)/scratchpad/scripts/sample20.py, .../scripts/show_tmpl.py, .../scripts/parse_one.py y .../scripts/bench_roberta.py.

