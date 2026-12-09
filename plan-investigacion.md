# Plan de investigación — Proyecto Fuentes de Datos

Estado: **plan, sin ejecutar**. Fecha: 2026-11-25.

## 1. Cómo se juntan las dos notas

| | Nota 1 (texto) | Nota 2 (audio) |
|---|---|---|
| Qué aporta | El **qué**: teoría del internet muerto, sistema complejo, 3 ideas con cómo construirlas | El **por qué**: "first-time founders think about product, second-time founders think about distribution" |
| Ángulo | Técnico (algoritmo, repo) | Narrativo (distribución → inbound → manipulación) |

**Tesis que las une (hipótesis a validar):** en un internet donde buena parte del contenido lo producen máquinas, la atención es el recurso escaso y la distribución es lo que decide quién la gana. La presión de las empresas por vender (el origen del inbound) es lo que está llenando el internet de contenido sintético. El proyecto construye un sistema que **trabaja sobre ese mecanismo**: lo mide, lo aprovecha de forma legítima o lo detecta.

Regla de las dos patas: la **narrativa** defiende el proyecto en la presentación y el **artefacto** (repo, pipeline, algoritmo) se defiende solo. Cada idea se evalúa por separado en las dos.

## 2. Línea de alcance

- **Sí se investiga**, con fuentes públicas, cómo Google y las plataformas detectan spam, enlaces artificiales, contenido masivo con IA y bots (políticas de spam, SpamBrain, la filtración de la API de Content Warehouse de 2024, detección de bots, marcas de agua en texto generado). Entender al detector es necesario para cualquiera de las ideas.
- **No se construye** un sistema cuyo objetivo sea burlar esa detección (redes de backlinks falsos, PBN automatizadas, cuentas sintéticas). Tres razones: 1) es exactamente lo que penalizan las políticas de spam de Google y se cae con el siguiente update; 2) frente al profesor, "un generador de spam" es más débil de defender que un sistema que resuelve un problema; 3) no voy a ayudar a construir evasión de sistemas antispam.
- La idea original no se descarta, se **voltea**: lo que sabemos de cómo se arma una red de enlaces falsos sirve para detectarla, o para conseguir enlaces reales de forma sistemática.

## 3. Frentes de investigación (subagentes en paralelo)

Cada subagente entrega: hallazgos con fuente (URL + fecha), cifras con su metodología, qué es mito y qué está medido, y "ángulos de proyecto" que detecte.

**A. Internet muerto: mito vs. evidencia**
- Origen de la teoría (foro Agora Road, 2021) y cómo evolucionó.
- Datos duros: tráfico de bots (Imperva/Thales Bad Bot Report, Cloudflare Radar), % de páginas nuevas con texto de IA (estudios de Ahrefs, Graphite, Originality), contenido sintético en Amazon, Reddit, X, Facebook ("AI slop").
- Investigación académica: *model collapse*, contaminación de corpus, detección de bots sociales (Botometer).
- Salida: qué porcentaje es defendible decir en la presentación y con qué fuente.

**B. Cómo detectan los buscadores y plataformas (lado defensivo)**
- Políticas de spam de Google: *link spam*, *scaled content abuse*, *site reputation abuse*, *expired domain abuse*; SpamBrain; updates de marzo 2024 en adelante.
- Lo que reveló la filtración de 2024 (NavBoost, señales de clics, `siteAuthority`) y la declaración en el juicio antimonopolio de EE. UU.
- Cómo se descubren PBN y granjas de enlaces (huellas: hosting, plantillas, patrones de anchor text, velocidad de enlaces).
- Detección de texto con IA (clasificadores, SynthID, sus tasas de error) y detección de bots en web (fingerprinting, comportamiento).
- Salida: tabla señal → cómo se detecta → qué tan robusta es.

**C. Inbound y distribución**
- Origen del inbound (HubSpot, 2005–2009), del embudo al *flywheel*.
- Teoría de distribución: Thiel ("poor distribution, not product, is the number one cause of failure"), Bullseye/Traction, los "four fits" de Brian Balfour, Andrew Chen (*cold start*, *law of shitty clickthroughs*). Rastrear el origen real de la frase de los founders.
- Economía actual: búsquedas sin clic, efecto de AI Overviews en el CTR, migración de tráfico a ChatGPT/Perplexity, el costo de adquisición por canal.
- Salida: el arco narrativo con datos, de "producto" a "distribución" a "distribución en un internet sintético".

**D. Ángulos nuevos (frontera)**
- GEO (*Generative Engine Optimization*, Aggarwal et al., KDD 2024) y sus réplicas; qué fuentes citan los LLM y por qué.
- Herramientas de visibilidad en IA (Profound, Peec, Otterly, etc.): qué miden, qué no, cómo lo miden.
- `llms.txt`, agentes como consumidores de la web, Reddit/foros como fuente para LLM, SEO programático, SEO de entidades.
- Link building legítimo y automatizable: menciones sin enlace, enlaces rotos, PR digital basado en datos.
- Salida: lista de huecos (qué no resuelve nadie todavía o lo resuelven mal).

**E. Fuentes de datos y herramientas disponibles (el corazón del curso)**
- Abiertas: Common Crawl (y su grafo de hosts con centralidad), Tranco, Open PageRank, GDELT, dumps de Reddit/HN, Wikipedia, datasets de texto IA vs. humano (RAID, HC3, M4).
- APIs: Google Search Console, Bing Webmaster, DataForSEO, Serper, treg (SERP, backlinks, visibilidad en IA), APIs de LLM para medir citas.
- Repos open source que ya hacen parte del trabajo (para no reinventar y para medir qué tan nuevo es lo nuestro).
- Salida: tabla fuente → qué da → costo → límites de uso → licencia.

**G. Literatura académica (estado del arte)**
- Búsqueda sistemática en Scholar Gateway, arXiv, ACL Anthology, ACM DL (WWW, KDD, SIGIR, ICWSM, CCS): papers recientes, de preferencia 2022–2026, y los clásicos que se siguen citando.
- Temas: web spam y *link farms* (TrustRank, SpamRank, detección en grafos), PageRank y autoridad, detección de texto generado (DetectGPT, Binoculars, watermarking, benchmarks como RAID), *model collapse* y contaminación de la web, bots sociales y comportamiento coordinado inauténtico, GEO y sesgos de citación en LLM/RAG, economía de la atención y del contenido, ataques de manipulación a RAG/búsqueda con IA (*SEO poisoning*, inyección en documentos).
- Por paper: pregunta, método, datos que usó, resultado, limitaciones y **trabajo futuro que los autores dejan abierto** (es la mina para la fase de síntesis).
- Salida: mapa del estado del arte (dónde estamos), lista de preguntas abiertas y papers cuyo método o dataset podemos reutilizar.
- Además, A–E citan papers cuando existan, no solo blogs de la industria.

**F. Ajuste al curso** (lo hago yo, no subagente)
- Mapear cada idea a los módulos: pipeline de datos, APIs, concurrencia, contenedores, regex, Git, Python.
- Revisar en el repo del profesor si hay rúbrica o requisitos del proyecto final.

Ejecución sugerida: 5 subagentes en paralelo (A–E) → yo sintetizo → 1 subagente "abogado del diablo" ataca las 3 ideas finalistas → versión final.

## 4. Espacios de ideas a probar (hipótesis, no respuestas)

La investigación puede matar cualquiera de estos. Sirven para que los subagentes busquen con intención.

1. **Observatorio del internet muerto**: pipeline que mide, por nicho y en el tiempo, qué tanto de los resultados de búsqueda y de las respuestas de IA es contenido sintético o de granjas. Pata técnica: scraping + clasificadores + series de tiempo. Pata narrativa: la medimos, no la contamos.
2. **Motor de distribución para búsqueda con IA**: sistema que mide qué fuentes citan los LLM para un tema, modela por qué y recomienda o prueba cambios de contenido, con experimentos controlados. Es inbound para el internet que viene.
3. **Inteligencia del grafo de enlaces**: sobre Common Crawl, detectar redes de enlaces artificiales (la idea original, volteada) y, con el mismo grafo, encontrar oportunidades de enlaces reales.
4. **Workflow multiagente de distribución con control de calidad**: agentes que investigan, redactan y distribuyen, con un evaluador que aplica los criterios de "contenido útil" de Google antes de publicar.

## 5. Formato del entregable

1. **Investigación** (A–E sintetizado), con fuentes.
2. **Tres ideas**, cada una con: problema y para quién, fuentes de datos, arquitectura (diagrama), el algoritmo central, qué la hace compleja, MVP y alcance para 2 personas, cómo se evalúa (métricas), cómo amarra con la narrativa, riesgos.
3. **Matriz de decisión** con los criterios de abajo, para elegir juntos.

Criterios de decisión: complejidad técnica real · peso de las fuentes de datos · resuelve un problema real · se defiende sin la narrativa · conecta con la narrativa · factible en tiempo y costo · demo en vivo · legal y ético.

## 6. Decisiones tomadas (2026-11-25)

- **Proyecto final** (30 % de la calificación).
- **Presupuesto amplio**: se pueden usar APIs y servicios de pago (DataForSEO, LLM, treg, etc.).
- **André construye solo** (con IA); el compañero aporta ideas. El MVP de cada idea se dimensiona para una persona.
- **Mercado: inglés y global** (más alcance y escalabilidad). SERPs, fuentes y ejemplos en inglés.
- **Meta de ambición**: además de las ideas que salgan de la investigación, intentar **sintetizar algo nuevo** (ver fase de síntesis abajo).
- Pendiente: fecha exacta de entrega (revisar calendario del curso; clase 32 = cierre y entrega).

## 7. Fase de síntesis de algo nuevo

Después de A–E y antes del abogado del diablo:

1. **Mapa de huecos**: cruzar los huecos de D (qué nadie resuelve o resuelve mal) con las fuentes de E (qué datos existen y casi nadie usa), con las señales de B (qué miden los detectores) y con las preguntas abiertas de G (qué dejan pendiente los papers).
2. **Combinaciones**: un subagente genera ideas combinando ejes que hoy viven separados (p. ej., detección de contenido sintético × visibilidad en LLM × grafo de enlaces × experimentos controlados).
3. **Prueba de novedad**: cada candidata se busca contra papers (Scholar), productos comerciales y repos de GitHub. Si ya existe, se descarta o se dice explícitamente qué agrega la nuestra.
4. Al menos **una de las tres ideas finales** debe salir de esta fase y pasar la prueba de novedad.

## 8. Orden de ejecución (cuando haya luz verde)

1. 6 subagentes en paralelo: A, B, C, D, E, G.
2. Yo: síntesis + ajuste al curso (F).
3. 1 subagente: síntesis de algo nuevo + prueba de novedad (sección 7).
4. 1 subagente: abogado del diablo sobre las finalistas.
5. Yo: documento final con 3 ideas + matriz de decisión, publicado para que lo compartas con tu compañero.
