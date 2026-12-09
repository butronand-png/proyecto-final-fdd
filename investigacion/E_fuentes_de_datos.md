# Frente E: fuentes de datos, APIs, datasets y repos

Fecha de corte: 2026-11-25. Autor: subagente del frente E.

**Cómo leer las etiquetas**
- **OFICIAL**: lo dice la documentación o el blog del propio proveedor (precios, tamaños, cuotas).
- **MEDIDO**: dato con metodología publicada (paper, benchmark, telemetría descrita).
- **ESTIMACIÓN**: cifra inferida o modelada.
- **AFIRMACIÓN DEL PROVEEDOR**: marketing sin metodología independiente.
- **ANÉCDOTA/SECUNDARIA**: foros, blogs de terceros o un solo medio. Hay que verificarla antes de usarla.
- **SIN VERIFICAR**: no la pude confirmar en una fuente primaria.

**Límite de método.** El presupuesto de búsquedas web de la sesión, compartido entre subagentes, se acabó a mitad del trabajo. Desde ahí seguí solo con lectura directa de páginas oficiales, la API de GitHub (`gh api`), la API de Hugging Face, la API de arXiv y el catálogo de treg. Quedaron pendientes los precios exactos de Ahrefs, Semrush, Moz y Similarweb, los detalles de Bluesky/Jetstream, Google Trends API y Wikidata. Todo eso se marca en "Huecos".

---

## En corto

- **Common Crawl es la fuente central, y en 2026 publicó justo lo que necesitamos.** Trae crawls mensuales; el último es CC-MAIN-2026-47, con 2.20 mil millones de páginas, 41.2 M de hosts y 767.9 M de URLs nuevas. Publica también grafos trimestrales de hosts y dominios con harmonic centrality y PageRank. En septiembre de 2026 sacó un dataset nuevo de **embeddings de 128 dimensiones para 52.9 M de hosts**, aprendidos solo de los enlaces. Sirve casi listo para detectar clústeres de enlaces artificiales [1][2][3].
- **La tesis del observatorio ya tiene un antecedente directo.** Visokay et al. (arXiv, 27 oct 2026) midieron texto IA en más de 5 M de páginas con varios detectores y corrección bayesiana del error. Encontraron que el contenido IA es **más común y crece más rápido en las páginas menos centrales** del grafo [11]. El proyecto tiene que construir sobre ese paper, no ignorarlo.
- **Medir qué citan los LLM ya se puede hacer por API oficial.** Claude cuesta USD 10 por cada 1,000 búsquedas y devuelve `cited_text` [48]. OpenAI cobra USD 10 por cada 1,000 llamadas más tokens [49], y Gemini da 5,000 prompts gratis al mes y luego USD 14 por cada 1,000 consultas [50]. Para medir la interfaz de consumo (ChatGPT, AI Overviews, AI Mode), DataForSEO y los proveedores de treg cobran entre USD 0.0024 y 0.10 por consulta [44][62].
- **Por primera vez hay "ground truth" de visibilidad en IA para sitios propios.** Bing Webmaster Tools AI Performance (feb 2026) cuenta citas en Copilot [41]. Search Console agregó reportes de IA generativa en junio de 2026, que miden impresiones en AI Overviews y AI Mode [39]. Ninguno de los dos está confirmado en la API.
- **Los datos sociales se cerraron.** Reddit exige aprobación para todo acceso nuevo a la API desde nov 2025 [28]. X pasó a pago por uso: USD 0.005 por post leído, tope de 3 M de lecturas al mes y **USD 0.20 por publicar un post con URL contra USD 0.015 sin URL** [31]. Hacker News sigue abierto y sin límite de tasa [27].
- **Detectores de IA.** En el leaderboard público de RAID, los comerciales que enviaron resultados pasan del 97 % de exactitud con 5 % de falsos positivos. Pangram y Originality no aparecen en el leaderboard [33]. El estudio independiente más citado (NBER w34223) pone a Pangram con FPR casi 0 en textos medianos y largos [56]. Todos fallan en textos de menos de 50 palabras.
- **No existe un detector open source mantenido de PBN o link spam.** En GitHub hay repos de 1 a 4 estrellas, abandonados. Para rank tracking (SerpBear, 2.2k ★) y GEO (elmo, GEOInflow, GEORank) sí hay base reutilizable [63].
- **treg sirve como mercado único** de SERP, backlinks, Moz Spam Score, scraping de respuestas de ChatGPT, Gemini y AI Mode, y Reddit y X vía terceros. **No tiene detector de texto IA, Ahrefs ni Similarweb** [62].

---

## 1. Fuentes abiertas

### 1.1 Common Crawl: crawl, índices, grafo y lo nuevo de 2026

**Crawl mensual (OFICIAL).** CC-MAIN-2026-47 se publicó el 23 nov 2026 y se recolectó del 6 al 19 de noviembre. Trae 2.20 mil millones de páginas (382.14 TiB sin comprimir), 41.2 M de hosts, 34.2 M de dominios registrados y 767.9 M de URLs que no estaban en crawls anteriores [1]. Tamaños comprimidos por formato:

- WARC (respuesta HTTP completa): 87.78 TiB
- WAT (metadatos y enlaces extraídos, en JSON): 14.26 TiB
- WET (texto plano): 6.03 TiB
- robots.txt: 0.14 TiB
- respuestas no-200: 2.75 TiB

El índice CDX ocupa 0.23 TiB y el índice columnar en Parquet, 0.21 TiB. Detalle importante para comparaciones longitudinales: antes de CC-MAIN-2025-13 cada página se truncaba a 1 MiB y desde entonces a 5 MiB [1].

**Acceso.** Hay dos vías: `s3://commoncrawl/` (se paga desde AWS fuera de us-east-1) o `https://data.commoncrawl.org/`. El servidor CDX (`index.commoncrawl.org`) no publica límite numérico, pero pide no saturarlo y recomienda el **índice columnar** (Athena o Spark) para filtrar en volumen [9]. Desde 2026 Common Crawl publica crawls en un *storage bucket* de Hugging Face y lanzó **CC-Downloader** estable, que es su descargador "polite" [10].

**Grafo de hosts y dominios (OFICIAL).** Es trimestral y está en formato BVGraph (WebGraph) y en texto. La versión de mayo a julio de 2026 (28 jul 2026) tiene:

- Hosts: 240.4 M de nodos y 3.7 mil millones de aristas. El 74.05 % son *dangling* (sin enlaces salientes) y el componente fuertemente conexo mayor tiene 36.1 M de nodos.
- Dominios: 118.0 M de nodos y 2.8 mil millones de aristas.
- Archivos de rank con **harmonic centrality y PageRank**: 4.5 GiB (hosts) y 2.2 GiB (dominios).

La versión más reciente cubre agosto a octubre de 2026; existe, pero no leí sus cifras [2][10]. Desde marzo de 2026 el sitio *Web Graph Statistics* permite graficar la HC y el PR de un dominio del top 1000 a lo largo de todos los crawls [5].

**Embeddings del grafo (OFICIAL, nuevo).** Desde el 7 sep 2026 hay vectores de 128 dimensiones para 52.9 M de hosts: el 19 % de los hosts, los que tienen al menos 8 enlaces. Se aprendieron **solo de hiperenlaces**, sin texto ni nombre de host, a partir del grafo de nov 2025 a ene 2026 y entrenados con cuGraph. Están en Hugging Face como `commoncrawl/web-graph-embeddings`, con licencia "other" según los tags del Hub [3]. Los usos que sugiere el propio CC son vecinos similares, clasificadores con pocas etiquetas y clustering. Ese es el kit de partida para detectar redes de sitios interconectados.

**Análisis recientes de CC útiles para el proyecto:**
- *llms.txt* (31 ago 2026): CC analizó 584,107 archivos. Unos dos tercios salen de un plugin o plantilla. En 136,578 casos la ruta `/llms.txt` devolvía un robots.txt, y algunos archivos contienen **prompt injections**. CCBot obedece robots.txt, no llms.txt (MEDIDO, muestra aleatoria de hosts) [4].
- Ostendorff (arXiv, 9 oct 2026): la priorización por harmonic centrality que usa CC aporta poco frente a un orden aleatorio para encontrar páginas de calidad. Conclusión para nosotros: **la cobertura de CC tiene un sesgo de muestreo conocido** que hay que modelar si medimos la "cola larga" [12].

**Términos y riesgo (OFICIAL).** Los Terms of Use (7 mar 2024) dan una licencia limitada. Obligan a respetar derechos de terceros sobre el contenido y a **indemnizar a CC, incluso por reclamos ligados a entrenamiento de IA**. La responsabilidad de CC tiene tope de USD 100 [8]. CC mantiene un *Opt-Out Registry* desde sep 2025 [6]. La News/Media Alliance (29 abr 2026) le exigió borrar contenido archivado y advertir a los usuarios [7]. Para un proyecto académico que mide y no redistribuye texto completo, el riesgo es bajo, pero hay que citar la fuente y no republicar páginas.

**CC-News.** Es el crawl de noticias desde 2016, en WARC, generado con StormCrawler (`commoncrawl/news-crawl`, activo en nov 2026). Hay espejos en Hugging Face (`vblagoje/cc_news`, `stanford-oval/ccnews`) con licencia poco clara [63].

### 1.2 HTTP Archive y Chrome UX Report (BigQuery)

- **HTTP Archive (OFICIAL).** Desde nov 2024 hay un solo dataset, `httparchive.crawl`, con todos los crawls desde junio de 2011. `crawl.pages` quedó 40 % más chico y las métricas populares se separaron en columnas propias, así que una consulta que antes escaneaba 9 TB ahora escanea unos 90 GB [14]. Sirve para la parte técnica de las páginas: tecnologías, CMS, plugins de SEO, schema y robots. No sirve para medir texto.
- **CrUX en BigQuery (OFICIAL).** Proyecto `chrome-ux-report`, tablas mensuales desde 2017-10, a nivel de origen y por país. El primer TB consultado al mes es gratis y después cuesta USD 5 por TB, según la página de CrUX [15]. El campo `experimental.popularity.rank` agrupa los orígenes en órdenes de magnitud (top 1k, 10k, 100k, 1M), con medios pasos desde oct 2022 y rank por país [17]. **Es la mejor señal pública de tráfico humano real**, porque viene de usuarios de Chrome. Sirve para separar un dominio con tráfico de uno que solo tiene enlaces.
- **CrUX API (OFICIAL).** Gratis, 150 consultas por minuto por proyecto, sin opción de pagar más cuota [16].
- En esta sesión está conectado el MCP de **Google Cloud BigQuery** (`execute_sql`). Con él se puede consultar HTTP Archive, CrUX y GDELT sin infraestructura propia.

### 1.3 Wayback Machine (CDX API)

El Internet Archive **no publica un límite**. La librería `wayback` de EDGI bajó su valor por defecto a **24 solicitudes por minuto** "para coincidir con los límites duros" del servidor y dejó de reintentar los 429 (SECUNDARIA, 2026) [19]. En 2023 un mantenedor hablaba de 60 por minuto. El 15 sep 2026 el IA reconoció "olas de tráfico automatizado" y protecciones que a veces bloquean a personas reales [18]. Según comentarios en ese post, a los usuarios con sesión iniciada ya no les sale el 429 (ANÉCDOTA). Sirve para series de tiempo de páginas concretas, por ejemplo para ver cuándo cambió un sitio a contenido IA o cuándo apareció un enlace. No sirve para volumen; para eso está el CDX de Common Crawl.

### 1.4 Rankings de popularidad y autoridad

- **Tranco (OFICIAL).** Agrega Cisco Umbrella, Majestic, Farsight, CrUX y Cloudflare Radar. Alexa salió de la lista y CrUX y Radar entraron en ago 2023. Las licencias de las fuentes cambian: Majestic es CC BY 3.0 y Radar CC BY-NC 4.0, entre otras [20]. El paper base es Le Pochat et al., NDSS 2019, y se sigue citando.
- **Open PageRank.** Hoy aparece como "by Keywords Everywhere". Da un score de 0 a 10 calculado sobre el grafo de Common Crawl. El plan gratuito permite 30,000 dominios al mes y 60 solicitudes por minuto; los pagos llegan a 4 M de dominios al mes [21]. Conviene como baseline barato, aunque se puede recalcular directo con los ranks de CC.
- **Cloudflare Radar (OFICIAL).** La API es gratis y los datos tienen licencia **CC BY-NC 4.0** [22]. Incluye *AI Insights*, con el **crawl-to-refer ratio**: cuántas páginas rastrea cada plataforma de IA por cada visita que devuelve [24]. Según el resumen de 2025, los bots de IA sin contar Googlebot fueron el 4.2 % de las solicitudes HTML de su red, Googlebot el 4.5 %, y cerca del 80 % del rastreo de IA fue para entrenamiento (MEDIDO sobre clientes de Cloudflare; lo leí en un resumen secundario, hay que verificarlo en la fuente) [23].

### 1.5 GDELT, Wikipedia/Wikidata y Hacker News

- **GDELT.** La DOC 2.0 API es abierta y sin llave, cubre una ventana móvil de unos 3 meses y devuelve hasta 250 resultados por consulta. El GKG está en BigQuery. Ojo: la copia en AWS figura como "not currently being updated" (SECUNDARIA) [25]. Sirve para medir cobertura de noticias por tema y cruzarla con lo que citan los LLM.
- **Wikimedia (MEDIDO).** Su post del 1 abr 2025 reporta que los bots son **al menos el 65 % del tráfico más costoso**, pero solo el 35 % de las páginas vistas, y que el ancho de banda de multimedia creció 50 % desde enero de 2024 por scrapers [26]. Esa es la cifra limpia de "internet muerto" del lado de la infraestructura. Los dumps de Wikipedia (CC BY-SA) y de Wikidata (CC0) siguen siendo descarga libre. Esto último es conocimiento previo: en esta sesión no verifiqué páginas de 2026.
- **Hacker News (OFICIAL).** La API de Firebase dice "There is currently no rate limit" [27]. Es la fuente social abierta más limpia en inglés para un público técnico y de founders, que encaja con la narrativa de distribución.

### 1.6 Reddit y X: el estado real del acceso

- **Reddit (OFICIAL más ANÉCDOTA).** El 11 nov 2025 anunció la *Responsible Builder Policy* en r/redditdev: **todo acceso nuevo a la API requiere aprobación previa**. Los investigadores abren un ticket, con meta de responder en 7 días; en el hilo se reportan negaciones y silencio [28]. Desde 2024 el uso comercial exige contrato [29]. Algunos blogs de vendedores dicen que las solicitudes públicas se cierran el 31 oct 2026 y la API pública en marzo de 2027: **SIN VERIFICAR**, solo lo afirman vendedores. Además Reddit demandó a SerpApi (entre otros) por DMCA en oct 2025 [47]. La alternativa histórica es **Arctic Shift** (1.9k ★, dumps y API limitada, con formulario de remoción) [30]. Está en zona gris legal: sirve para análisis agregado, no para un producto.
- **X (OFICIAL).** Cobra por uso, con créditos prepagados [31]:

  | Acción | Precio |
  |---|---|
  | Leer un post | USD 0.005 |
  | Leer un usuario | USD 0.010 |
  | Publicar un post | USD 0.015 |
  | **Publicar un post con URL** | **USD 0.200** |

  El tope es de 3 M de lecturas de posts por ciclo mensual; más allá hay que pasar a Enterprise. El modelo salió de beta en feb 2026 (SECUNDARIA) [31]. **Dato narrativo:** X cobra 13 veces más por publicar un enlace saliente. Es un precio explícito contra la distribución hacia afuera.
- **Bluesky.** El protocolo AT es abierto y `bluesky-social/jetstream` (Apache-2.0, activo en oct 2026) da el firehose en JSON [63]. No pude verificar condiciones ni volúmenes por el límite de búsquedas. Es la mejor candidata a "red social con datos abiertos" para estudiar bots.

### 1.7 Datasets en Hugging Face y académicos

Las descargas son de la API del Hub al 2026-11-25.

| Dataset | Qué es | Tamaño y licencia | Uso |
|---|---|---|---|
| FineWeb (`HuggingFaceFW/fineweb`) | CC filtrado en inglés [32] | Más de 15T tokens, ODC-By, 379k descargas | Corpus "humano" previo a 2023 por *snapshot*; base para medir el cambio de distribución |
| FineWeb-2 | Más de 1,000 idiomas [32] | ~3T palabras, ODC-By | Comparar idiomas, ya que Visokay encontró más IA en inglés |
| RAID (`liamdugan/raid`) | Benchmark de detección (ACL 2024) [33] | Más de 10 M de documentos, 11 LLM, 11 géneros, 12 ataques, MIT | Evaluar el detector propio; leaderboard abierto por PR |
| HC3 | Comparación humano contra ChatGPT [35] | CC BY-SA 4.0 | Baseline clásico, ya viejo (2023) |
| M4 / M4GT | Multi-generador y multilingüe (EACL 2024) [35] | El repo no tiene licencia | Pruebas multilingües |
| MAGE | Detección "in the wild" (ACL 2024) [35] | Apache-2.0 | Fuera de dominio |
| TSM-Bench / WETBench, DetectRL-X, LLMTrace | Nuevos de 2025–2026 (Wikipedia, 8 idiomas, localización a nivel de carácter) [36] | Licencias sin verificar | Texto mixto humano + IA, que es el caso real del contenido SEO |
| TwiBot-22 | Detección de bots en grafo (NeurIPS 2022) [37] | Repo MIT | Baseline de bots sociales |
| BotSim-24 | Bots con LLM simulados en Reddit (AAAI 2025) [37] | Disponibilidad sin confirmar | Muestra que los detectores clásicos fallan contra bots con LLM |
| CrediBench (KDD 2026) | Grafo web mensual de más de 40 M de nodos y más de 1,000 M de aristas, con 662,575 dominios etiquetados por credibilidad [13] | En Hugging Face (enlace sin confirmar) | **Etiquetas listas** para entrenar sobre el grafo (desinformación, malware, phishing) |
| `commoncrawl/web-graph-embeddings` | Embeddings de hosts [3] | 52.9 M × 128, licencia "other" | Clustering y vecinos para detectar redes de enlaces |

---

## 2. APIs de pago y comerciales

### 2.1 Datos de sitios propios: Search Console y Bing Webmaster

- **Search Console API (OFICIAL).** Search Analytics permite 1,200 consultas por minuto por sitio y por usuario, y 30 M al día por proyecto. URL Inspection permite 2,000 al día por sitio [38]. El 16 nov 2026 se agregaron `brandedClassification` (con datos desde el 21 feb 2026), `webMultimodal` (Lens y Circle to Search) y `filterLists` [40]. Desde el 3 jun 2026 existen **reportes de IA generativa**: impresiones en AI Overviews, AI Mode y Discover. Google dice que llegaron a todos los sitios el 31 ago 2026, pero **no menciona clics ni API** [39]. AI Mode también se mezcla en el total "Web" desde mediados de 2025.
- **Bing Webmaster Tools (OFICIAL).** *AI Performance* salió en public preview el 10 feb 2026. Reporta citas en Copilot, resúmenes de IA de Bing y socios: total de citas, páginas citadas y *grounding queries*, con unos 3 meses de historia [41]. En junio de 2026 sumó Intents, Topics, Citation Share y Compare [42]. En feb 2026 esos datos **no estaban en la API** [43], y no encontré confirmación posterior.
- **Para qué sirven:** son el único *ground truth* de primera mano. Si André publica un sitio experimental, puede medir causalmente qué cambios lo hacen aparecer en IA.

### 2.2 SERP

| Proveedor | Precio | Límites | Notas |
|---|---|---|---|
| **DataForSEO** (André ya tiene llave) | SERP desde USD 0.0006 por página en cola estándar; Labs USD 0.012 por tarea + 0.00012 por ítem; On-Page desde 0.00015 por página; recarga mínima de USD 50 sin vencimiento [44] | Estándar con espera, Live inmediata y más cara | Incluye SERP históricos de Labs, útiles para series de tiempo |
| **Serper** (André ya tiene llave) | USD 50 por 50k consultas (1.00 por mil) hasta USD 3,750 por 12.5 M (0.30 por mil); 2,500 gratis; créditos válidos 6 meses [45] | 50 a 300 consultas por segundo según plan | Rápido y barato; no confirmé si trae AI Overviews |
| **SerpApi** | Free: 250 al mes; Developer: USD 75 por 5,000; hasta USD 106,050 por 54 M [46] | 50 a 640k búsquedas por hora | Caro por consulta |

**Contexto legal (OFICIAL más prensa).** El 20 jul 2026 la jueza Yvonne Gonzalez Rogers (N.D. Cal.) desechó los reclamos DMCA de Google contra SerpApi. Su razonamiento fue que SearchGuard no protege material con copyright. En nov 2026 rechazó también la demanda enmendada [47]. La demanda de Reddit contra SerpApi sigue pendiente. Para el proyecto esto significa que el scraping de SERP vía proveedores sigue operando, pero el marco no está cerrado.

### 2.3 Backlinks y autoridad

| Proveedor | Precio | Qué da |
|---|---|---|
| DataForSEO Backlinks | USD 0.024 por solicitud + 0.000036 por fila; endpoints *bulk* de hasta 1,000 objetivos [44] | Índice de 1.75 billones de backlinks vivos y 188.5 mil millones de páginas, "actualizado continuamente" (AFIRMACIÓN DEL PROVEEDOR); spam score por endpoint bulk (vía treg, USD 0.024) |
| Moz (vía treg) | USD 0.0067 por URL (DA, PA, **Spam Score**); USD 0.0133 por resumen [62] | Spam Score sirve como etiqueta débil |
| SE Ranking, Serpstat, Majestic (vía treg) | USD 0.00018 a 0.0025 por llamada; Majestic USD 0.0008 por resumen [62] | Las listas de backlinks más baratas |
| Ahrefs | La API completa parece requerir plan **Enterprise**; hay "free test queries" [59] | Incluye Brand Radar (visibilidad en IA). Precio exacto SIN VERIFICAR. Hay un MCP de Ahrefs configurado en la sesión que requiere autenticación |
| Semrush | La API va incluida en SEO Business, Advanced o Enterprise y se compran "API units" [58] | Precio por unidad no publicado en la página |
| Similarweb | Solo por venta (enterprise). Hay un MCP configurado en la sesión que requiere autenticación | Tráfico estimado. No está en treg |

### 2.4 Visibilidad en IA (respuestas de LLM)

- **DataForSEO AI Optimization (OFICIAL) [44]:**

  | Endpoint | Precio | Cobertura |
  |---|---|---|
  | LLM Mentions | USD 0.10 por solicitud + 0.001 por fila | ChatGPT y Google AIO, según su FAQ |
  | AI Keyword Data | USD 0.01 por tarea + 0.0001 por keyword | Volumen de búsqueda "IA" |
  | LLM Responses | USD 0.0006 por tarea + el costo del LLM | Llama a varios LLM por API |
  | LLM Scraper | USD 0.0012 a 0.004 por página | Interfaz de ChatGPT y Gemini |

  La propia página trae ejemplos de precio inconsistentes; hay que verificarlos con una llamada de prueba.
- **Scrapers de interfaces vía treg [62]:** cloro (ChatGPT, Gemini, Google AI Mode, Bing AI Mode, de USD 0.0024 a 0.0028), crawl4ai (ChatGPT, USD 0.0032), litescrape (AI Overview y AI Mode, USD 0.00015). La diferencia importa: la respuesta de la API **no es igual** a la que ve un usuario en la interfaz, y lo que se quiere medir es la interfaz.

### 2.5 APIs de LLM con citas o grounding

| API | Precio de búsqueda | Qué devuelve |
|---|---|---|
| **Claude web search** [48] | USD 10 por 1,000 búsquedas + tokens; una búsqueda fallida no se cobra | `url`, `title`, `page_age` y citas con `cited_text` de hasta 150 caracteres; `allowed_domains`/`blocked_domains`, `user_location`, `max_uses`; versiones `web_search_20250305`, `_20260209` (filtrado dinámico) y `_20260318` |
| **OpenAI web search** [49] | USD 10 por 1,000 llamadas + tokens de contenido (versión GA). La *preview* para modelos no-razonadores cuesta USD 25 por 1,000 con contenido gratis | Una sola llamada puede disparar 2 o 3 búsquedas cobradas (ANÉCDOTA en foros) |
| **Gemini grounding** [50] | 5,000 prompts gratis al mes (compartidos entre los Gemini 3) y luego USD 14 por 1,000 **consultas** | Un prompt puede generar varias consultas a Google Search |
| **Perplexity** [51] | Search API: USD 5 por 1,000 (fast: USD 1 por 1,000). `sonar`: USD 0.25 por M de tokens de entrada y 2.50 por M de salida | No pude confirmar las tarifas por solicitud de Sonar Pro ni de Deep Research |

### 2.6 Detectores de IA con API y su exactitud publicada

**Precios (OFICIAL salvo donde se indica):**

| Detector | Precio | Notas |
|---|---|---|
| Pangram 4.1 | API a USD 0.05 por 100 palabras, 20 % de descuento en bulk; planes de USD 20 y 65 al mes con créditos de API incluidos [52] | Detecta también imagen (USD 0.25) y video (USD 0.05 por segundo) |
| Originality | 1 crédito = 100 palabras; **API solo en Enterprise** (USD 136.58 a 179 al mes por 15k créditos) [53] | |
| GPTZero | Unos USD 45 al mes por 300k palabras (SECUNDARIA, publicado por un competidor) [54] | Superhuman (antes Grammarly) anunció su compra el 23 jun 2026 [55]. Riesgo de continuidad de la API |

**Exactitud: leaderboard de RAID.** Son resultados *autoenviados* sobre el test set, que yo leí del repo el 2026-11-25 [33]. Métricas:

| Detector (fecha) | Exactitud con FPR 5 %, todo | Con FPR 1 %, todo | Con FPR 5 %, sin ataques |
|---|---|---|---|
| Winston AI (2026-09) | 100.0 % | 99.9 % | 100.0 % |
| QuillBot (2025-01) | 99.6 % | 98.1 % | 99.7 % |
| Grammarly (2026-02) | 99.5 % | 98.2 % | 99.9 % |
| GPTZero (2025-10) | 97.2 % | 92.9 % | 98.4 % |
| Desklib (open, 2024-10) | 83.8 % | 68.2 % | 92.4 % |
| Binoculars (open, zero-shot, 2024-01) | n/d | n/d | 79.0 % |

**Advertencias (MEDIDO, con matices):**
1. **Pangram y Originality no tienen envío** en `leaderboard/submissions`.
2. Los generadores de RAID son de 2023–2024. Un vendedor puede ajustar su modelo al set, porque RAID tiene split de entrenamiento.
3. El 100 % de Winston no debe citarse sin ese contexto.

**Estudio independiente (MEDIDO).** Jabarian e Imas, NBER w34223 (sep 2025), compararon Pangram, Originality, GPTZero y un RoBERTa abierto [56]:
- Los tres comerciales tuvieron FPR menor a 1 %; Pangram, prácticamente 0.
- FNR: GPTZero de 0 a 2 %, Pangram de 2 a 4 % y Originality **de 10 a 40 %**.
- Todos pierden exactitud en textos de menos de 50 palabras.

El "1 en 24,000" de falsos positivos de Pangram 4 es AFIRMACIÓN DEL PROVEEDOR, publicada vía Fast Company [57].

### 2.7 treg: qué ofrece, catalogado sin llamar

| Capacidad | Proveedores y precio por llamada (catálogo, 2026-11-25) |
|---|---|
| SERP orgánico de Google | litescrape 0.00015, crawl4ai 0.00038 (incluye AIO), serpstat 0.0005, anyapi 0.0009, DataForSEO 0.0006, Serper 0.001 |
| AI Overview y AI Mode | litescrape 0.00015; cloro 0.0024 (AI Mode, 516k muestras, 97 % de éxito); Bing AI Mode, cloro 0.0024 (nuevo, 19 nov 2026) |
| Respuestas de ChatGPT y Gemini | cloro 0.0024–0.0028; crawl4ai 0.0032; DataForSEO 0.004 |
| Menciones en LLM | DataForSEO de 0.101 a 0.104 (search, metrics, top brands, multi-target) |
| Respuesta web con citas | Perplexity 0.01–0.02; Exa 0.005; crawl4ai 0.00215 |
| Backlinks (resumen o lista) | Majestic 0.0008; SE Ranking 0.00018 (lista); Serpstat 0.0005–0.0025; Moz 0.0133; DataForSEO 0.024. La ruta de treg prueba de la más barata a la más cara y cobra cada intento fallido |
| DA, PA y Spam Score | Moz 0.0067; SE Ranking 0.0027; DataForSEO bulk spam score 0.024 |
| Tráfico estimado | DataForSEO bulk de hasta 1,000 dominios 0.0124; SpyFu 0.001; SE Ranking 0.0179 |
| SERP históricos | DataForSEO Labs 0.00012 (precio raro, verificar) |
| Reddit (búsqueda y comentarios) | tikhub 0.001, scrapecreators 0.00188, crawl4ai 0.0009. **Scrapers de terceros: riesgo de términos de uso** |
| X (búsqueda) | Oficial de X 0.005 (se necesita llave); anyapi 0.00075; crawl4ai 0.00065; tikhub 0.001 |
| **No existe** | Detector de texto IA, Ahrefs, Similarweb |

---

## 3. Tabla maestra: fuente, qué da, costo, límites, licencia y ángulo

Ángulos: **O** = observatorio de contenido sintético; **G** = inteligencia del grafo de enlaces; **V** = visibilidad y citas en LLM; **D** = distribución y economía de la atención; **B** = bots sociales.

| Fuente | Qué da | Costo | Límites y cuotas | Licencia y términos | Ángulo |
|---|---|---|---|---|---|
| Common Crawl crawl (WARC/WAT/WET) | 2.2 mil millones de páginas al mes, texto y enlaces | Gratis (cuesta el cómputo) | Sin cuota publicada; CDX "no saturar"; columnar para volumen | ToU de 2024; respetar derechos de terceros; Opt-Out Registry | O, G |
| CC web graph y ranks | Hosts y dominios con HC y PR, trimestral | Gratis | Archivos de 2 a 16 GiB | Igual que el anterior | G, O |
| CC web graph embeddings | 52.9 M de hosts × 128 dimensiones | Gratis | Un solo snapshot | HF "other" | G |
| HTTP Archive | Tecnología y metadatos de millones de páginas | BigQuery: 1 TB gratis al mes y luego pago | Costo por escaneo | Abierta | O (CMS, plugins IA) |
| CrUX (BigQuery y API) | Rendimiento y **rank de popularidad real** | BQ igual que arriba; API gratis | API: 150 por minuto | Abierta (licencia según Tranco) | D, G (tráfico contra enlaces) |
| Wayback CDX | Historial de capturas | Gratis | Unas 24 por minuto, no oficial; 429 | ToS del IA | O (cuándo cambió un sitio) |
| Tranco | Top 1 M de dominios agregado | Gratis | Diario | Mixta; Radar CC BY-NC | D, G |
| Open PageRank | Score de 0 a 10 sobre CC | Gratis hasta 30k dominios al mes | 60 por minuto | Términos de KE | G |
| Cloudflare Radar | Bots, IA, crawl-to-refer | Gratis | No verificado | CC BY-NC 4.0 | D, O |
| GDELT | Noticias globales y GKG | Gratis (BQ con costo) | DOC: 250 resultados, unos 3 meses | Abierta | V, D |
| Wikipedia y Wikidata | Dumps | Gratis | Descarga | CC BY-SA, CC0 | V |
| Hacker News API | Posts y comentarios | Gratis | "No rate limit" | API oficial | D, V, B |
| Reddit API | Posts y comentarios | Gratis para investigación aprobada; comercial con contrato | Aprobación previa | Responsible Builder Policy | D, B (difícil) |
| Arctic Shift | Dumps históricos de Reddit | Gratis | — | Gris; hay formulario de remoción | D, B |
| X API | Posts y usuarios | USD 0.005 por post leído | 3 M al mes | ToS de X | B, D |
| Hugging Face (RAID, FineWeb, etc.) | Corpus etiquetados | Gratis | — | MIT, ODC-By, CC BY-SA | O |
| Search Console API | Clics, impresiones y queries de tu sitio | Gratis | 1,200 por minuto por sitio | Solo propiedad verificada | V, D |
| Bing Webmaster | Citas en Copilot (UI) | Gratis | Sin API para IA | Solo sitio propio | V |
| DataForSEO | SERP, backlinks, Labs, LLM | De USD 0.0006 a 0.10 por llamada | Recarga mínima de USD 50 | Comercial | O, G, V |
| Serper | SERP de Google | USD 0.30 a 1 por mil | 50 a 300 por segundo | Comercial | O, V |
| SerpApi | SERP multi-motor | USD 15 a 25 por mil | Por hora | Comercial; litigio | O |
| Moz / SE Ranking / Majestic (treg) | DA, Spam Score, backlinks | USD 0.0002 a 0.013 | Saldo en treg | Comercial | G |
| Claude / OpenAI / Gemini / Perplexity | Respuestas con citas | USD 10 a 14 por mil búsquedas + tokens | Límites de tasa por org | ToS de cada uno; mostrar citas | V |
| Pangram / GPTZero / Originality | Probabilidad de IA | USD 0.05 por 100 palabras (Pangram) | Según plan | Comercial | O |

---

## 4. Repos open source reutilizables

Datos de la API de GitHub al 2026-11-25: estrellas, último push y licencia [63].

| Repo | ★ | Último push | Licencia | Qué hace | Reutilizable |
|---|---|---|---|---|---|
| commoncrawl/cc-pyspark | 460 | 2026-09 | MIT | Procesar WARC, WAT y WET con Spark | **Alta**: plantilla del pipeline |
| commoncrawl/cc-webgraph | 119 | 2026-11 | Apache-2.0 | Construir y procesar el grafo | **Alta** |
| commoncrawl/cc-index-table | 132 | 2026-11 | Apache-2.0 | Índice columnar (Athena o Spark) | Alta |
| commoncrawl/cc-downloader | 103 | 2026-11 | Apache-2.0 | Descarga "polite" | Alta |
| commoncrawl/cdx_toolkit | 227 | 2026-10 | Apache-2.0 | CDX de CC **y de Wayback** | Alta |
| commoncrawl/news-crawl | 384 | 2026-11 | Apache-2.0 | Crawler de CC-News (StormCrawler) | Media |
| vigna/webgraph-rs | 62 | 2026-11 | Apache-2.0 | WebGraph en Rust (BVGraph) | Media (rendimiento) |
| facebookresearch/cc_net | 1,046 | 2026-11 | — | Limpieza de CC | Media |
| huggingface/datatrove | 3,434 | 2026-11 | Apache-2.0 | Pipeline de FineWeb | **Alta**: dedupe y filtros |
| adbar/trafilatura | 7,173 | 2026-11 | Apache-2.0 | Extraer texto de HTML | **Alta** |
| unclecode/crawl4ai | 87,853 | 2026-11 | Apache-2.0 | Crawler y scraper para LLM | Alta |
| searxng/searxng | 39,859 | 2026-11 | AGPL-3.0 | Metabuscador | Media; cuidado con la AGPL |
| edgi-govdata-archiving/wayback | 96 | 2026-11 | BSD-3 | Cliente de Wayback consciente de los límites | Alta |
| towfiqi/serpbear | 2,192 | 2026-10 | MIT | Rank tracker self-hosted | **Alta** para la parte SERP |
| elmohq/elmo | 726 | 2026-11 | MIT | Plataforma AEO/GEO (rastrea ChatGPT y otros) | **Alta**: competidor o base |
| yaojingang/GEOInflow | 875 | 2026-11 | MIT | Analítica de crawlers de IA y referidos | Alta (logs) |
| yaojingang/GEORank | 546 | 2026-11 | Apache-2.0 | Ranking GEO | Media |
| ai-search-guru/getcito | 424 | 2026-11 | MIT | Herramienta AIO/AEO/GEO | Media |
| GEO-optim/GEO | 353 | 2025-10 | Apache-2.0 | Código del paper GEO (KDD 2024) [60] | Alta para replicar GEO-bench |
| ai-robots-txt/ai.robots.txt | 4,269 | 2026-11 | MIT | Lista de user-agents de IA | **Alta**: clasificar bots en logs y robots.txt |
| liamdugan/raid | 227 | 2026-11 | MIT | Benchmark y leaderboard | **Alta** |
| ahans30/Binoculars | 439 | 2024-05 | BSD-3 | Detector zero-shot | Alta (detector abierto propio) |
| baoguangsheng/fast-detect-gpt | 444 | 2026-02 | MIT | Detector zero-shot | Alta |
| Hello-SimpleAI/chatgpt-comparison-detection (HC3) | 1,513 | 2023-12 | — | Corpus y detectores | Baja (viejo) |
| yafuly/MAGE | 233 | 2025-03 | Apache-2.0 | Dataset y detector | Media |
| kinit-sk/mgt-detection-benchmark | 13 | 2026-11 | — | Benchmark multilingüe | Media |
| osome-iu/botometer-python | 401 | 2024-06 | MIT | Cliente de Botometer | Baja (depende de la API de X) |
| LuoUndergradXJTU/TwiBot-22 | 274 | 2025-10 | MIT | Benchmark de bots | Media |
| civictechdc/cib-mango-tree | 33 | 2026-11 | — | Analizadores de comportamiento coordinado inauténtico (CIB) | Media: coordinación entre cuentas |
| ArthurHeitmann/arctic_shift | 1,923 | 2026-11 | Sin licencia | Dumps de Reddit | Media (legal gris) |
| HackerNews/API | 13,461 | 2025-01 | MIT | Documentación de la API | Alta |
| alex9smith/gdelt-doc-api | 234 | 2025-04 | MIT | Cliente de GDELT | Alta |
| DistriNet/tranco-python-package | 24 | 2024-04 | MIT | Cliente de Tranco | Alta |
| **Detectores de link spam o PBN** | — | — | — | `williezenjiang/pbn-detector` (1 ★), `garzoand/webspam-hadoop` (4 ★), `carwynetic/Adversarial-Information-Retrieval` (0 ★) | **Hueco: no hay nada serio** |
| Checkers de backlinks | 30–61 | 2026 | Varias | `oxylabs/backlink-monitoring`, `rvalitov/backlink-checker-php` | Baja: solo verifican que el enlace exista |

---

## Ángulos de proyecto que detecté

1. **Centralidad contra contenido sintético, en el tiempo y en la SERP.** Visokay et al. midieron la prevalencia de IA según centralidad en una muestra de páginas [11]. Lo que no parece estar hecho es cruzarlo con exposición real:
   - ¿las páginas IA de baja centralidad **rankean** en Google o las **citan** los LLM?
   - Pipeline: muestra de WET de CC 2022–2026, ranks HC/PR, detector (Pangram más Binoculars, con corrección bayesiana del error como en el paper), SERP históricos de DataForSEO Labs y citas de APIs de LLM.
   - Así la pregunta pasa de "cuánto contenido IA hay" a "**cuánta atención captura**", que es justo la tesis de la presentación.
2. **Detector de redes de enlaces sobre el grafo de CC.** Es la idea original, volteada.
   - Insumos: embeddings de hosts [3], aristas del grafo, señales de HTTP Archive (CMS y plantilla), CrUX rank (tráfico real) y Wayback (antigüedad y cambios de dueño).
   - Etiquetas débiles: Moz Spam Score y spam score de DataForSEO; etiquetas fuertes: CrediBench [13].
   - El hueco en open source es total, y el método (grafo, embeddings y clasificador semisupervisado) tiene complejidad real.
3. **Brecha entre API e interfaz en lo que citan los LLM.** Panel diario de prompts en inglés que compare lo que citan las **APIs oficiales** (Claude, OpenAI, Gemini, Perplexity) contra lo que muestran las **interfaces** (cloro y el LLM Scraper de DataForSEO). Después se cruzan los dominios citados con centralidad, Tranco/CrUX y probabilidad de texto IA. Casi todas las herramientas comerciales miden una sola de las dos superficies.
4. **Experimento causal con *ground truth*.** Sitio propio con Search Console (reportes de IA generativa y API), Bing AI Performance, logs de crawlers con `ai.robots.txt` y GEOInflow, y Cloudflare Radar como referencia externa. Se hacen cambios controlados de contenido estilo GEO [60] y se miden citas reales, no estimadas.
5. **La economía del enlace saliente.** X cobra USD 0.20 por publicar un post con URL contra USD 0.015 sin URL [31]. Junto con el crawl-to-refer de Cloudflare [24], eso permite documentar con precios y datos que **las plataformas gravan la distribución hacia afuera**. Es un ángulo narrativo potente y casi sin explotar.
6. **llms.txt y prompt injection como superficie de manipulación.** CC ya encontró inyecciones en llms.txt [4]. Medir su evolución en los crawls de 2026 y probar si algún LLM con búsqueda las obedece conecta SEO, IA y seguridad (envenenamiento de RAG). Hay que hacerlo como medición, sin construir ataques.
7. **HN como sustituto abierto de Reddit.** La API no tiene límite. Se mide cuántas de las fuentes que citan los LLM sobre temas técnicos y de founders salen de HN, y si las "conversaciones" tienen señales de coordinación (cib-mango-tree).

---

## Huecos y preguntas abiertas

- **No hay API confirmada para los datos de IA de Bing ni de Search Console** [39][43]. Medir más allá del sitio propio sigue necesitando scraping de interfaces, que tiene riesgo legal y de términos de uso.
- **Los detectores comerciales no se comparan en el mismo terreno.** Pangram y Originality no están en RAID; los números de RAID son autoenviados y con generadores viejos [33]. Falta un benchmark independiente con texto web de 2026, mixto humano + IA y editado para SEO. Construirlo es en sí un aporte.
- **Sesgo de cobertura de CC.** Prioriza por harmonic centrality [12], respeta robots.txt y muchos medios bloquean a CCBot [6][7]. Medir el "internet muerto" con CC puede **subestimar o sobrestimar** la cola larga. ¿Cómo se corrige? Una opción es muestrear contra el CDX de Wayback o contra los dominios que aparecen en las SERP.
- **Control negativo temporal.** Las páginas de crawls de 2019–2021 son "humanas" por construcción, salvo spinners y plantillas viejas. Son un control natural que casi nadie usa para calibrar falsos positivos de los detectores por nicho.
- **Reddit.** No sé si la fecha de cierre de octubre 2026 / marzo 2027 es real (SIN VERIFICAR). Tampoco si un proyecto académico del ITAM obtendría aprobación a tiempo.
- **Continuidad de proveedores.** GPTZero pasa a Superhuman [55], el litigio de SerpApi no está cerrado [47] y Reddit demanda a scrapers. Hay que diseñar el pipeline con proveedores intercambiables, por ejemplo con la ruta de treg.
- **Precios no verificados:** Ahrefs (Enterprise), Semrush (units), Moz directo, Similarweb, Sonar Pro y Deep Research de Perplexity, y la ambigüedad de USD 10 contra 25 en OpenAI [49]. Los SERP históricos de treg a USD 0.00012 parecen un error de catálogo.
- **Licencia de los embeddings de CC** ("other" en Hugging Face) y de CrediBench: hay que confirmarlas antes de publicar resultados derivados.
- **Bluesky/Jetstream y Google Trends API** quedaron sin investigar por el límite de búsquedas. Son candidatos a datos sociales y de demanda abiertos.
- **Alineación temporal.** El grafo de CC es trimestral, las SERP diarias y las respuestas de LLM no deterministas. ¿Cuántas repeticiones por prompt se necesitan para estimar una "tasa de cita" estable? No encontré un estándar.
- **Pregunta de fondo para la síntesis:** si el contenido IA se concentra en la periferia del grafo [11] y los LLM citan sobre todo fuentes centrales, ¿el internet muerto es *irrelevante para la atención*? ¿O la periferia sintética llega a la atención por otra vía, como AI Overviews, Reddit o redes sociales? Ningún dato publicado que encontré responde esto directamente.

---

## Fuentes

1. Common Crawl, "November 2026 Crawl Archive Now Available" (CC-MAIN-2026-47). https://commoncrawl.org/blog/november-2026-crawl-archive-now-available. 2026-11-23.
2. Common Crawl, "Host- and Domain-Level Web Graphs May, June, and July 2026". https://commoncrawl.org/blog/host--and-domain-level-web-graphs-may-june-and-july-2026. 2026-07-28.
3. Common Crawl (M. Ostendorff), "Web Graph Embeddings: An Experimental Dataset Release". https://commoncrawl.org/blog/web-graph-embeddings-an-experimental-dataset-release. 2026-09-07. Dataset: https://huggingface.co/datasets/commoncrawl/web-graph-embeddings.
4. Common Crawl, "A Content Analysis of llms.txt Files from the July 2026 Crawl Archive". https://commoncrawl.org/blog/a-content-analysis-of-llms-txt-files-from-the-july-2026-crawl-archive. 2026-08-31.
5. Common Crawl, "Web Graph Statistics Gets a Proper Upgrade". https://commoncrawl.org/blog/web-graph-statistics-gets-a-proper-upgrade. 2026-03-06.
6. Common Crawl, "Common Crawl Foundation Opt-Out Registry". https://commoncrawl.org/blog/common-crawl-foundation-opt-out-registry. 2025-09-17.
7. News/Media Alliance, carta a Common Crawl. https://www.newsmediaalliance.org/wp-content/uploads/2026/04/Letter-to-Common-Crawl-4.29.2026.pdf. 2026-04-29.
8. Common Crawl, Terms of Use. https://commoncrawl.org/terms-of-use. Última actualización 2024-03-07.
9. Common Crawl Index Server. https://index.commoncrawl.org/. Consultado 2026-11-25.
10. Common Crawl, índice del blog (crawls oct y nov 2026, grafo ago–oct 2026, CC-Downloader, Hugging Face). https://commoncrawl.org/blog. Consultado 2026-11-25.
11. Visokay, A. et al., "The uneven rise of AI-generated web content", arXiv:2610.36631. https://arxiv.org/abs/2610.36631. 2026-10-27.
12. Ostendorff, M., "Host-Aware Web Crawling for LLM Pretraining Data", arXiv:2610.13321. https://arxiv.org/abs/2610.13321. 2026-10-09.
13. Kondrup, E. et al., "CrediBench: Building Web-Scale Network Datasets for Information Integrity", arXiv:2509.23340 (KDD 2026). https://arxiv.org/abs/2509.23340. 2025-09-27 (v4 2026-06-18).
14. HTTP Archive, "New Release: httparchive.crawl Dataset". https://discuss.httparchive.org/t/new-release-httparchive-crawl-dataset/2814. 2024-11.
15. Chrome for Developers, "Using the CrUX BigQuery dataset". https://developer.chrome.com/docs/crux/guides/bigquery. Consultado 2026-11-25.
16. Chrome for Developers, "CrUX API". https://developer.chrome.com/docs/crux/api. Consultado 2026-11-25.
17. Chrome for Developers, "CrUX rank magnitude". https://developer.chrome.com/blog/crux-rank-magnitude. 2021 (actualizado en 2022).
18. Internet Archive (M. Graham), "An update on Wayback Machine access". https://blog.archive.org/2026/09/15/an-update-on-wayback-machine-access/. 2026-09-15.
19. EDGI, `wayback` release history v0.5.1. https://wayback.readthedocs.io/en/v0.5.1/release-history.html. 2026.
20. Tranco, Methodology. https://tranco-list.eu/methodology. Consultado 2026-11-25. Le Pochat et al., NDSS 2019: https://arxiv.org/abs/1806.01156.
21. Open PageRank (Keywords Everywhere), Pricing. https://keywordseverywhere.com/openpagerank/pricing. Consultado 2026-11-25.
22. Cloudflare Radar, documentación. https://developers.cloudflare.com/radar/. Consultado 2026-11-25.
23. Cloudflare, "The 2025 Cloudflare Radar Year in Review". https://blog.cloudflare.com/radar-2025-year-in-review/. 2025-12. Leído vía resumen secundario.
24. Cloudflare, "The crawl before the fall… of referrals". https://blog.cloudflare.com/ai-search-crawl-refer-ratio-on-radar. 2025.
25. GDELT, "GDELT DOC 2.0 API Debuts". https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/. 2017. Estado de 2026 vía guía secundaria (CASRAI).
26. Wikimedia Foundation, "How crawlers impact the operations of the Wikimedia projects". https://diff.wikimedia.org/2025/04/01/how-crawlers-impact-the-operations-of-the-wikimedia-projects/. 2025-04-01.
27. Hacker News API (README). https://github.com/HackerNews/API. Consultado 2026-11-25.
28. Reddit, "Introducing the Responsible Builder Policy" (r/redditdev). https://www.reddit.com/r/redditdev/comments/1oug31u/. 2025-11-11. Política: https://support.reddithelp.com/hc/en-us/articles/42728983564564.
29. TechCrunch, "Reddit locks down its public data in new content policy". https://techcrunch.com/2024/05/09/reddit-locks-down-its-public-data-in-new-content-policy-says-use-now-requires-a-contract. 2024-05-09.
30. Arctic Shift. https://github.com/ArthurHeitmann/arctic_shift. Consultado 2026-11-25.
31. X Developer Platform, Pricing. https://docs.x.com/x-api/getting-started/pricing. Consultado 2026-11-25 (sin fecha en la página). Contexto: TechCrunch, 2025-10-21, https://techcrunch.com/2025/10/21/x-is-testing-a-pay-per-use-pricing-model-for-its-api.
32. Penedo et al., "The FineWeb Datasets", arXiv:2406.17557 (2024-06-25), https://arxiv.org/abs/2406.17557. "FineWeb2", arXiv:2506.20920 (2025-06-26), https://arxiv.org/abs/2506.20920.
33. Dugan et al., "RAID", arXiv:2405.07940 (ACL 2024, 2024-05-13), https://arxiv.org/abs/2405.07940. Repo y resultados del leaderboard (`leaderboard/submissions/*/results.json`): https://github.com/liamdugan/raid, consultado 2026-11-25.
34. "GenAI Content Detection Task 3" (RAID shared task, COLING 2025), arXiv:2501.08913. https://arxiv.org/abs/2501.08913. 2025-01-15.
35. Guo et al., HC3, arXiv:2301.07597 (2023-01-18), https://arxiv.org/abs/2301.07597. Wang et al., M4, arXiv:2305.14902 (2023-05-24), https://arxiv.org/abs/2305.14902. Li et al., MAGE, arXiv:2305.13242 (2023-05-22), https://arxiv.org/abs/2305.13242.
36. WETBench, arXiv:2507.03373, https://arxiv.org/abs/2507.03373 (2025). DetectRL-X (ACL 2026), https://aclanthology.org/2026.acl-long.1773/. LLMTrace, arXiv:2509.21269, https://arxiv.org/abs/2509.21269 (2025).
37. Feng et al., TwiBot-22, arXiv:2206.04564, https://arxiv.org/abs/2206.04564 (2022). BotSim (AAAI 2025), https://ojs.aaai.org/index.php/AAAI/article/view/33575 (2025-04-11).
38. Google, Search Console API usage limits. https://developers.google.com/webmaster-tools/limits. Consultado 2026-11-25.
39. Google Search Central, "Introducing Search Generative AI performance reports in Search Console". https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports. 2026-06-03 (nota de despliegue al 2026-08-31).
40. Search Engine Roundtable, "Google Search Analytics API Adds Branded Queries, Multimodal & Country/Devices Filters". https://seroundtable.com/google-search-analytics-api-addition-42544.html. 2026-11-16.
41. Bing Webmaster Blog, "Introducing AI Performance in Bing Webmaster Tools Public Preview". https://blogs.bing.com/webmaster/February-2026/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview. 2026-02-10.
42. Bing Search Blog, "New AI Visibility Insights in Bing Webmaster Tools". https://blogs.bing.com/search/June-2026/New-AI-Visibility-Insights-in-Bing-Webmaster-Tools-Intents-Topics-Citation-Share-Compare. 2026-06.
43. Search Engine Roundtable, "Bing Webmaster Tools AI Performance Report Beta". https://www.seroundtable.com/bing-webmaster-tools-ai-performance-report-40829.html. 2026-02.
44. DataForSEO: Pricing https://dataforseo.com/pricing; AI Optimization API https://dataforseo.com/apis/ai-optimization-api; Backlinks API https://dataforseo.com/apis/backlinks-api. Consultado 2026-11-25.
45. Serper. https://serper.dev/. Consultado 2026-11-25.
46. SerpApi, Pricing. https://serpapi.com/pricing. Consultado 2026-11-25.
47. SerpApi, "Google v. SerpApi: the court granted our motion to dismiss", https://serpapi.com/blog/google-v-serpapi-the-court-granted-our-motion-to-dismiss/ (2026-07). Search Engine Roundtable, "Google Loses Another Round…", https://seroundtable.com/google-loses-again-against-serpapi-42508.html (2026-11). SEJ, https://www.searchenginejournal.com/court-dismisses-googles-dmca-claims-against-serpapi/.
48. Anthropic, "Web search tool". https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool. Consultado 2026-11-25.
49. OpenAI, API Pricing (Built-in tools). https://developers.openai.com/api/docs/pricing. Consultado 2026-11-25.
50. Google AI for Developers, Gemini API pricing. https://ai.google.dev/gemini-api/docs/pricing. Consultado 2026-11-25 (vía fragmentos del buscador; verificar).
51. Perplexity: Pricing https://docs.perplexity.ai/getting-started/pricing; Agent API models https://docs.perplexity.ai/docs/agent-api/models. Consultado 2026-11-25.
52. Pangram, Pricing. https://www.pangram.com/pricing. Consultado 2026-11-25.
53. Originality.ai, Pricing. https://originality.ai/pricing. Consultado 2026-11-25.
54. Phrasly, "GPTZero API vs Phrasly API" (fuente secundaria de un competidor). https://phrasly.ai/blog/gptzero-api. 2026-11.
55. Superhuman, "Superhuman to Acquire GPTZero". https://blog.superhuman.com/superhuman-to-acquire-gptzero/. 2026-06-23. BusinessWire: https://www.businesswire.com/news/home/20260623083788/en/.
56. Jabarian, B. e Imas, A., "Artificial Writing and Automated Detection", NBER Working Paper 34223. https://www.nber.org/papers/w34223. 2025-09. Resumen: Chicago Booth Review, https://www.chicagobooth.edu/review/2025/december/do-ai-detectors-work-well-enough-trust (2025-12).
57. Fast Company, "Pangram is here to call out your AI slop habit". https://fastcompany.com/91598497/pangram-is-here-to-call-out-your-ai-slop-habit. 2026.
58. Semrush, Knowledge Base: API. https://www.semrush.com/kb/5-api. Consultado 2026-11-25.
59. Ahrefs API docs. https://docs.ahrefs.com/. Consultado 2026-11-25.
60. Aggarwal et al., "GEO: Generative Engine Optimization", arXiv:2311.09735 (KDD 2024). https://arxiv.org/abs/2311.09735. 2023-11-16.
61. Longpre et al., "Consent in Crisis: The Rapid Decline of the AI Data Commons", arXiv:2407.14933. https://arxiv.org/abs/2407.14933. 2024-07-20. Útil para medir la evolución de robots.txt.
62. treg MCP, `catalog_search` y `catalog_get` (SERP, AI Overview y AI Mode, menciones en LLM, backlinks, Moz, Reddit, X, tráfico; consultas de "detect AI-generated text", "ahrefs" y "similarweb" sin resultados). Consultado 2026-11-25. Precios de catálogo; no se hicieron llamadas.
63. GitHub REST API (`gh api repos/...`, `gh search repos`) y Hugging Face Hub API (`/api/datasets`): estrellas, último push, licencias y descargas. Consultado 2026-11-25.

---

## Verificación independiente

Verificador independiente, 2026-11-25. Abrí cada fuente citada (WebFetch), leí los `results.json` del leaderboard de RAID con la API de GitHub y la API de Hugging Face, y busqué una segunda fuente. Límite: el presupuesto de búsquedas web se agotó a mitad de la revisión. reddit.com y support.reddithelp.com devolvieron 403, y el PDF de NBER no se pudo extraer como texto.

| # | Afirmación | Veredicto | Detalle | Fuente |
|---|---|---|---|---|
| 1 | CC-MAIN-2026-47: 2.20 mil millones de páginas (382.14 TiB), 41.2 M de hosts, 767.9 M de URLs nuevas | **Confirmado** | Todas las cifras coinciden: publicado el 23 nov 2026 y recolectado del 6 al 19 nov, con 34.2 M de dominios registrados. Los tamaños comprimidos (WARC 87.78, WAT 14.26, WET 6.03, robots 0.14, no-200 2.75, CDX 0.23 y columnar 0.21 TiB) y el cambio de truncado de 1 a 5 MiB desde CC-MAIN-2025-13 también coinciden. | https://commoncrawl.org/blog/november-2026-crawl-archive-now-available |
| 2 | Grafo de hosts may–jul 2026: 240.4 M de nodos, 3.7 mil millones de aristas, con ranks de HC y PageRank | **Confirmado** | Coinciden el 74.05 % de nodos *dangling*, el SCC de 36.1 M, el grafo de dominios de 118.0 M nodos y 2.8 mil millones de aristas, y los archivos de rank de 4.5 y 2.2 GiB con HC y PR. Se publicó el 28 jul 2026. Autores: Nagel, Foppiano y Vaughan. | https://commoncrawl.org/blog/host--and-domain-level-web-graphs-may-june-and-july-2026 |
| 3 | Embeddings de 128 dimensiones para 52.9 M de hosts, aprendidos solo de hiperenlaces | **Confirmado** | Son el 19 % de 279.4 M de hosts, los que tienen al menos 8 enlaces, y cubren el 97.3 % de los enlaces. No usan texto, metadatos ni nombres de host. Se entrenaron sobre el grafo de nov 2025 a ene 2026 con cuGraph. Autor: M. Ostendorff, 7 sep 2026. El blog no declara licencia; la API de HF da `license:other`. Es un release "experimental" y no usa el grafo más reciente. | Blog de CC + https://huggingface.co/api/datasets/commoncrawl/web-graph-embeddings |
| 4 | El texto IA es más común y crece más rápido en las páginas menos centrales, y el nivel más central es el que menos tiene (Visokay et al.) | **Confirmado** | El abstract dice: "the most central tier emerging as the least likely to contain AI-generated text". Midieron más de 5 M de páginas con varios detectores, que el abstract no nombra, y un modelo bayesiano jerárquico. Hay más IA en inglés y menos en .gov/.edu. Son 13 autores (Visokay … McCormick) y el envío es del 27 oct 2026. Es un preprint sin revisión por pares y solo leí el abstract. | https://arxiv.org/abs/2610.36631 |
| 5 | Los bots generan al menos el 65 % del tráfico más costoso de Wikimedia y solo el 35 % de las páginas vistas | **Confirmado** | Texto literal: "at least 65% of this resource-consuming traffic… is coming from bots" y "pageviews from bots are about 35%". El tráfico "costoso" son las solicitudes que llegan al datacenter central, sin caché. Autores: Mueller, Danis y Lavagetto. El dato es de abr 2025. El seguimiento del 26 mar 2026 no actualiza el 65/35 e informa que bloquean o limitan ~30 % de las solicitudes automatizadas, ~1.5 mil millones al día. | https://diff.wikimedia.org/2025/04/01/how-crawlers-impact-the-operations-of-the-wikimedia-projects/ ; https://diff.wikimedia.org/2026/03/26/quo-vadis-crawlers-progress-and-whats-next-on-safeguarding-our-infrastructure/ |
| 6 | X: USD 0.20 por post con URL contra 0.015 por post normal, USD 0.005 por post leído y tope de 3 M de lecturas al mes | **Confirmado** | "Post: Create (with URL) $0.200 per request"; "Post: Create $0.015"; "Posts: Read $0.005 per resource"; "capped at 3 million Post reads per monthly billing cycle". La página advierte que los precios pueden cambiar y remite a la Developer Console. No verifiqué que el modelo "saliera de beta en feb 2026". | https://docs.x.com/x-api/getting-started/pricing |
| 7 | Reddit exige aprobación previa para todo acceso nuevo a la API (Responsible Builder Policy) | **Corregido (desactualizado)** | La política del 11 nov 2025 se confirma con resultados de búsqueda: cerró el acceso de autoservicio y todo acceso nuevo requiere aprobación; el acceso existente no cambia y los investigadores abren un ticket. No pude abrir reddit.com por el 403. **Pero ya no es el estado actual:** TechCrunch (S. Perez, 30 sep 2026) informa que Reddit **cierra el acceso público a la API en marzo de 2027**, quita el RSS el 13 nov 2026 y pide que las apps aprobadas se registren antes del 12 ene 2027. El reporte marca la fecha de marzo de 2027 como "SIN VERIFICAR, solo vendedores", y eso es incorrecto. La fecha del 31 oct 2026 no aparece en TechCrunch. | https://techcrunch.com/2026/09/30/reddit-is-killing-rss-feeds-ending-public-api-access-because-of-ai-bots/ |
| 8 | Search Console: reportes de impresiones en IA generativa (AI Overviews, AI Mode y Discover), desplegados a todos los sitios el 31 ago 2026, sin mención de API | **Confirmado** | El post es del 3 jun 2026 y solo mide impresiones. Nota añadida: "As of August 31, 2026, we've rolled out these insights to all websites worldwide". No menciona clics ni API. Ojo: el ángulo 4 del reporte habla de "reportes de IA generativa y API", lo que contradice esto. | https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports |
| 9 | Bing AI Performance: citas en Copilot y en resúmenes de IA de Bing, con ~3 meses de historia y sin API en feb 2026 | **Corregido (atribución)** | El blog oficial del 10 feb 2026 confirma Copilot, los resúmenes de IA de Bing y "select partner integrations", con Total Citations, Average Cited Pages y grounding queries. **No dice "3 meses":** eso sale de SER sobre la beta (28 ene 2026: "up to about 3 months back"). Lo de "sin API" viene de Fabrice Canel en SER del **11 feb 2026** (art. 40911): "the data is not yet available via the API… on our backlog". La ref. [43] del reporte (40829) no contiene esa frase y su fecha es 28 ene, no feb. No encontré una API posterior. | https://blogs.bing.com/webmaster/February-2026/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview ; https://www.seroundtable.com/bing-webmaster-tools-ai-performance-report-40911.html ; https://www.seroundtable.com/bing-webmaster-tools-ai-performance-report-40829.html |
| 10 | RAID: GPTZero 97.2 % con FPR 5 % (92.9 % con 1 %); Pangram y Originality sin envío | **Confirmado** | En `results.json` de GPTZero: all@0.05 = 0.9724, all@0.01 = 0.9293 y sin ataques@0.05 = 0.9837. `date_released` = 2025-10-07; se fusionó el 2025-10-10. Ninguno de los 66 envíos (último merge: 16 nov 2026) es de Pangram ni de Originality. También coinciden Winston, QuillBot, Grammarly, Desklib y Binoculars. **Matiz:** la "exactitud" de RAID es la tasa de detección de texto IA con un umbral calibrado a FPR fija sobre texto humano. No es la exactitud global. | https://github.com/liamdugan/raid/tree/main/leaderboard/submissions |
| 11 | Pangram con FPR casi 0; FNR de Originality de 10 a 40 %; todos fallan con menos de 50 palabras (Jabarian e Imas) | **Corregido** | El FPR casi 0 de Pangram se confirma. Pero el abstract de NBER w34223 dice que Pangram mantiene FNR y FPR casi nulos incluso en "ultra-short passages, 'stubs' (≤ 50 words)", así que **"todos fallan" contradice el paper en el caso de Pangram**. El resumen de Chicago Booth Review (M. Robinson, 2 dic 2025) dice que los tres comerciales "lost accuracy on passages under 50 words": pierden exactitud, no fallan. El FNR de Originality de 10 a 40 % ("depending on the model") sale de ese resumen; no pude cotejarlo con las tablas del PDF. Es un working paper sin revisión por pares. | https://www.nber.org/papers/w34223 ; https://www.chicagobooth.edu/review/2025/december/do-ai-detectors-work-well-enough-trust |
| 12 | Un tribunal federal (N.D. Cal.) desechó los reclamos DMCA de Google contra SerpApi el 20 jul 2026, y en nov 2026 también la demanda enmendada | **Confirmado, con matices** | El 20 jul 2026 la jueza Yvonne Gonzalez Rogers (N.D. Cal.) desechó los dos reclamos §1201. Los que tocan resultados sin contenido protegido quedaron **sin** permiso para enmendar; los de contenido licenciado (imágenes de Knowledge Panel) quedaron **con** permiso. El 9 nov 2026 desestimó la demanda enmendada, **otra vez con permiso para enmendar en 21 días (~30 nov 2026)**; si Google no enmienda, el caso se desecha con prejuicio. El caso no está cerrado y puede cambiar justo antes de la presentación. SER 42508 (B. Schwartz, 10 nov 2026) no nombra jueza ni tribunal; esos datos vienen de SerpApi y SEJ. La jueza también rechazó el argumento de SerpApi sobre legitimación (*standing*). | https://seroundtable.com/google-loses-again-against-serpapi-42508.html ; https://serpapi.com/blog/court-dismisses-googles-amended-complaint-against-serpapi/ ; https://www.searchenginejournal.com/court-dismisses-googles-dmca-claims-against-serpapi/ |

### Problemas generales

1. **"En corto" exagera el desempeño de los comerciales en RAID.** Dice que "los comerciales que enviaron resultados pasan del 97 %", y es falso. SuperAnnotate AI Detector saca 64.9 %, AIDetector.review 81.1 %, Desklib 83.8 % (v1.01: 91.2 %), aicheck v5r 96.5 % e It's AI 97.0 %. La tabla del reporte toma 6 de 66 envíos, y varios detectores ajustados al set de RAID pasan del 99 %, lo que refuerza la advertencia sobre sobreajuste.
2. **Cloudflare:** el "~80 % del rastreo de IA para entrenamiento" no aparece en el Year in Review 2025, que solo dice "overwhelming majority… as much as 7–8x search crawling and 32x user action crawling at peak". Las cifras de 4.2 % (bots de IA) y 4.5 % (Googlebot) sí se confirman.
3. **Reddit (sección 1.6, tabla maestra y Huecos):** hay que actualizar con el anuncio de TechCrunch del 30 sep 2026: la API pública cierra en mar 2027, el RSS terminó el 13 nov 2026 y el registro vence el 12 ene 2027. No lo dicen "solo vendedores".
4. **Tabla maestra, SerpApi:** el "USD 15 a 25 por mil" no coincide con la página de precios, que va de USD 25 por mil (Starter, 1k) a ~USD 1.96 por mil (Cloud 54M, USD 106,050).
5. **CrUX/BigQuery "USD 5 por TB":** es lo que dice la guía de CrUX, pero según conocimiento previo la tarifa on-demand vigente de BigQuery es USD 6.25 por TiB. La página de precios no cargó, así que hay que verificarlo antes de presupuestar.
6. **Contradicción interna:** el ángulo 4 propone usar Search Console con "reportes de IA generativa y API", pero Google no ofrece API para esos reportes, como dicen la afirmación 8 y los Huecos.
7. **Cita incorrecta en [43]:** el artículo de SER que respalda "sin API" es el 40911 (11 feb 2026), no el 40829 (28 ene 2026).
8. **Litigio de SerpApi:** el plazo de Google para enmendar vence ~30 nov 2026. Hay que revisar el expediente (N.D. Cal. 4:25-cv-10826-YGR) justo antes de presentar. La frase "SearchGuard no protege material con copyright" simplifica de más el razonamiento de la jueza.
9. **Preprints:** Visokay et al. y Ostendorff (2610.13321) son preprints de arXiv sin revisión por pares. Ostendorff trabaja en Common Crawl (también firma el blog de los embeddings), así que el sesgo de cobertura que describe lo reporta la propia CC. Su conclusión ("limited gains over random ordering") sí se confirma en el abstract.
10. **Fuentes débiles que conviene sustituir:** el precio de GPTZero viene de un competidor (Phrasly). El precio de Gemini se tomó de fragmentos del buscador. Que el modelo de X "saliera de beta en feb 2026" es secundario. Cloudflare se leyó vía resumen y el estado de GDELT vía una guía secundaria. Los números por detector de NBER vienen del resumen de Chicago Booth y no del paper.
11. **Datos con fecha:** el 65/35 de Wikimedia es de abr 2025 (hay un seguimiento de 2026 con otras métricas). Los embeddings de CC usan el grafo de nov 2025 a ene 2026. El envío de GPTZero a RAID es de oct 2025, anterior a su compra por Superhuman, que el 23 jun 2026 era solo un acuerdo anunciado ("agreed to acquire"), sin cierre confirmado en el blog.
12. **Huecos que el propio reporte reconoce y siguen abiertos:** precios de Ahrefs, Semrush, Moz y Similarweb, Bluesky/Jetstream y Google Trends API. Tampoco se verificaron aquí las cláusulas de los ToU de CC (indemnización, tope de USD 100) ni la cifra de HTTP Archive de 9 TB a 90 GB.
