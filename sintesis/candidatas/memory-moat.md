# Memory Moat: auditoría de memoria paramétrica de marcas y su curva dosis-respuesta

> Mide en ~3,000 lanzamientos de Show HN y 5 modelos qué productos recuerdan los LLM sin buscar, con psicometría corregida por adivinación, y estima cuánta huella web hace falta para entrar en esa memoria, usando las fechas de corte como experimento natural.

Origen: distribucion

## Ficha de la idea

### Problema y usuario

Usuario: founder en etapa temprana y quien lleve su marca. Problema: antes de la recuperación hay una compuerta que nadie le mide. Chen y Koudas (2026) muestran que ChatGPT mete en sus búsquedas las marcas que ya conoce y que el nombre de marca reordena productos con hechos idénticos; el frente D documenta el sesgo de marca grande y Kumar P. una escalera de visibilidad de 73 % / 44 % / 11 % según tamaño de marca (dato de proveedor). Las herramientas de visibilidad miden respuestas con búsqueda activa y mezclan memoria con recuperación. El founder no sabe si su marca existe para cada modelo, qué señales predicen entrar a la memoria de la siguiente generación, ni si le conviene invertir en ser recordado o en ser recuperable.
El sistema entrega una auditoría por marca (recuerdo por modelo con intervalo, percentil contra su cohorte de lanzamiento) y la brecha de huella frente a pares que sí son recordados. Sin la narrativa es un instrumento psicométrico para LLM más un pipeline de enriquecimiento sobre datos abiertos.

### Pregunta o hipotesis central

¿Qué huella web previa a la fecha de corte predice que un modelo recuerde un producto?
H1: con señales abiertas (puntos y comentarios en HN, rank de centralidad de dominio en Common Crawl, bucket de popularidad CrUX, existencia en Wikipedia, antigüedad) se predice el reconocimiento con AUC de 0.80 o más fuera de muestra.
H2: la relación es una curva en S con umbral: llegar a la portada de HN no basta si esa atención no se convierte en centralidad de enlaces.
H3 (placebo): los productos lanzados después del corte de un modelo se reconocen al nivel de azar (25 %), lo que valida el instrumento y estima la fecha de corte efectiva de cada modelo.
H4 (extensión): la memoria predice la recomendación con búsqueda activa aun controlando por recuperación.

### Fuentes de datos

- Hacker News: API oficial de Firebase (sin límite de tasa) y, para el histórico masivo, el dataset público de HN en BigQuery o la API de búsqueda de Algolia (ambos fuera de los reportes; por verificar). Historias 'Show HN' de 2019 a 2026: título, URL, fecha, puntos y comentarios. Muestra estratificada de ~3,000 por año x nivel de puntos, incluidos los lanzamientos sin tracción.
- Página de aterrizaje de cada producto (httpx + trafilatura): descripción de verdad de terreno y comprobación de que el sitio sigue vivo.
- Ranks de dominio de Common Crawl (harmonic centrality y PageRank; 2.2 GiB por versión trimestral), dos versiones para tener la huella en fechas distintas; se cruzan con DuckDB.
- CrUX API (gratis, 150 consultas por minuto): bucket de popularidad real; Open PageRank (30,000 dominios gratis al mes); API de Wikipedia y Wikidata (¿existe la entidad?).
- APIs de LLM a libro cerrado (sin herramientas): 5 modelos de 3 proveedores y al menos dos generaciones de una misma familia. En la familia Claude, por ejemplo, claude-opus-5-5 y un modelo anterior que siga servido (claude-opus-4-6 o claude-haiku-4-5); la lista final se arma el día 1 con los modelos disponibles y sus fechas de corte. Endpoints por lotes donde existan (Message Batches de Anthropic: 50 % de descuento).
- Controles: 300 nombres de producto inventados con dominios inexistentes. Son controles experimentales necesarios (miden adivinación y fuga); se declaran como tales y no entran a ningún resultado como dato.

### Arquitectura

Docker Compose: postgres, redis, api, worker y web.
1) ingest-hn (asyncio, 100 conexiones) llena la tabla launches.
2) enrich (workers sobre cola Redis): descarga la página, cruza los ranks de Common Crawl (bash: curl | zcat a parquet, luego DuckDB), CrUX y Wikipedia.
3) probe-builder genera los reactivos de opción múltiple con distractores difíciles (vecinos por embeddings locales).
4) prober (asyncio, limitador por proveedor, lotes, caché en Redis por hash de modelo + reactivo) guarda cada respuesta cruda.
5) psychometrics ajusta el modelo de respuesta al ítem y corre el bootstrap con multiprocessing.
6) api + web: curvas de población, cortes efectivos y el endpoint de auditoría, que sondea una marca nueva en vivo.

### Algoritmo central

Lo difícil es el instrumento: los modelos describen con seguridad productos que no conocen, los nombres delatan la función ('pdf-to-excel') y la respuesta depende del orden de las opciones.
1) Sonda de opción forzada con 4 alternativas: '¿cuál de estas descripciones corresponde a <nombre> (<dominio>)?', con 3 distractores de la misma categoría elegidos por similitud de embeddings (0.5-0.8) y 3 permutaciones del orden; acierto = correcto en al menos 2 de 3. El azar es 25 % por construcción.
2) Control de fuga: los señuelos (nombre inventado + descripción real ajena) estiman cuánto se adivina solo por el nombre; los reactivos con fuga se excluyen o se modelan con un rasgo de 'descriptividad del nombre'.
3) Teoría de respuesta al ítem 3PL con regresión latente: P(acierto del modelo m en la marca b) = c + (1-c)·σ(a_m(θ_b - d_m)), con θ_b = β·x_b(t_m) + u_b, donde x_b(t_m) es la huella en la fecha de corte de m. Como la misma marca se evalúa en modelos con cortes distintos, hay variación dentro de la marca que reduce la confusión por rasgos fijos del producto. Ajuste bayesiano variacional (NumPyro) con respaldo en un GLMM.
4) Placebo de corte: recuerdo contra mes de lanzamiento por modelo, con detección de punto de cambio; después del corte debe caer a 25 %.
5) Dosis-respuesta: dependencia parcial de P(recuerdo) contra centralidad y puntos de HN, con el umbral del 50 % e intervalo.
6) Auditoría: θ estimado de una marca nueva, percentil en su cohorte y los k vecinos 'recordados' más parecidos para listar la brecha de huella.

### Que es nuevo

Combinación nueva, novedad alta y costo bajo. Ningún reporte menciona un paper, producto o repo equivalente y no aparece en las listas de 'Ángulos de proyecto'. Cruza E (HN, grafo de Common Crawl, CrUX), G (memoria de marca) y C/D (sesgo de marca grande, 'presencia en la memoria de la IA').
Trabajos más cercanos: Chen y Koudas 2026 (la memoria de marcas del modelo reordena rankings; experimentos controlados de nombre); Kumar P. 2026 (escalera 73/44/11 por tamaño de marca; proveedor); Chen M. et al. 2025 (big brand bias); Algaba et al. 2024 (efecto Mateo en citas); Souly et al. 2025 (un número casi constante de ~250 documentos basta para implantar una conducta, lo que sugiere umbrales de exposición); el hueco 'auditoría entidad <-> LLM' del frente D; la pregunta abierta 6 del frente G (memoria contra recuperación, con marcas ficticias en sandbox); y el ángulo 7 del frente E (HN como fuente abierta, pero para citas).
Qué agrega: la primera medición a escala de población, con marcas reales y psicometría corregida por adivinación y fuga, de qué productos están en la memoria paramétrica; una curva dosis-respuesta contra señales abiertas de huella web; el uso de las fechas de corte entre generaciones como experimento natural; y una herramienta pública de auditoría.

### Demo en vivo

1) En vivo: el público nombra cualquier producto o startup (conviene arrancar con Twitch, por Justin Kan, y seguir con un Show HN de 2026). El sistema sondea 5 modelos x 3 permutaciones en paralelo a libro cerrado (5-8 s, centavos) y pinta la matriz 'quién lo recuerda', su posición en la curva dosis-respuesta y el recuerdo predicho por su huella contra el observado.
2) En vivo: se sondea una marca inventada con pregunta abierta (algún modelo puede describirla con aplomo) y luego con el instrumento de opción forzada, que la deja en azar; así se ve por qué importa medir bien.
3) Precalculado: curvas de población, fecha de corte efectiva por modelo, peso de cada señal y umbral del 50 %.
4) Auditoría completa de un producto real en etapa temprana, con su brecha de huella.

### Mvp 2 semanas

Alcance: ~3,000 lanzamientos, 5 modelos, 3 permutaciones (≈45,000 sondas) más 300 señuelos (≈4,500 sondas); rasgos: puntos y comentarios de HN, rank de dominio de Common Crawl en 2 versiones, bucket CrUX, bandera de Wikipedia y antigüedad.
Semana 1: ingesta y enriquecimiento (días 1-3); constructor de sondas y piloto de 200 reactivos con revisión manual de 100 (días 4-5; criterio de muerte: si los señuelos superan 35 % de acierto hay fuga y se rediseñan los distractores); sondeo completo por lotes (días 6-7).
Semana 2: ajuste del modelo, placebo de corte, dosis-respuesta, endpoint de auditoría, web, Compose, snapshot y README.
Se recorta: H4 (memoria -> recomendación con búsqueda), recuerdo libre calificado por juez, rasgos de GitHub y Tranco, más versiones del grafo, poblaciones fuera de HN y otros idiomas.

### Extensiones

H4: ligar memoria con recomendación real (encaja con la descomposición memoria/recuperación de Quitafuentes). Seguimiento de cada modelo nuevo ('quién entró a la memoria en esta generación') y modelo de supervivencia del tiempo hasta ser recordado. Poblaciones de YC, Product Hunt y marcas de consumo. Diseño cuasi-experimental con la suerte de llegar o no a la portada de HN, para estimar el efecto causal de un golpe de atención. Versión multilingüe.

### Metricas de exito

Instrumento: señuelos en 25 % ± 5; lanzamientos posteriores al corte en azar; acuerdo entre permutaciones de 0.85 o más; un conjunto de control de 50 marcas famosas reconocido en 95 % o más.
Modelo: AUC de 0.80 o más fuera de muestra (validación cruzada por marca), error de calibración esperado de 0.05 o menos, umbral del 50 % con intervalo.
Ingeniería: ~50,000 sondas por menos de USD 100 y menos de 3 h de reloj, auditoría en vivo en menos de 10 s, menos de 1 % de respuestas no parseables.

### Riesgos

- Fuga por nombre o por descripción genérica, que infla el recuerdo; se controla con señuelos, distractores difíciles y el rasgo de descriptividad.
- Es predictivo, no causal: el éxito del producto causa a la vez huella y memoria. Se dice explícitamente; la variación entre generaciones y la extensión con la portada de HN lo atenúan.
- Fechas de corte no declaradas o difusas y modelos antiguos retirados de la API; se usan los disponibles y el corte efectivo se estima como resultado.
- Es más diagnóstico que actuador: la decisión que habilita es dónde invertir (memoria o recuperación) y qué brecha de huella cerrar; hay que presentarlo así.
- Población sesgada a tecnología (HN): encaja con la narrativa de founders pero limita la generalización.
- Nombres ambiguos (palabras comunes) y sitios muertos; se filtran por regex y por verificación de la página.
- Las fuentes para el histórico de HN (BigQuery, Algolia) no están en los reportes; si fallan, se recorre la API oficial por rangos de ID, más lento pero sin límite de tasa.
- Costo y control de muestreo en los modelos actuales de Claude: razonan siempre (en claude-opus-5-5 no se puede apagar), así que la salida no es 'una letra', y no aceptan fijar temperature. Mitigación: esfuerzo bajo, salida estructurada, medir el costo real con 200 sondas antes del lote y medir la estabilidad con las 3 permutaciones.
- Los 300 señuelos son datos inventados: se justifican como control experimental necesario y nunca se reportan como resultado, para no chocar con 'evitar datos simulados'.

### Conexion narrativa

Los founders de segunda vez se obsesionan con la distribución, y el estante más escaso de 2026 es la memoria del modelo: lo que la máquina ya 'sabe' antes de buscar. Microsoft documentó 31 empresas reales que esconden prompts para que el asistente las 'recuerde como fuente confiable'; ese es el atajo ilegítimo, y este proyecto mide el camino legítimo y cuánto cuesta. El internet muerto entra por la pregunta de fondo: la memoria se forma con la web previa al corte; si cerca de la mitad de los artículos nuevos son sintéticos y todas las marcas empujan para entrar, ¿qué termina recordando la máquina? La demo del señuelo lo hace visible: un modelo 'recordando' un producto que no existe.

### Costo estimado

Total MVP: menos de USD 150; es la más barata. Sondas: ~50,000 llamadas cortas (~350 tokens de entrada), USD 30-100 según la mezcla de modelos y el descuento por lotes; el extremo alto aplica si se usa claude-opus-5-5 (USD 4 y 20 por millón de tokens) porque sus tokens de razonamiento se cobran como salida; con claude-haiku-5-5 (USD 0.10 y 0.50) son unos pocos dólares. HN, Common Crawl, CrUX, Wikipedia y embeddings: gratis. BigQuery: dentro del TB gratuito mensual.

## Prueba de novedad (revisor independiente)

### Veredicto

existe_parcialmente

### Trabajos mas cercanos

- **nombre**: Discovered Labs (Moore y Dunne, 30 ago 2026): 'Half of B2B SaaS Brands Are Absent from Open-Weight Parameters, and One in Five of the Rest Is Misfiled' + herramienta ModelRank; **tipo**: reporte; **url**: https://discoveredlabs.com/research/ai-brand-knowledge/what-ai-knows-about-your-brand-technical-paper.pdf; **que_hace**: Es el antecedente más cercano, con mucha distancia sobre los demás. Audita 1,000 marcas B2B SaaS públicas, desde incumbentes hasta etapa semilla, en 333 categorías, sin recuperación. Lee la memoria desde los pesos de Gemma 4 12B y la compara entre 4 generaciones de Gemma (39.8 → 44.3 → 51.1 → 51.0 % de recuerdo). Hace una verificación conductual en GPT-5.6 Luna, Claude Haiku 4.5 y Gemini 3.5 Flash Lite (78.5 / 60.2 / 73.3 %). Corre 79 variables de huella con regresión logística y corrección BH. Entre ellas están la prominencia en el grafo de Common Crawl (+12.6 puntos de recuerdo por DE), dominios de referencia, Hacker News, Stack Overflow, Wikipedia y si el nombre es una palabra común (−4 en recuerdo, −9.4 en precisión). Usa una sonda de categoría con 4 distractores (5 opciones, azar 20 %), compara fuentes antes y después del corte y ofrece una auditoría gratuita por marca contra competidores (ModelRank).; **diferencia_con_la_nuestra**: Ya responde la pregunta 'qué huella predice estar en la memoria' a escala de población, y ya tiene una auditoría por marca con comparación contra pares. Le falta: (1) una sonda de reconocimiento calibrada contra adivinación. Su 'recuerdo' es espontáneo dentro de la categoría y ellos mismos lo declaran cota inferior, con 13 % de volteo por resemilla. (2) Señuelos inventados para medir la falsa alarma, y TRI. (3) Un placebo de corte a nivel marca con la fecha de lanzamiento. Su análisis de corte es por fuente, no por marca. (4) Huella medida en la fecha de corte de cada modelo. Su diseño es transversal y no identifica dentro de la marca. (5) Umbral o curva en S; solo reporta efectos lineales por DE. (6) Lectura paramétrica fuera de Gemma. (7) Un marco muestral de lanzamientos que incluya los que no tuvieron tracción. Además lo publica un proveedor con interés comercial y sin revisión por pares.
- **nombre**: The Discovery Gap: How Product Hunt Startups Vanish in LLM Organic Discovery Queries (Sharma, arXiv 2601.00912, 1 ene 2026); **tipo**: paper; **url**: https://arxiv.org/abs/2601.00912; **que_hace**: Toma 112 startups al azar del top 500 de Product Hunt 2025 y las prueba con 2,240 consultas en gpt-4o-mini y Perplexity sonar. Si se pregunta por el nombre, se 'reconocen' 99.4 % y 94.3 %; en consultas de descubrimiento aparecen 3.3 % y 8.3 %. Busca qué predice la visibilidad: dominios de referencia (r = +0.32) y presencia en comunidades como Reddit, GitHub y HN (r = +0.40).; **diferencia_con_la_nuestra**: Es la misma población (lanzamientos de startups) con señales de huella parecidas. Pero la N es pequeña y solo incluye el top 500, mezcla un modelo con búsqueda, el reconocimiento por nombre no tiene control de adivinación (de ahí el 99 % inflado) y no usa cortes ni psicometría. Para nosotros sirve como ejemplo de por qué hace falta el instrumento calibrado.
- **nombre**: The Popular Get More Popular: Auditing Brand Bias in Generative Search (arXiv 2611.07614, nov 2026); **tipo**: paper; **url**: https://arxiv.org/abs/2611.07614; **que_hace**: Analiza 1,176 marcas reales de Italia y mide su popularidad con el volumen de búsqueda en Google (DataForSEO). Compara menciones y citas con búsqueda encendida y apagada en gpt-5.5, gemini-3.6-flash, sonar y deepseek-v3.2. Hace experimentos controlados con marcas inventadas en dominios .it que no existen y mide la fuga: el modelo adivina la marca real de una página sin nombre en 38 % de los casos. El sesgo se estima como la pendiente OLS de la mención contra la popularidad.; **diferencia_con_la_nuestra**: Usa marcas inventadas como control y separa familiaridad de popularidad, pero lo que mide es la mención o el ranking en recomendaciones, no el reconocimiento en memoria. Tiene una sola señal de huella, la relación es lineal y no hay cortes, generaciones ni TRI.
- **nombre**: Graphite, 'Parametric Knowledge Optimization' (16 oct 2026) y geoSurge, 'Model memory predicts which brands get searched' (jul 2026); **tipo**: reporte; **url**: https://geosurge.ai/posts/model-memory-predicts-which-brands-get-searched; **que_hace**: Graphite compara 3,115 pares pregunta-marca en ChatGPT sin sesión, con búsqueda y sin ella. Las marcas que el modelo nombra sin buscar en ≤25 %, 25-50 %, 50-75 % y >75 % de las respuestas alcanzan una mediana de 11 %, 38 %, 72 % y 99 % con búsqueda, y 59.6 % de las subconsultas generadas incluye un nombre de marca. geoSurge corrió 66 prompts × 60 veces en Gemini 3.5 Flash: las marcas en el top 10 de memoria se buscan 3.2 veces más (55.7 % contra 17.4 %).; **diferencia_con_la_nuestra**: Ya cubre la H4: la memoria predice la recomendación con búsqueda. Ninguno de los dos mide la memoria con un instrumento calibrado ni la relaciona con la huella web. Son estudios de proveedor sin revisión. Graphite lo leí en cobertura secundaria (drweb.de, SEJ).
- **nombre**: Herramientas comerciales de auditoría de memoria sin búsqueda: Evertune, DEJAN (parametric memory auditing), GEOsurge Discover, Datadab Model Memory Check y metehan.ai AI Brand Checker; **tipo**: producto; **url**: https://www.evertune.ai/research/insights-on-ai/foundational-knowledge-vs-consumer-app-why-tracking-both-matters-for-ai-brand-visibility; **que_hace**: Todas sondean a la marca con la búsqueda apagada para medir lo que el modelo 'sabe de entrenamiento'. Evertune dice medir conocimiento fundacional y capa de búsqueda por separado. DEJAN hace sondeo zero-shot repetido con ramificación por log-probs y luego cruza contra búsqueda: confirmado, contradicho o hueco. GEOsurge Discover apaga la búsqueda y rankea marcas por confianza. Datadab usa modelos abiertos.; **diferencia_con_la_nuestra**: Desmienten la premisa de la idea de que 'las herramientas mezclan memoria con recuperación': ya existe la categoría de auditoría de memoria por marca. Ninguna publica su método, intervalos, control de adivinación con señuelos, curva poblacional contra huella ni placebo de corte. Son cajas negras de proveedor.
- **nombre**: Mallen et al. 2023 (PopQA, ACL), Kandpal et al. 2023 (ICML), Mozafari, Piryani y Jatowt (SIGIR 2026) y Shen et al., LLM-Metrics (arXiv 2605.22176, may 2026); **tipo**: paper; **url**: https://arxiv.org/abs/2212.10511; **que_hace**: Es la base académica de la dosis-respuesta. PopQA muestra que la popularidad (vistas en Wikipedia) predice la memoria paramétrica y propone un umbral para decidir cuándo recuperar. Kandpal relaciona la precisión con el número de documentos de preentrenamiento sobre la entidad, en forma log-lineal. Mozafari mide la exposición real en Dolma (7.4 billones de tokens, infini-gram) para 2,000 entidades, incluidas Product y Organization, y encuentra que explica los juicios de popularidad de OLMo mejor que Wikipedia, incluso en la cola larga. LLM-Metrics usa sondas de opción múltiple sobre 549 papers en 17 LLM y las correlaciona con citas (rho 0.15).; **diferencia_con_la_nuestra**: El mecanismo general de que la frecuencia o popularidad predice la memoria, con un umbral, ya está establecido. Lo mismo vale para el instrumento de opción múltiple correlacionado con popularidad, en otro dominio. Ninguno trabaja con productos o startups reales, modelos cerrados actuales, señales abiertas de la web (CC, CrUX, HN) ni corrección por adivinación.
- **nombre**: Dated Data (Cheng, Khashabi y Van Durme, COLM 2024) y apoorvumang/knowledge-cutoff (benchmark de corte efectivo, 2026); **tipo**: repo; **url**: https://github.com/apoorvumang/knowledge-cutoff; **que_hace**: Estiman el corte efectivo de cada modelo, que suele ser distinto del declarado. El repo sondea eventos fechados, usa como controles eventos falsos y personas vivas para medir la confabulación, califica en tres vías (correcto, incorrecto, abstención) y modela el corte como una caída gradual, no un escalón (last_above, crossover). Dated Data lo hace por recurso, con versiones de documentos.; **diferencia_con_la_nuestra**: La H3 (estimar el corte efectivo y validar con controles falsos) ya tiene metodología publicada. Lo que no encontré es usar la fecha de lanzamiento de productos como placebo y diseño de discontinuidad para la memoria de marcas.
- **nombre**: JR Oakes (iPullRank), 'Benchmarking Brand Discoverability', SEO Week 2025; **tipo**: otro; **url**: https://ipullrank.com/seo-week-2025-jr-oakes; **que_hace**: Corre ~40k términos de categorías de G2 en modelos base de Anthropic, Google y OpenAI de 3 años (sin memoria, herramientas ni recuperación) y contra Google/AI Overviews. Junta 1.9 M de menciones de 57k empresas y las cruza con Domain Rating de Ahrefs (encuentra una curva parecida entre modelos), tamaño de empresa y fechas de lanzamiento de los modelos. Concluye que los LLM esconden más a las empresas chicas que Google.; **diferencia_con_la_nuestra**: Ya hay una medición poblacional de memoria de marca contra autoridad de dominio en varios proveedores y generaciones. Pero es recuerdo espontáneo por categoría, sin control de adivinación ni placebo de corte, y es una charla sin paper (solo deck y Streamlit).

### Que agrega la nuestra

Varias afirmaciones de 'que_es_nuevo' ya no se sostienen. (a) 'La primera medición a escala de población' es falsa: Discovered Labs (1,000 marcas, ago 2026) e iPullRank (57k empresas, 2025) ya la hicieron. (b) 'Las herramientas de visibilidad mezclan memoria con recuperación' también es falsa: Evertune, DEJAN, GEOsurge Discover, ModelRank y Datadab miden sin búsqueda. (c) La H4 ya la cubrieron Graphite (oct 2026) y geoSurge (jul 2026). (d) Usar la centralidad de Common Crawl como predictor y 'descriptividad del nombre' como covariable ya lo hizo Discovered Labs (CC prominence y name_is_word).

Lo que sí parece nuevo, porque no lo encontré en ninguna búsqueda:
1. Un instrumento de reconocimiento de opción forzada con permutaciones, señuelos inventados que estiman la tasa de falsa alarma y un 3PL con regresión latente, aplicado a marcas en 5 modelos cerrados. Los antecedentes están sesgados en direcciones opuestas: el reconocimiento por nombre sin control de Discovery Gap da 99 %, y el recuerdo espontáneo de Discovered Labs es una cota inferior. Nadie ha cuantificado ese sesgo.
2. Un placebo de corte a nivel marca con la fecha de lanzamiento. Lo que se lanzó después del corte debe quedar en azar, y ese mismo dato sirve para estimar el corte efectivo de cada modelo a partir de productos y no de eventos.
3. Una cohorte de lanzamientos (Show HN, incluidos los que no tuvieron tracción) con la huella medida en la fecha de corte de cada modelo, para identificar dentro de la marca entre modelos y generaciones. Los demás son transversales, con la huella medida hoy.
4. Un umbral tipo ED50 con intervalo, en vez de efectos lineales por DE.
5. Ser independiente, abierto y con intervalos: el antecedente principal lo publica un proveedor, sin revisión, y su lectura paramétrica es solo de Gemma.

La novedad real se mueve del 'qué' (ya existe) al 'cómo medirlo bien' y al diseño cuasi-experimental.

### Como reformular para ser mas nueva

1. Cambiar la tesis de 'primera auditoría de memoria de marcas' a algo como '¿Cuánto de lo que un LLM recuerda es adivinación, y cuándo entra una marca a su memoria? Calibración y experimento natural con las fechas de corte'. Hay que citar a Discovered Labs como el antecedente directo y presentarse como su contraparte independiente, abierta y con intervalos. Esto conecta con el hueco transversal de la investigación: nadie publica barras de error.

2. Poner en el centro el diseño de discontinuidad en el corte: lanzamientos de Show HN en una ventana de ±12-18 meses alrededor del corte de cada modelo. La 'dosis' es la huella acumulada entre el lanzamiento y el corte de cada modelo; un mismo producto tiene ventanas de exposición distintas en modelos con cortes distintos, y esa variación dentro de la marca es la identificación. El placebo posterior al corte valida el instrumento. Nadie lo ha hecho con productos.

3. Convertir a los competidores en líneas base dentro del mismo estudio, con costo marginal bajo. Sobre las mismas marcas se corren tres instrumentos: (a) '¿conoces X?' abierto, al estilo Discovery Gap; (b) recuerdo espontáneo por categoría, al estilo Discovered Labs e iPullRank; (c) opción forzada calibrada con señuelos y 3PL. Se reporta cuánto sobreestima o subestima cada uno, con un 'sesgo de las auditorías comerciales' por modelo. Esa contribución metodológica es nueva y fácil de defender ante el profesor.

4. Agregar un modelo abierto con corpus conocido (OLMo, con infini-gram sobre Dolma, que es gratis) para contar la exposición real de cada producto. Así se valida si las señales abiertas (puntos de HN, centralidad de CC, CrUX) son buenos proxies de la exposición de entrenamiento. Mozafari et al. lo hicieron para entidades de Wikipedia, no para lanzamientos.

5. Bajar la H4 a 'réplica de Graphite y geoSurge' o sacarla del MVP. Quitar de la narrativa 'nadie lo mide sin búsqueda'.

6. Reportar la curva como umbral (ED50 con IC) y la comparación con los efectos lineales de Discovered Labs como prueba de no linealidad.

La viabilidad se mantiene: ~3,000 lanzamientos × 4-5 modelos más OLMo local o por API. Si hace falta, se recorta la amplitud de la ventana alrededor del corte en vez del número de modelos.

### Confianza

media

### Limitaciones de la busqueda

- **Fuentes que fallaron:** la API de arXiv y OpenAlex respondieron 429 (rate limit) toda la sesión, así que la búsqueda académica se hizo por WebSearch y lectura directa de abstracts. Scholar Gateway dio ACCESS_DENIED. No pude buscar en Google Scholar ni en Semantic Scholar, ni recorrer las citas de Chen y Koudas o de Kumar P. hacia adelante. Puede haber preprints de 2026 que combinen 3PL, señuelos y cortes y que no encontré.
- **Graphite:** solo leí la cobertura secundaria (drweb.de, SEJ), no el original.
- **geoSurge:** lo leí vía TechWyse porque Search Engine Land dio 403.
- **Discovered Labs:** extraje el PDF con Ghostscript y leí métodos, resultados y limitaciones. No revisé todas las tablas ni si existen controles con marcas ficticias en su segundo estudio ('Is your brand in AI training data?').
- **Estudio de Fractl (jul 2026):** según un snippet, son 128 empresas, 4 billones de tokens de entrenamiento, 9 modelos y Claude Haiku, con 'name familiarity' como confusor. Puede ser muy cercano a la dosis-respuesta contra exposición real, pero su página se movió y no lo pude leer.
- **Productos comerciales:** de Evertune, DEJAN, GEOsurge y ModelRank solo vi materiales de marketing, sin documentación técnica.
- **Leídos solo por snippet:** 'Incumbent Advantage' (2606.17443) y 'How Language Models Learn Taste' (2610.28272).
- **No cubierto:** patentes (SEO Vendor menciona un sistema 'patent-pending'), literatura que no esté en inglés y datasets privados de Hugging Face. El dataset 'Karmane/hacker-news-show-hn-launches-enriched' existe pero es de acceso restringido; es útil como fuente, no como competidor.

## Revisión de factibilidad (revisor independiente)

### Factible en 2 semanas

si_con_recortes

### Ruta critica

- Día 0 (hoy, 25 nov). Bloqueante: pedir al profesor que autorice el tema. Ese mismo día: crear el repo público con LICENSE (MIT para el código) y DATA_LICENSE (CC BY 4.0 para los datos derivados), sacar llaves de API de Anthropic, OpenAI y Google AI Studio en el plan de pago (hoy no hay ninguna en el entorno) y poner topes de gasto en cada consola. Si el examen cae el 7 de diciembre solo quedan 11 o 12 días, así que el recorte del día 10 se adelanta.
- Día 1. Esqueleto de Docker Compose (postgres, redis, api con FastAPI, worker) y esquema SQL (launches, features, items, probes, responses). Ingesta desde Algolia con consultas por mes y banda de puntos, porque el conteo anual no es exacto. Regex 'Show HN: Nombre – descripción' y filtro de dominio propio. Muestra estratificada por año y puntos: unos 3,000 lanzamientos de 2019 a 2025, 50 marcas famosas y unos 400 lanzamientos reales de ago–nov 2026 como control posterior al corte.
- Día 2. Enriquecimiento con bash (curl | gunzip | awk) sobre 5 versiones del rank de dominios de Common Crawl, una cerca del corte de cada modelo (unos 2.4 GiB y 3–4 min cada una; en total unos 20 min, medido). Dominio registrado con tldextract y la Public Suffix List. Bandera CrUX top-1M mensual. Bandera de Wikipedia opcional, con un User-Agent que cumpla su política. Todo se carga a Postgres y DuckDB.
- Día 3. Constructor de reactivos. Embeddings locales en CPU (bge-small o MiniLM, de 90 a 130 MB). Tres distractores por reactivo: del mismo año, con 3 puntos o menos (para que ningún modelo los conozca) y con similitud de 0.5 a 0.8. Regex para quitar anacronismos (LLM, MCP, agent…) y el nombre que aparezca dentro de la descripción. Covariable de 'descriptividad del nombre'. Tres permutaciones balanceadas por posición.
- Día 4. Prober con asyncio: semáforo y token bucket por proveedor, caché en Redis por hash(modelo + reactivo + permutación), salida estructurada con enum A–D y reintentos. Piloto síncrono de 200 reactivos en 6 o 7 modelos para medir costo real por sonda (sobre todo los tokens de razonamiento de Opus 5.5), latencia y porcentaje de respuestas no parseables.
- Día 5. Revisión manual de 100 reactivos y criterio de muerte. Si los controles posteriores al corte superan el azar empírico por más de 10 puntos, o las marcas famosas quedan debajo de 90 %, se rediseñan los distractores o el prompt (por ejemplo, quitar el dominio del enunciado). Se documenta en docs/proceso.md lo que salió mal, como material para la parte de 'qué fue difícil'.
- Día 6. Envío de los lotes completos: Message Batches de Anthropic y Batch de OpenAI y Gemini, con 50 % de descuento. Unas 13,500 sondas por modelo, partidas según los límites de cola de cada tier. Mientras corren, el worker consume resultados y se escribe el README v0.
- Día 7. Recolección, reencolado de los fallidos y validación de integridad (conteos y menos de 1 % no parseable). Snapshot crudo a Parquet. Fin de la parte cara; nada de lo que sigue depende de los proveedores.
- Día 8. Modelo: regresión logística con piso de azar estimado de los controles (statsmodels; NumPyro solo si sobra tiempo), validación cruzada por marca, AUC y calibración. Placebo de corte por modelo: recuerdo contra mes de lanzamiento, con punto de cambio. Bootstrap con multiprocessing.
- Día 9. Dosis-respuesta: dependencia parcial contra centralidad y puntos de HN, y umbral del 50 % con intervalo. Comparaciones dentro de familia (Haiku 4.5 contra 5.5; gpt-4o-mini, 4.1-mini y 6-luna; Opus 4.6 contra 5.5). Aquí se recorta lo que no haya salido.
- Día 10. Endpoint /audit: busca el producto en Algolia (menos de 1 s), arma el reactivo desde el título, sondea todos los modelos y permutaciones con asyncio.gather y timeout de 20 s, y devuelve la matriz, el percentil en su cohorte y los k vecinos recordados con su brecha de huella.
- Día 11. Web de una sola página servida por la API: matriz 'quién lo recuerda', acantilado de corte por modelo, curva dosis-respuesta y formulario de auditoría. Modo offline que arranca desde el snapshot sin llaves.
- Día 12. Despliegue en un VPS (Hetzner desde EUR 5.49 al mes) con Compose y Caddy para HTTPS. Token de demo y rate limit en /audit. README final, CITATION y ficha de datos. Prueba en máquina limpia: git clone && docker compose up.
- Día 13. Tres ensayos cronometrados de la demo. Plan B: video grabado y caché caliente en Redis de los productos de la demo.
- Día 14. Colchón: arreglos, diagrama de arquitectura y la lámina de 'qué fue difícil'.

### Recortes recomendados

- Quitar los 300 señuelos inventados y usar como control lanzamientos reales de Show HN de ago–nov de 2026, posteriores al corte de todos los modelos (el más reciente es jun 2026). Así se mide la fuga con datos reales, se cumple 'evitar datos simulados' y la demo del señuelo se vuelve más fuerte, porque el producto sí existe.
- Quitar la CrUX API: no devuelve el rank de popularidad (verificado en su documentación) y pide llave. Si se usa CrUX, que sea la bandera 'está en el top-1M' mensual (BigQuery o zakird/crux-top-lists, desde feb 2021), sabiendo que solo 6 % de los dominios de Show HN aparece ahí.
- Quitar Open PageRank: se mudó a Keywords Everywhere, pide llave nueva y se calcula sobre el mismo grafo de CC que ya se usa.
- Sacar Wikipedia y Wikidata del MVP o dejarlas como bandera opcional: casi ningún lanzamiento tiene artículo, y Wikimedia aplica en 2026 un límite de 10 solicitudes por minuto a clientes no identificados (devolvió 429 a la primera).
- Quitar el scraping masivo de páginas de aterrizaje. La descripción de verdad sale del propio título de HN (50 % sigue el patrón 'Nombre – descripción'), que además tiene el mismo estilo que los distractores. El scraping queda solo como chequeo opcional de 'sitio vivo'.
- Restringir la población a lanzamientos con dominio propio y título con ese patrón. Entre 27 % y 42 % de los Show HN apuntan a GitHub, y para ellos el rank de dominio no sirve. Esto deja entre 25 % y 30 % de los Show HN, y alcanza de sobra para 3,000.
- Cambiar el IRT 3PL bayesiano por una regresión logística (o GLMM) con piso de azar fijo. El 3PL con solo 6 o 7 'ítems' (modelos) está mal identificado; NumPyro queda como extensión.
- Quitar la ingesta por Firebase con 100 conexiones y la ruta de BigQuery: Algolia por mes ya da puntos, comentarios, URL y fecha. Respaldo: el dataset open-index/hacker-news en Hugging Face (ODC-By).
- Fijar los modelos el día 1, todos con corte verificado: gpt-4o-mini (oct 2023), gpt-4.1-mini (jun 2024), gemini-2.5-flash-lite (ene 2025), claude-haiku-4-5 (feb 2025), claude-opus-4-6 (may 2025), gpt-6-luna (may 2026) y claude-haiku-5-5 (jun 2026). claude-opus-5-5 entra solo como techo y en una submuestra si el piloto muestra que sus tokens de razonamiento disparan el costo. No usar gpt-5 (se apaga el 11 dic 2026), gemini-2.5-flash (desde el 1 dic 2026 sus llamadas se redirigen a otro modelo) ni claude-sonnet-4-5 (se retira el 30 nov 2026).
- Lo mínimo para que la demo impresione: el acantilado de recuerdo en la fecha de corte de cada modelo (precalculado), la matriz en vivo de un producto que nombre el público y un lanzamiento de la semana pasada que todos los modelos responden al azar. Las curvas dosis-respuesta finas y el umbral del 50 % son deseables pero no indispensables.

### Costo estimado usd

Total MVP: unos USD 100 (rango USD 40–160). Supuestos: unos 3,450 reactivos (3,000 lanzamientos, 50 famosas y 400 controles posteriores al corte) × 3 permutaciones = 10,350 sondas por modelo, más 30 % para piloto y reintentos, unas 13,500 por modelo. Cada sonda lleva unos 350 tokens de entrada (unos 4.7 M por modelo; 30 % más en los modelos Claude 5.5 por el tokenizer nuevo). Precios de lote verificados hoy, con 50 % de descuento:
- gpt-4o-mini (USD 0.075 / 0.30): unos USD 0.5
- gpt-4.1-mini (USD 0.20 / 0.80): unos USD 1.1
- gpt-6-luna sin razonamiento (USD 0.05 / 0.25): unos USD 0.3
- gemini-2.5-flash-lite (USD 0.05 / 0.20): unos USD 0.3
- claude-haiku-5-5 con thinking apagado, que se permite con esfuerzo high o menor (USD 0.05 / 0.25): unos USD 0.4
- claude-haiku-4-5 (USD 0.50 / 2.50): unos USD 2.5
- claude-opus-4-6 sin thinking (USD 2.50 / 12.50): unos USD 12
- claude-opus-5-5 con esfuerzo low, cuyo thinking no se puede apagar (USD 2 / 10): unos USD 12 de entrada más USD 20–70 de razonamiento, según si genera 150 o 500 tokens por sonda. Es la mayor incertidumbre y se mide en el piloto del día 4.
Subtotal de sondeo: USD 50–90 con Opus 5.5; unos USD 17 sin él.
Desarrollo, piloto síncrono (sin descuento) y demo en vivo: USD 10–25.
Datos: USD 0 (Algolia, Common Crawl, CrUX top-1M y Hugging Face son gratis; BigQuery no hace falta).
Cómputo: USD 0 (laptop M2 de 8 GB; embeddings y ajuste en CPU).
Hosting: VPS de Hetzner desde EUR 5.49 al mes (unos USD 6.5), 1–2 meses, USD 7–13. Dominio opcional, unos USD 10.
Recomendación: topes duros de gasto de USD 100 en Anthropic, 25 en OpenAI y 25 en Google.

### Riesgos tecnicos

- El azar no es 25 %. Con la regla 'acierto si sale bien en 2 de 3 permutaciones', quien adivina al azar acierta P(≥2 de 3 | p = 0.25) = 0.156. Quien adivina siempre la misma descripción en las tres permutaciones acierta 25 %. El piso real depende de cómo adivina cada modelo. Mitigación: modelar cada respuesta por separado y estimar el piso con los controles reales posteriores al corte; corregir las métricas 'señuelos en 25 % ± 5' y 'placebo = 25 %'.
- Eliminación por distractores. Si un modelo conoce el producto distractor, lo descarta sin conocer el objetivo. Además, distractores de 2026 delatan anacronismos ante objetivos de 2019. Mitigación: distractores del mismo año con 3 puntos o menos y fuera del top 50 M del grafo, y regex de términos anacrónicos.
- Fuga por nombre o dominio, como en 'pdf2excel – convert PDFs to Excel'. Mitigación: covariable de similitud nombre–descripción, quitar los reactivos donde el nombre comparte tokens con la descripción y probar en el piloto con y sin el dominio en el enunciado.
- Efecto piso con modelos chicos. Recordar productos de la cola larga es raro, y el AUC de 0.80 (H1) puede no alcanzarse. Señal de alerta medida: en 2,183 lanzamientos de 2023, la correlación entre log(puntos de HN) y log(posición de centralidad en CC) es −0.03, es decir, la atención en HN y la centralidad casi no se relacionan. Eso hace probable una curva plana. Hay que incluir al menos un modelo grande (Opus 4.6 u Opus 5.5) y definir el éxito como 'el instrumento funciona', no 'AUC ≥ 0.80'.
- Confusión entre tamaño del modelo y fecha de corte. Los modelos con corte reciente también son distintos. El experimento natural es más limpio dentro de un mismo nivel (Haiku 4.5 contra Haiku 5.5; gpt-4o-mini, 4.1-mini y 6-luna): hay que limitar ahí la afirmación causal.
- Retiro de modelos durante el proyecto o justo después. gpt-5 se apaga el 11 dic 2026; gpt-4o-mini y gpt-4.1(-mini), el 14 ene 2027. claude-haiku-4-5 ya pasó su fecha mínima de retiro (15 oct 2026). gemini-2.5-flash se redirige en silencio a otro modelo desde el 1 dic 2026. Mitigación: sondear todo antes del 7 dic, guardar las respuestas crudas en un snapshot y que la demo use caché si un modelo desaparece.
- No determinismo. Con la versión de API 2026-10-21, Claude rechaza temperature, top_p y top_k, y los modelos de razonamiento tampoco los fijan. Las 3 permutaciones sirven a la vez para medir estabilidad. Opus 5.5 no deja apagar el thinking ni forzar tool_choice: usar output_config.format con un enum A–D.
- Costo y latencia de Opus 5.5 sin medir (no se hicieron llamadas de pago). En vivo, 7 modelos × 3 permutaciones en paralelo pueden tardar de 5 a 20 s; el '5–8 s' del plan no está verificado. Mitigación: timeout de 20 s, mostrar resultados conforme llegan y caché caliente.
- Algolia devuelve conteos aproximados en rangos grandes (exhaustiveNbHits = false). Para todo 2026 reportó 504 mil Show HN cuando el conteo exacto mes por mes da 45,644. También limita la paginación a 1,000 resultados. Mitigación: consultas por mes y banda de puntos. Algolia es un servicio de terceros sin límite publicado; respaldo en Firebase o en el dataset de Hugging Face.
- Medir la huella en el momento correcto. El grafo es trimestral y el rank del dominio registrado mezcla subdominios. Dominios de productos muertos que se revendieron o quedaron 'aparcados' contaminan la serie. Mitigación: usar la versión del grafo más cercana a cada corte y marcar los dominios cuyo rank salta de forma anómala.
- Recursos locales. La laptop es una M2 de 8 GB. Docker Desktop con postgres, redis, api, worker y web, más sentence-transformers, queda justo. Mitigación: correr el filtrado de CC y el ajuste del modelo como jobs puntuales fuera del Compose permanente y limitar la memoria de cada contenedor.
- Límites de tier en cuentas nuevas. OpenAI y Google limitan la cola de lotes y las solicitudes por minuto en el tier 1, y hoy no hay llaves configuradas. Mitigación: crear las cuentas el día 0, partir los lotes y precargar saldo para subir de tier.
- Descripción de un producto arbitrario en vivo. Si el producto no tiene Show HN, hay que escribir la descripción (a mano para Twitch) o resumir su página con un LLM. Eso cambia el estilo frente a los distractores y abre la puerta a prompt injection desde la página. Mitigación: en vivo, solo productos con Show HN o descripciones precargadas.

### Riesgos legales y de terminos

- Difamación y daño reputacional. Publicar que una startup real 'no existe para la IA' o que su 'sitio está muerto' puede leerse como un juicio negativo. Mitigación: lenguaje factual y fechado ('el modelo X eligió la descripción correcta en 0 de 3 intentos el 2026-12-01'), con intervalos y página de metodología. No hacer rankings de 'peores marcas' ni usar etiquetas como 'spam' o 'granja'. En la web pública, los tableros son agregados y la auditoría individual se da solo a petición. Correo de baja (opt-out).
- Datos de Hacker News. El contenido es de quien lo publica y la documentación de la API es MIT. Redistribuir id, título, URL, puntos, comentarios y fecha tiene riesgo bajo; hay precedente en open-index/hacker-news (ODC-By, unas 100 mil descargas). Hay que quitar los usernames de los autores (dato personal que no hace falta) y citar a HN.
- Algolia HN Search no publica en su página límites ni términos. Ir despacio (1 solicitud por segundo o menos), usar caché y no redistribuir sus respuestas crudas.
- Términos de uso de Common Crawl (2024). Piden atribución y respetar derechos de terceros, e incluyen una cláusula de indemnización. Publicar un subconjunto de ranks para unos 3,000 dominios es de bajo riesgo; no se republica contenido de páginas.
- CrUX. La página de documentación está bajo CC BY 4.0, pero no confirmé la licencia del dataset en sí; por conocimiento previo también es CC BY 4.0, y hay que verificarla. El repo zakird/crux-top-lists no tiene licencia: no copiar sus archivos al repo, solo derivar banderas y citar CrUX de Google.
- Wikimedia. Contenido CC BY-SA, aunque el proyecto solo usaría hechos (existe o no existe). Sus límites de 2026 piden un User-Agent con contacto (URL del repo); sin él hay 10 solicitudes por minuto y bloqueos 429.
- Términos de los proveedores de LLM. Publicar las respuestas y comparar modelos está permitido. Prohíben usar las salidas para entrenar modelos competidores (no aplica). Usar el tier de pago de Gemini, porque en el gratuito los prompts pueden usarse para entrenamiento. En Claude, los clasificadores de 'reasoning_extraction' no deberían activarse con preguntas de opción múltiple, pero hay que manejar stop_reason = refusal.
- Scraping de páginas de aterrizaje, si se conserva. Respetar robots.txt, User-Agent identificable, baja tasa, y no guardar texto completo: solo hash y estado HTTP.
- Marcas registradas. Mencionar 'Twitch' u otras en la demo es uso nominativo; no usar logotipos.
- Llaves en un repo público. Usar .env.example; el endpoint en vivo va protegido con token y tiene topes de gasto en cada proveedor, para que nadie queme el presupuesto desde la web pública.

### Mapeo al curso

- Pipelines de datos: etapas idempotentes ingest → enrich → build-items → probe → fit → serve, con snapshots en Parquet entre etapas y un Makefile que las encadena.
- Terminal y bash: curl | gunzip | awk sobre archivos de ranks de 2–2.7 GiB para filtrar unos 3,000 dominios en streaming (medido: 3 min 20 s por versión en la M2), jq sobre respuestas JSON y scripts de descarga reproducibles.
- Regex: parseo de 'Show HN: Nombre – descripción' (50 % de los títulos), detección de GitHub, subdominios compartidos y tiendas de apps, filtro de anacronismos en distractores, enmascarado del nombre dentro de la descripción y parseo de respaldo de las respuestas.
- Git y GitHub: repo público con licencia, issues por etapa, historial de commits a lo largo de dos semanas (evidencia contra el vibe coding), GitHub Actions para lint, tests y build del Compose, y un release con el snapshot de datos.
- Docker: Compose con postgres, redis, api, worker y web, con healthchecks, volúmenes, .env.example y modo offline que arranca desde el snapshot sin llaves.
- Python: httpx, DuckDB y pandas, sentence-transformers, statsmodels (NumPyro opcional), FastAPI y los SDK oficiales de cada proveedor.
- APIs: Algolia HN y Firebase HN como consumo; endpoints de datos de Common Crawl; CrUX; APIs síncronas y Batch de Anthropic, OpenAI y Gemini con salida estructurada; y la API REST propia /audit.
- Concurrencia: asyncio con semáforo y token bucket por proveedor para sondear (en lote y en vivo con asyncio.gather y timeout); multiprocessing para el bootstrap y el cálculo de embeddings; threading para librerías bloqueantes (chequeo de sitio vivo y extracción con trafilatura) dentro del worker.
- Arquitectura de sistemas: cola en Redis (RQ o arq) entre la API y el worker; caché en Redis por hash(modelo + reactivo + permutación), que da idempotencia, ahorro y resistencia en la demo; Postgres como fuente de verdad; ruta por lotes contra ruta síncrona; rate limiting; y modo de solo lectura desde el snapshot.

### Plan de demo en vivo

Duración: 8 a 10 minutos, sin mostrar código.

1. Gancho con dato real medido (precalculado). En 2024 hubo 17,616 Show HN; en 2025, 28,269; y de enero a noviembre de 2026, 45,644. Los que llegaron a 10 puntos o más casi no cambiaron: 2,851, 3,104 y 3,568. La parte de los lanzamientos que recibe atención bajó de 16.2 % a 11.0 % y luego a 7.8 %. Es la frase de Justin Kan en números: hay más producto y la misma distribución.

2. En vivo, menos de 30 s. Alguien del público nombra un producto que se haya lanzado en Show HN. Algolia lo encuentra en menos de 1 s, el reactivo se arma con su título y se sondean 7 modelos × 3 permutaciones en paralelo. La matriz 'quién lo recuerda' se llena conforme llegan las respuestas y al lado se ve el recuerdo predicho por su huella frente al observado. Twitch, por Justin Kan, va precargado como control famoso.

3. En vivo, menos de 30 s. Se toma un Show HN real de la semana pasada, posterior al corte de todos los modelos. Primero, pregunta abierta: algún modelo lo describe con aplomo. Después, el instrumento de opción forzada: todos quedan en el piso de azar. Es la demostración de por qué medir bien, hecha con datos reales y sin marcas inventadas.

4. Precalculado. El 'acantilado de corte': recuerdo contra mes de lanzamiento por modelo, con la caída en jun 2024 para gpt-4.1-mini, en feb 2025 para Haiku 4.5 y en jun 2026 para Haiku 5.5. Luego la comparación dentro de familia y la curva dosis-respuesta (puntos de HN contra centralidad, con el umbral del 50 % si sale).

5. Auditoría completa de un lanzamiento de 2025: recuerdo por modelo con intervalo, percentil en su cohorte y los 5 pares recordados más parecidos con su brecha de huella.

6. Arquitectura (un diagrama) y qué fue difícil: el piso de azar, la fuga por nombre, los modelos que se retiran a media investigación y los conteos aproximados de Algolia.

Respaldo: caché caliente en Redis para todos los productos de la demo, video grabado y modo offline local.

### Cumple rubrica

- Repo público con licencia: CUMPLE si se publican el código bajo MIT y los datos derivados bajo CC BY 4.0, sin usernames ni texto de páginas. Ninguna fuente usada lo impide; las únicas sin licencia clara son zakird/crux-top-lists (no copiar sus archivos) y los embeddings de CC (no se usan).
- Docker o Compose con README corto: CUMPLE con el plan. Riesgo: la laptop de 8 GB; hay que mantener el Compose ligero.
- Accesible desde la web o fácil de correr: CUMPLE. VPS con HTTPS para la web, más un modo offline (git clone && docker compose up arranca desde el snapshot sin llaves). El sondeo en vivo pide llaves; sin ellas la app se degrada a solo lectura.
- Evitar datos simulados: CUMPLE SOLO CON EL RECORTE. El plan original tiene 300 señuelos inventados; cambiarlos por lanzamientos reales posteriores al corte vuelve el 100 % de los datos reales (HN, Common Crawl, CrUX y respuestas reales de modelos).
- Demo en vivo sin código: CUMPLE. Tiene dos momentos en vivo de menos de un minuto y respaldo.
- Contar qué es, la arquitectura, qué fue difícil y el proceso: CUMPLE si se lleva docs/proceso.md desde el día 1.
- No vibe coding el día antes: CUMPLE si hay commits diarios, issues y notas del piloto.
- El profesor autoriza el tema: PENDIENTE, y bloquea todo lo demás. Pedirlo hoy.
- Complejidad técnica real: SÍ. Instrumento psicométrico con controles, pipeline sobre unos 12 GiB de grafo, sondeo concurrente en 3 proveedores y endpoint en vivo.
- Novedad: MÁS ACOTADA de lo que dice la idea. Ya existen la curva popularidad → memoria (Kandpal et al. 2022, arXiv 2211.08411; Mallen et al. 2022/PopQA, 2212.10511), la estimación de cortes efectivos (Dated Data, 2403.12958) y, desde el 5 nov 2026, 'The Popular Get More Popular' (Monaco, Lenti y Pierri, 2611.07614), que mide la 'barrera paramétrica' para 1,176 marcas líderes. Lo que sigue siendo nuevo: la cola larga de productos reales, señales abiertas de huella web (no conteos de documentos de entrenamiento), corrección por adivinación con controles reales, cortes entre generaciones como experimento natural y una herramienta pública de auditoría.

### Verificaciones hechas

- API Firebase de HN: maxitem.json respondió HTTP 200 en 0.22 s (id 50,645,117) y item/8863 devolvió el JSON de Dropbox. Funciona sin llave.
- Algolia HN: responde sin llave, con puntos, comentarios, URL y fecha. Los conteos de rangos grandes NO son exactos (exhaustiveNbHits = false: dio 504,238 para 'todo Show HN' y 504,205 para 2026). Por mes sí lo son. Show HN exactos: 2024 = 17,616 (16.2 % con 10 puntos o más), 2025 = 28,269 (11.0 %) y ene–nov 2026 = 45,644 (7.8 %).
- Tipo de URL en Show HN con 5 puntos o más (mar–abr de cada año): dominio propio 59 % (2020), 61 % (2023), 53 % (2025) y 47 % (2026); repos git 27 %, 28 %, 34 % y 42 %; sin URL 4–7 %; subdominios compartidos 4–6 %.
- Regex 'Show HN: Nombre – descripción': coincide en 662 de 1,333 títulos (50 %), y en la mayoría el nombre es de una sola palabra.
- Common Crawl: la web de grafos lista 55 versiones, de 2017 a cc-main-2026-aug-sep-oct. Ranks de dominio (HTTP 200): 2022-23 = 1.9 GiB, 2023-24 = 2.12, 2024-feb-apr-may = 2.4, 2025-mar-apr-may = 2.67 y 2026-aug-sep-oct = 2.37. Ranks de host: 4.5–5.9 GiB. Formato: harmonicc_pos, harmonicc_val, pr_pos, pr_val, dominio invertido y n_hosts. Descarga medida a unos 20 MB/s.
- Prueba de punta a punta sin costo: 2,652 hosts de Show HN de 2023 (dominio propio, 5 puntos o más) dan 2,363 dominios registrados. El streaming con curl | gunzip | awk del rank 2023-24 tardó 3 min 20 s y encontró 2,183 (92.4 % de cobertura). Mediana de posición HC cerca de 10 M; 284 en el top 1 M. corr(log puntos, log posición HC) = −0.03.
- CrUX API: sin llave responde 403, y su documentación no menciona el rank (la popularidad está en BigQuery). La lista top-1M de zakird (863 estrellas, 70 archivos mensuales desde 2021-02, unos 9 MB cada uno, sin licencia) tiene cubetas 1k/5k/10k/50k/100k/500k/1M. Solo 141 de los 2,363 dominios de Show HN 2023 están en el top-1M de 2023-10 (6 %).
- Wikimedia: tanto la API como Wikidata devolvieron 429 a la primera solicitud. Su política de 2026 da 10 solicitudes por minuto a clientes no identificados y 200 con un User-Agent que incluya contacto.
- Open PageRank: redirige con 301 a openpagerank.keywordseverywhere.com y responde 401 sin llave ('Old DomCop API keys no longer work').
- Wayback CDX: una consulta respondió bien (fibery.io con capturas de 2023).
- Modelos de Claude (documentación oficial): la familia 5.5 tiene corte fiable en jun 2026; Opus 4.6, may 2025 (datos hasta ago 2025; retiro no antes del 5 feb 2027); Haiku 4.5, feb 2025 (datos hasta jul 2025; retiro no antes del 15 oct 2026, ya cumplido); Sonnet 4.5 se retira el 30 nov 2026. Precios: Opus 5.5 USD 4/20, Haiku 5.5 USD 0.10/0.50, Haiku 4.5 USD 1/5, Opus 4.6 USD 5/25; los lotes llevan 50 % de descuento. Opus 5.5 no deja apagar el thinking; Haiku 5.5 sí, con esfuerzo high o menor; con la versión de API 2026-10-21 todos rechazan temperature.
- OpenAI: modelos actuales gpt-6-luna (corte 18 may 2026, USD 0.10/0.50, razonamiento 'none'), gpt-6.1-terra (1 jun 2026, USD 1/5), gpt-6.2-sol y astra. gpt-4o-mini tiene corte 1 oct 2023 (USD 0.15/0.60) y gpt-4.1-mini 1 jun 2024 (USD 0.40/1.60). Lotes con 50 %: USD 0.075/0.30, 0.20/0.80 y 0.05/0.25. Fechas de apagado: gpt-5, gpt-5-mini y o3 el 11 dic 2026; gpt-4o-mini y gpt-4.1(-mini) el 14 ene 2027; gpt-5.1 el 1 abr 2027.
- Gemini: gemini-2.5-flash-lite tiene corte en ene 2025 y lote a USD 0.05/0.20, y 'se sirve hasta nuevo aviso'. gemini-2.5-flash y 2.5-pro se redirigen a otros modelos desde el 1 dic 2026, y 2.0-flash ya se apagó. Los modelos actuales son la serie 4 y la 3.x; no verifiqué sus cortes.
- Hugging Face: all-MiniLM-L6-v2 (Apache-2.0, 91 MB) y bge-small-en-v1.5 (MIT, 134 MB) corren en CPU sin GPU. Hay un dataset open-index/hacker-news (ODC-By, unas 100 mil descargas) que sirve de respaldo y de precedente de redistribución. commoncrawl/web-graph-embeddings tiene licencia 'other'.
- PyPI: existen numpyro 0.22.0, trafilatura 2.4.0 (Apache-2.0), duckdb 2.0.1, httpx 0.28.1, sentence-transformers 6.3.0, fastapi 0.165.0, arq 0.28.0, rq 3.0.0 y pymc 6.4.0.
- Licencias: la documentación de HackerNews/API es MIT. La documentación de CrUX está bajo CC BY 4.0; la del dataset no la confirmé. No se leyeron cláusulas nuevas de los términos de uso de Common Crawl.
- Novedad (API de arXiv): existen Kandpal et al. (2211.08411), Mallen et al. (2212.10511), Dated Data (2403.12958), Chen y Koudas (2610.15033), Kumar P. (2606.20065) y Monaco, Lenti y Pierri (2611.07614, 5 nov 2026: 'brand familiarity bias' y 'parametric barrier to entry' con 1,176 marcas líderes). No encontré trabajos de memoria de productos de cola larga con señales abiertas de huella y cortes como experimento natural.
- Hosting: Hetzner Cloud desde EUR 5.49 al mes sin IVA (plan compartido). Entorno local: Docker 29.1.3, Apple M2 con 8 GB de RAM y ninguna llave de API de LLM configurada.
- No hice llamadas de pago: no medí la latencia ni los tokens de razonamiento de Opus 5.5, ni la tasa de no parseables. Los scripts y los datos intermedios de estas pruebas están en (tmp)/scratchpad/ (scripts/, hn2023_regdom.tsv y cc_matches_2023.tsv).

### Veredicto general

Se puede construir en unas 2 semanas, pero solo con recortes, y es de las ideas más baratas y con datos más limpios. Las piezas difíciles de datos ya están verificadas y son gratis. El pipeline HN → grafo de CC funcionó de punta a punta en una laptop: 92 % de cobertura, unos 3 minutos por versión del grafo. Además hay modelos servidos con cortes escalonados verificados de oct 2023 a jun 2026, en tres proveedores y con pares dentro de una misma familia.

Hay que corregir cuatro cosas antes de escribir código:
1. El azar no es 25 %. Con la regla de 2 de 3 un adivinador al azar acierta 15.6 %, y el piso real depende de cómo adivina cada modelo. Se estima con controles.
2. Los señuelos inventados sobran. Los Show HN reales de ago–nov 2026 son un control mejor y eliminan el problema de los datos simulados.
3. CrUX API, Open PageRank y Wikipedia no aportan señal útil para esta población (CrUX top-1M cubre 6 %, la API no da rank y Wikimedia limita fuerte). La huella real sale de los puntos de HN más la centralidad de CC, en 5 versiones alineadas a los cortes, no en 2.
4. La población debe limitarse a dominios propios, porque entre 27 % y 42 % de los Show HN son repos de GitHub.

Riesgos que pueden tumbar el resultado, no el sistema:
- La relación huella → memoria puede ser débil. La correlación entre puntos de HN y centralidad es de −0.03, y con modelos chicos habrá efecto piso. Conviene presentar el aporte como un instrumento validado más un acantilado de corte, y no prometer AUC de 0.80.
- Varios modelos se retiran entre el 1 dic 2026 y el 14 ene 2027, así que hay que sondear todo antes del 7 dic y guardar un snapshot.

La novedad es más acotada de lo que dice la idea. La curva popularidad → memoria y la estimación de cortes ya existen, y un preprint de hace 3 semanas (2611.07614) ya nombra la 'barrera paramétrica' para marcas líderes. Lo nuevo y defendible es la medición en la cola larga de productos reales, con señales abiertas, corrección por adivinación, cortes entre generaciones y una herramienta pública de auditoría.

Costo esperado: unos USD 100, la mayor parte en Opus 5.5. Encaja con la narrativa de forma natural: hay más lanzamientos (Show HN creció 2.6 veces de 2024 a 2026), la atención se mantiene plana y la memoria de la máquina es el nuevo estante escaso.

Bloqueante inmediato: la autorización del profesor y las llaves de API.

