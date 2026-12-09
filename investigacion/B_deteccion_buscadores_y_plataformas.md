# Frente B: cómo detectan buscadores y plataformas el spam, los enlaces artificiales, el contenido masivo con IA y los bots

*Investigación del 25 de noviembre de 2026. Perspectiva defensiva: se describe cómo funciona la detección según fuentes públicas y no se dan instrucciones de evasión.*

**Etiquetas**
- **[MEDIDO]**: dato con metodología pública.
- **[ESTIMACIÓN]**: cifra sin metodología pública. Incluye lo que las plataformas reportan sobre sí mismas.
- **[DOC-PRIMARIO]**: texto literal de una política, un expediente o un documento filtrado. Prueba que algo existe, no que pese en el ranking.
- **[ANÉCDOTA/OPINIÓN]**: declaraciones, casos sueltos o lecturas de la industria.
- **[POR VERIFICAR]**: no pude leer la fuente primaria en esta sesión.

> **Limitación.** A mitad del trabajo se agotó el presupuesto de búsquedas que esta sesión comparte con los demás agentes. Lo que faltaba lo completé leyendo URLs primarias conocidas: documentación de Google, Cloudflare, IETF, OpenAI y Meta, arXiv y el commit de GitHub de la filtración.

---

## En corto

- **Desde el 15 de mayo de 2026, manipular respuestas de IA es spam para Google.** El texto de las políticas agregó *"attempting to manipulate generative AI responses in Google Search"* [1][3]. No hay categorías nuevas: las de siempre ahora cubren también AI Overviews y AI Mode. Google no ha dicho cómo las hará cumplir ahí [64].
- **Usar IA no está prohibido; producir páginas en masa sin valor sí** (*scaled content abuse*) [1][5]. Según Ahrefs (2026), 5,3 % de las páginas del top 3 son 100 % IA. Cuanta más IA tiene una página, menos se indexa: 49 % frente a 40 % [MEDIDO, con sesgo de vendedor][17]. No hay evidencia de que Google use un detector de IA como señal de ranking.
- **La filtración de 2024 y el juicio contra Google muestran la arquitectura del sistema, pero no los pesos.** En el código filtrado aparecen `hostAge` (*"sandbox fresh spam"*), `spamrank` (*"links to known spammers"*), un clasificador de picos de anchor spam y defensas contra clics falsos en NavBoost [DOC-PRIMARIO][20]. En el juicio se confirmó que NavBoost usa unos 13 meses de clics [22][23].
- **La sanción contra el "parasite SEO" ya depende de la región.** Desde el 30 de agosto de 2026, tras la presión de la Comisión Europea bajo la DMA, las acciones manuales por *site reputation abuse* no alteran los resultados en el EEE [9][10]. Es un experimento natural que nadie ha medido.
- **Los detectores de texto IA fallan con facilidad y las marcas de agua solo cubren texto de modelos que las aplican.** OpenAI retiró su clasificador: detectaba 26 % del texto IA con 9 % de falsos positivos [32]. RAID muestra que los detectores *"are easily fooled"* [36]. A SynthID-Text se le puede borrar la marca en más de 90 % de los casos [MEDIDO][39].
- **Los sistemas antibots pasaron de adivinar si el visitante es humano a pedirle al bot que pruebe quién es.** Combinan huellas TLS JA3/JA4, puntajes de ML, desafíos invisibles e identidad criptográfica con Web Bot Auth (borrador IETF -01, octubre de 2026) [43][44][45][48]. El CAPTCHA de imágenes ya no protege: un modelo YOLO resolvió 100 % de los reCAPTCHAv2 [52].
- **Las redes sociales detectan comportamiento, no contenido.** Meta dice que hay IA en *"virtually every"* red de comportamiento inauténtico coordinado que desmantela [55]. Ninguna plataforma publica tasas de error.
- **Lo menos documentado es cómo los motores de IA filtran fuentes.** Google solo exige que la página esté indexada y sea elegible para snippet [58]. OpenAI y Perplexity no publican criterios. Los papers muestran que unas pocas frases bastan para sesgar a un LLM [61][62].

---

## 1. Políticas de spam de Google vigentes

### 1.1 Definiciones literales [DOC-PRIMARIO][1]

| Política | Texto clave | Ejemplos oficiales |
|---|---|---|
| Link spam | *"creating links to or from a site primarily for the purpose of manipulating search rankings"* | compra o venta de enlaces, intercambios excesivos, enlaces automatizados, enlaces obligatorios en contratos o *widgets* |
| Scaled content abuse | *"many pages are generated for the primary purpose of manipulating search rankings"* | *"Using generative AI tools… to generate many pages without adding value for users"*; scraping reescrito; *"hiding the scale across multiple sites"* |
| Site reputation abuse | contenido de terceros alojado *"to benefit from that host's existing ranking signals"* | páginas de "best casinos" dentro de un sitio médico |
| Expired domain abuse | dominio vencido *"purchased and repurposed primarily to manipulate search rankings"* | *"Casino-related content on a former elementary school site"* |

Las políticas también cubren cloaking, texto oculto, *doorways*, *thin affiliation* y tráfico automatizado hacia Google. Para hacerlas cumplir Google usa *"automated systems and, as needed, human review"*. La revisión humana puede terminar en una acción manual que se avisa en Search Console y se puede apelar [1][8].

**Cronología.** Las tres políticas nuevas se anunciaron el 5 de marzo de 2024. *Site reputation abuse* entró en vigor el 5 de mayo [6][7]. El 19 de noviembre de 2024 Google aclaró que la política aplica aunque el dueño del sitio participe: *"no amount of first-party involvement alters the fundamental third-party nature of the content"*. Los acuerdos de marca blanca y las licencias no lo eximen. El contenido de freelancers o de afiliados bien marcado, por sí solo, no es violación [8]. Según la prensa del sector, los primeros sancionados incluyeron las secciones de cupones de CNN, USA Today y LA Times, además de WSJ Buyside [ANÉCDOTA, secundaria][66]. En marzo de 2024 Originality.ai revisó unos 79 000 sitios de redes de anuncios y encontró 1 446 (1,8 %) desindexados manualmente, todos con algo de IA. Correlación no es causalidad, y la muestra está sesgada [MEDIDO][15].

**15 de mayo de 2026.** La frase de entrada de las políticas pasó a decir *"…ranking content highly or attempting to manipulate generative AI responses in Google Search"*. Google explicó el cambio así: *"make it clear that the spam policies apply to all of Google Search, including generative AI responses"* [3]. No dijo si lo hará cumplir con SpamBrain, con revisión manual o con un update dedicado [64].

**28 de agosto de 2026, cambio por la DMA.** La Comisión Europea abrió un procedimiento el 13 de noviembre de 2025. Su argumento: la política *"appears to directly impact a common and legitimate way for publishers to monetise"* [10]. Desde el 30 de agosto, en el EEE una acción manual de este tipo no afecta los resultados de búsqueda y Google puede aislar la sección para que "rankee por sí sola". Fuera del EEE la sección sigue degradada. Google advierte que una aplicación demasiado amplia de la DMA amenaza la *"search integrity"* [9]. El ITIF lo ve como un costo de cumplir la DMA [OPINIÓN][65].

### 1.2 Postura oficial sobre contenido con IA [DOC-PRIMARIO][5]

- La IA no está prohibida; el contenido debe cumplir las políticas. Generar *"many pages without adding value for users may violate"* la política de contenido escalado.
- *"It is critical to manually factcheck and review all AI-generated content"*, incluidos títulos, meta descripciones y alt text.
- Merchant Center **exige** que las imágenes generadas con IA lleven el metadato IPTC `DigitalSourceType = TrainedAlgorithmicMedia` y que se declaren los textos de producto generados con IA.
- La guía remite a las secciones 4.6.5 y 4.6.6 de las Quality Rater Guidelines (contenido escalado y de bajo esfuerzo). Aclara que esas guías no influyen directamente en el ranking.

---

## 2. Sistemas: SpamBrain, contenido útil y updates 2024–2026

- **SpamBrain**: el sistema de IA de Google contra *"content and behaviors that violate our spam policies"* [11]. Desde diciembre de 2022 detecta *"both sites buying links, and sites used for the purpose of passing outgoing links"* y los **neutraliza**: los enlaces dejan de contar, sin que haya necesariamente una penalización [12]. La última cifra anual es de 2022: cinco veces más sitios spam detectados que en 2021 y 99 % de visitas "libres de spam" [ESTIMACIÓN autodeclarada][13]. **No encontré informes anuales de webspam posteriores.** En 2025 Google solo dijo que bloquea *"hundreds of millions"* de resultados fraudulentos al día [ESTIMACIÓN][14].
- **Sistema de contenido útil**: *"In March 2024, it evolved and became part of our core ranking systems"*. Ahora figura entre los sistemas retirados, junto a Panda y Penguin [11].

**Updates confirmados en el Search Status Dashboard** [DOC-PRIMARIO][2]:

| Año | Core | Spam |
|---|---|---|
| 2024 | marzo (45 días; integra helpful content), agosto (19 d), noviembre (23 d), diciembre (6 d) | marzo (15 d), junio (7 d), diciembre (7 d) |
| 2025 | marzo (14 d), junio (17 d), diciembre (18 d) | agosto (26 d) |
| 2026 | marzo (12 d), mayo (12 d), noviembre (14 d). El dashboard ya lista un "December 2026 core update" con fecha 24-11 [POR VERIFICAR] | marzo (19,5 h, el más rápido registrado), junio (2 d), agosto (2,7 d), septiembre (13,7 d) |

**Efectos medidos**
- **Google** dice que tras marzo de 2024 hay *"45% less low-quality, unoriginal content"*. La meta era 40 % [ESTIMACIÓN autodeclarada, sin método publicado][7]. Es la cifra más citada del periodo y nadie la ha auditado.
- **Bevendorff et al. (ECIR 2024)**: un año de seguimiento de 7 392 consultas de reseñas de productos en Google, Bing y DuckDuckGo. Las reseñas mejor posicionadas son mayoritariamente de afiliación y una parte importante es spam. Google rinde mejor que Bing y DuckDuckGo, pero los updates *"have only a temporary positive effect"* [MEDIDO][16].
- **Ahrefs (julio de 2026)**: SERPs de junio de 2026 analizados con su propio detector. 5,3 % del top 3 es 100 % IA y 82,2 % del top 3 tiene menos de 50 % de IA. El promedio de IA solo sube de 27,1 % en la posición 1 a 30,9 % en la 10. La indexación baja de 49,28 % (poca IA) a 40,35 % (mucha IA) [MEDIDO, correlacional; el detector lo vende Ahrefs][17].
- No encontré estudios independientes con metodología sobre los updates de spam de 2025–2026; solo hay lecturas de agencias [ANÉCDOTA][64].

---

## 3. La filtración del Content Warehouse API y el juicio *US v. Google*

**La filtración.** Son unas 2 500 páginas de documentación con 14 014 atributos. Se publicaron por error en `googleapis/elixir-google-api` el 27 de marzo de 2024 y se retiraron el 7 de mayo. Las difundieron Rand Fishkin (con la fuente Erfan Azimi) y Mike King [18][19]. Google confirmó que eran auténticas, pero pidió no hacer *"inaccurate assumptions… based on out-of-context, outdated, or incomplete information"* [21]. Son esquemas de datos, no código ejecutable: no traen pesos y algunos campos son obsoletos [18][19].

**Campos que verifiqué en el commit `e7e99f5`** [DOC-PRIMARIO][20]:
- `hostAge`: *"used in twiddler to sandbox fresh spam in serving time"*. Hay *sandbox*, pero para el spam nuevo, no para todo sitio nuevo. Que la edad del dominio cuente explica por qué existe la política de *expired domain abuse*.
- `spamrank`: *"the likelihood that this document links to known spammers"*.
- `IndexingDocjoinerAnchorSpamInfo`: un clasificador de anchor spam.
  - `phraseCount`: frases spam entre dominios únicos.
  - `phraseDays`: *"Over how many days 80% of these phrases were discovered"*.
  - `phraseRate`: tasa diaria de aparición.
  - `spamProbability`, `spamPenalty`.
  - Campos de fuentes de confianza: `trustedTarget`, `trustedMatching`.

  Combina velocidad, concentración de frases y comparación contra fuentes de confianza. Que se parezca a TrustRank es una interpretación mía.
- Puntajes por documento: `spambrainTotalDocSpamScore`, `spambrainDomainSitechunkData`, `KeywordStuffingScore`, `GibberishScore`, `SpamWordScore`, `IsAnchorBayesSpam` y `OriginalContentScore`.
- Señales de calidad: `siteAuthority` (*"applied in Qstar"*), `scamness`, `unauthoritativeScore`, `anchorMismatchDemotion`, `exactMatchDomainDemotion` y `pandaDemotion`.
- **NavBoost (`CrapsData`)**: `goodClicks`, `badClicks` y `lastLongestClicks`, con cortes por país, idioma y dispositivo. Tiene dos defensas contra clics falsos: `unscaledIpPriorBadFraction` (*"a prior based on IP address"*) y `voterTokenCount` (*"lower bound on the number of distinct users"*).

**El juicio.** Se confirmó que NavBoost usa clics y que guarda unos 13 meses de datos; antes de 2017 eran 18. Así lo respondieron Lehman (20 de septiembre de 2023) y Nayak. Nayak aclaró que NavBoost *"is not the only factor"* [DOC-PRIMARIO][22][24]. Una diapositiva interna de 2016 que se presentó como prueba dice que Google *"does not understand documents"* y que lo compensa observando a los usuarios [23]. Es la mejor fuente primaria para la tesis de que **la atención es la señal**. La decisión sobre remedios (2 de septiembre de 2025) obliga a compartir con competidores calificados datos de índice y de interacción, los que alimentan Glue y RankEmbed, pero no los modelos [25][26]. Según resúmenes, el índice guarda un **"spam score" por URL** [POR VERIFICAR en ECF 1435][26].

| Afirmación | Estado |
|---|---|
| Google usa clics (NavBoost) | **Confirmado** (testimonio y documentos) |
| Los clics se filtran contra manipulación | **Documentado**; eficacia desconocida |
| Existe una autoridad a nivel sitio | **Existe como campo**; cálculo y peso desconocidos |
| Hay sandbox para todo sitio nuevo | **Especulación**; el campo dice "fresh spam" |
| Se usan datos de Chrome para rankear | **Especulación** |
| La velocidad de anchors se usa contra link spam | **Muy probable** (hay un clasificador dedicado) |

---

## 4. Cómo se descubren las PBN y las granjas de enlaces

Mueller dice que las PBN *"are pretty obvious to the appropriate tools & basic scripts"* y que son *"just link schemes"* [OPINIÓN; fecha no confirmada][30]. Desde 2022 la respuesta por defecto de Google es neutralizarlas [12].

**Huellas descritas** (en términos de detección):
1. **Infraestructura**: misma IP, ASN o nameservers, mismos datos WHOIS/RDAP, registros en lote.
2. **Plantilla**: mismos CMS, tema o IDs de analytics y AdSense.
3. **Grafo**: subgrafos densos de interenlace y temas incoherentes con la historia del dominio.
4. **Anchors**: anchors exactos de intención comercial y picos de aparición, lo mismo que mide `AnchorSpamInfo` [20].

Search Engine Land resume que la clave es *"the cross-site footprint where much of the technical data on the sites are the same"* [31].

**Academia**
- **"Purchased Fame"** (Van Goethem, Miramirkhani, Joosen y Nikiforakis, AsiaCCS 2019): mapean el mercado de PBN y rastrean unos 50 000 sitios. Encuentran miles de sitios en PBN, en clústeres de unos pocos hasta cientos por operador [MEDIDO; cifras exactas POR VERIFICAR][27].
- **Clásicos**: TrustRank (2004, propaga confianza), SpamRank y Anti-TrustRank (propagan desconfianza) y métricas de grafo [28].
- **Reciente**: CMU IDeaS (2025) aplicó detección de comunidades a la red rusa "Pravda" y encontró clústeres *"suggestive of link farms"* [MEDIDO][29].
- **Hueco**: no encontré papers de 2023–2026 sobre detección de PBN con GNN en índices web.

---

## 5. Detección de texto generado por IA

**Clasificadores**
- **OpenAI** (2023): 26 % de verdaderos positivos y 9 % de falsos positivos; se retiró el 20 de julio de 2023 [32]. Hay un **mito** frecuente: llamar "precisión" al 26 %.
- **Liang et al.** (Patterns, 2023): siete detectores *"consistently misclassify non-native English writing samples as AI-generated"* [MEDIDO][33]. La cifra que suele circular es ~61 % de falsos positivos en ensayos TOEFL [POR VERIFICAR].
- **Paráfrasis**: DIPPER bajó la detección de DetectGPT de 70,3 % a 4,6 % con 1 % de falsos positivos [MEDIDO][35]. La paráfrasis recursiva degrada watermarks y clasificadores [34]. La defensa que se propone es la **recuperación**: que el proveedor del modelo guarde todo lo que generó [35].
- **RAID** (ACL 2024): 6 millones de textos, 11 modelos y 11 ataques. Los detectores fallan ante ataques, cambios de muestreo y modelos que no vieron en el entrenamiento [MEDIDO][36].
- **Implicación**: toda cifra de "% de la web hecha con IA" debe reportarse con la tasa de falsos positivos medida sobre texto humano anterior a 2022.

**Marcas de agua**
- Kirchenbauer et al. (2023) proponen la marca de "lista verde", que se detecta con una prueba estadística [37].
- **SynthID-Text** (Nature, 23 de octubre de 2024) se probó en unos 20 millones de respuestas de Gemini sin pérdida de calidad percibida. Google admite que funciona peor en textos cortos, reescritos, traducidos o factuales [38].
- **ETH** (diciembre de 2024): la marca se detecta desde fuera. Falsificarla cuesta trabajo (≈15 % de éxito) y borrarla es fácil (>90 %) [MEDIDO][39][40].
- **SynthID Detector**: abrió al público en octubre de 2026 y cubre imagen, video y audio de Google, OpenAI, NVIDIA y Kakao. No está claro si cubre texto [POR VERIFICAR][41].

**¿Google los usa para rankear?** No hay evidencia pública. La política castiga el propósito y la falta de valor, no el origen [1][5]. El único indicio es que en 2024 un perfil de LinkedIn de Search Quality mencionaba *"detection and treatment of AI-generated content"* [ANÉCDOTA][42]. Mi interpretación: con 5–10 % de falsos positivos, un detector de IA no sirve como penalización directa a escala web. Es más plausible que sea una característica más dentro de SpamBrain para detectar escala.

---

## 6. Detección de bots en la web

- **Motores de Cloudflare** [DOC-PRIMARIO][43]:
  - heurísticas contra una base de huellas maliciosas;
  - JavaScript invisible que delata navegadores *headless*;
  - ML con *"headers, session characteristics, and browser signals"*, que da un puntaje de 1 a 99 y es el motor que más detecta;
  - una cookie de sesión que suaviza el puntaje.
- **JA3/JA4**: huella del *handshake* TLS. Los **JA4 Signals** suman estadísticas por hora: ratios HTTP/2–3, IPs y rutas. Tienen colisiones, sobre todo en apps móviles [44].
- **Turnstile**: desafíos invisibles (prueba de trabajo, prueba de espacio, sondeo de APIs, rarezas del navegador) cuya dificultad se ajusta a cada visitante [45].
- **Caso Perplexity (4 de agosto de 2025)**: Cloudflare creó dominios trampa con `robots.txt` que bloqueaba todo. Tras el bloqueo apareció tráfico con user agent de Chrome para macOS e IPs y ASN rotativos: 3–6 millones de peticiones al día, frente a 20–25 millones del agente declarado. Cloudflare lo identificó *"using a combination of machine learning and network signals"*. ChatGPT-User respetó el bloqueo. Perplexity respondió que se trataba de peticiones iniciadas por usuarios [MEDIDO por parte interesada][46].
- **CAPTCHAs**: un modelo YOLO resolvió 100 % de los reCAPTCHAv2. El estudio concluye que reCAPTCHAv2 *"is heavily based on cookie and browser history data"* [MEDIDO][52]. Un estudio de 13 meses con más de 3 600 usuarios confirma que los desafíos de imágenes molestan [53].
- **Identidad criptográfica**:
  - El borrador IETF `webbotauth-httpsig-protocol-01` (29 de octubre de 2026) define firmas HTTP, el encabezado `Signature-Agent` y un directorio de llaves JWKS. Una firma sin verificar *"is a claim rather than an identity"* y no impide el *replay* [48].
  - Los "signed agents" de Cloudflare (agosto de 2025) arrancaron con ChatGPT agent, Goose, Browserbase y Anchor [47].
  - Google verifica Googlebot con DNS inverso y directo y publica listas de IPs [49]. OpenAI publica las IPs de OAI-SearchBot, GPTBot, ChatGPT-User y del nuevo **OAI-AdsBot**, que revisa los anuncios de ChatGPT [50].
  - **Límite**: la identidad criptográfica identifica a los bots que cooperan, no a los maliciosos.
- **Volumen**: según Imperva, 53 % del tráfico de 2025 fue automatizado y 47 % humano [ESTIMACIÓN de proveedor; el desglose 40 % malos y 13 % buenos está POR VERIFICAR][51].

---

## 7. Comportamiento coordinado inauténtico en redes

- **Meta**:
  - Su reporte de la segunda mitad de 2026 dice que la IA aparece en *"virtually every"* red de comportamiento inauténtico coordinado que desmantela.
  - Casos: una red iraní que usaba proxies de EE. UU. y Canadá y se hacía pasar por activistas (35 cuentas, más de 79 000 seguidores) y Doppelganger, de origen ruso, con contenido hecho con IA.
  - Detección: Meta cita *"proactive internal detection"* y *"automated detection and campaign-specific defenses"*.
  - Fraude: 65 millones de anuncios estafa retirados, 94 % antes de que alguien los reportara [ESTIMACIÓN autodeclarada][55][54].
  - Meta aplica sus reglas por comportamiento (cuentas falsas, coordinación, origen oculto), no por contenido. Esa es la línea de sus reportes; no releí la definición literal.
- **OpenAI** usa *"AI as a force multiplier for our expert investigative teams"* contra operaciones de influencia [56].
- **Reddit (abril de 2025)**: investigadores que dijeron ser de la Universidad de Zúrich publicaron más de 1 700 comentarios de IA en r/changemyview con personajes inventados y respuestas personalizadas. Nadie lo detectó hasta que lo confesaron. Reddit anunció acciones legales [57].
- **X**: no pude verificar los efectos de "About this account" (finales de 2025) [POR VERIFICAR].
- **Nadie publica** cuántas redes se le escapan ni cuánto tarda en detectarlas.

---

## 8. Cómo filtran fuentes los motores de IA

- **Google AI Overviews y AI Mode**: para ser fuente basta con que la página esté *"indexed and eligible to be shown in Google Search with a snippet. There are no additional technical requirements"*. Usan *query fan-out* y *"may use different models and techniques"* [58]. Tras el episodio de "pegamento en la pizza" (mayo de 2024), Google detecta mejor las consultas sin sentido, usa menos sátira y menos contenido de foros, y restringe noticias y salud. Atribuyó el fallo a los *"data voids"* [59]. Desde mayo de 2026 las respuestas de IA quedan bajo las políticas de spam [3].
- **ChatGPT search y Perplexity**: la documentación pública solo explica cómo entrar o salir (robots.txt y OAI-SearchBot). No describe filtros de calidad [50].
- **Evidencia de manipulación**:
  - GEO (2023) formaliza la optimización para motores generativos [60].
  - Una *"strategic text sequence"* en la página de un producto lo sube a recomendación principal [MEDIDO][61].
  - Los *Preference Manipulation Attacks* funcionaron en Bing y Perplexity en producción. Crean un **dilema del prisionero**: todos tienen incentivo para atacar y la calidad empeora para todos [MEDIDO][62].
  - Un preprint de Cornell Tech (2026) halló que unas 13 palabras sembradas meten una entidad en 38–51 % de los reportes de agentes de investigación [MEDIDO en simulación][64].
  - NewsGuard: la red Pravda publicó 3,6 millones de artículos en 2024 y diez chatbots repitieron sus narrativas 33 % de las veces [MEDIDO con protocolo propio; detalles POR VERIFICAR][63].
- **Conclusión**: los motores de IA heredan las defensas del buscador, pero el ataque ya no busca rankear una página. Busca que una afirmación aparezca muchas veces en las fuentes que lee el modelo. Las huellas de red del §4 sirven para detectar ese "consenso fabricado".

---

## 9. Tabla: señal → quién la usa → cómo se detecta → qué tan robusta → fuente

| Señal | Quién la usa | Cómo se detecta | Robustez (mi juicio a partir de las fuentes) | Fuente |
|---|---|---|---|---|
| Picos y velocidad de anchor text spam | Google | Clasificador de frases spam en anchors, días para descubrir 80 %, tasa diaria, comparación con fuentes confiables | Alta contra campañas masivas y rápidas; baja contra enlaces lentos o editoriales comprados | [20][19] |
| Enlazar a spammers conocidos (`spamrank`) | Google; académicos (Anti-TrustRank) | Desconfianza propagada en el grafo | Alta para redes que se enlazan entre sí; depende del conjunto semilla | [20][28] |
| Compra o venta de enlaces | Google SpamBrain (desde dic. 2022) | ML sobre comprador y sitio que pasa enlaces → neutralización | Media; el efecto es invisible (el enlace solo deja de contar) | [12] |
| Huella de PBN (IP/ASN, NS, WHOIS, plantilla, IDs de analytics, interenlaces) | Google, herramientas SEO, investigadores | Agrupamiento por atributos compartidos y comunidades en el grafo | Media: los operadores sofisticados diversifican, pero el costo sube | [27][29][30][31] |
| Edad del host (`hostAge`) | Google | Primera fecha vista del host → sandbox de spam fresco | Débil contra dominios expirados; por eso existe una política aparte | [20][1] |
| Cambio brusco de tema u operador de un dominio | Google (política *expired domain abuse*) | Revisión humana y probablemente ML [inferencia] | Media | [1][6] |
| Contenido de terceros en un sitio fuerte | Google, acciones manuales | Revisión humana; desde el 30 de agosto de 2026 sin efecto en resultados del EEE | Alta precisión, baja escala; ahora depende de la región | [8][9] |
| Contenido escalado (poca originalidad, galimatías, keyword stuffing) | Google SpamBrain + manual | Puntajes por documento y por sección del sitio | Media; el texto de LLM esquiva los detectores clásicos de galimatías | [20][1][17] |
| Clics y satisfacción (NavBoost) | Google | 13 meses de clics buenos, malos y "last longest", filtrados (squashing, prior por IP, mínimo de usuarios distintos) | Alta contra bots simples; desconocida contra granjas de clics con IPs residenciales | [20][22] |
| Clasificador de texto IA | Editores, universidades, herramientas SEO; Google no lo ha confirmado | Modelos supervisados o *zero-shot* sobre perplejidad y estilo | **Baja**: paráfrasis, sesgo contra hablantes no nativos, modelos no vistos | [32][33][35][36] |
| Marca de agua (SynthID-Text) | Google (texto de Gemini), detector público desde oct. 2026 | Prueba estadística con llave | Difícil de falsificar, **fácil de borrar** (>90 %); solo cubre a quien marca | [38][39][41] |
| Huella TLS (JA3/JA4) y JA4 Signals | Cloudflare, otros CDN y WAF | Handshake TLS y estadísticas por hora | Media: hay clientes que imitan navegadores; muchas colisiones | [44] |
| Puntaje de bot por ML y detección de *headless* | Cloudflare Bot Management | Encabezados, sesión, señales del navegador, JS invisible | Alta en agregado (caso Perplexity) | [43][46] |
| Desafío invisible (Turnstile) / reCAPTCHA | Cloudflare, Google | PoW, PoSpace, sondeo de APIs, cookies e historial | Imagen: **rota** (100 % con YOLO); la reputación de cookies sigue funcionando | [45][52] |
| Identidad criptográfica del bot | IETF Web Bot Auth, Cloudflare signed agents, DNS inverso de Googlebot, listas de IPs de OpenAI | Firma HTTP o DNS/IP verificables | Alta para identificar a los buenos; **no detecta a los malos** | [47][48][49][50] |
| Comportamiento coordinado inauténtico | Meta, OpenAI, plataformas | Investigación más detección automatizada de infraestructura (proxies, cuentas falsas, coordinación) | Alta contra redes grandes; operaciones chicas y personalizadas se escapan (Zúrich) | [55][56][57] |
| Fuente elegible para respuesta de IA | Google AIO/AI Mode; OpenAI y Perplexity sin datos | Indexación, snippet y políticas de spam; filtros de UGC, sátira y consultas sin sentido | **Baja/desconocida**: pocas palabras sembradas cambian la salida | [58][59][61][62][64] |

---

## Ángulos de proyecto que detecté

1. **Experimento natural EEE frente a EE. UU. sobre *site reputation abuse*.** Desde el 30 de agosto de 2026 la misma acción manual tiene efectos distintos según la región [9]. La idea: un pipeline que pida SERPs geolocalizadas por API para consultas de cupones, de "best X" y de reseñas, antes y después de esa fecha, y que estime con diferencias en diferencias cuánta visibilidad recuperan en Europa las secciones parásito. Usa APIs, tareas programadas y almacenamiento, y pone a prueba la tesis directamente: la distribución decide quién gana la atención.
2. **Observatorio de "consenso fabricado" en respuestas de IA.** Recolectar las fuentes que citan AI Overviews y AI Mode, ChatGPT search y Perplexity para un panel de consultas comerciales. Enriquecer cada dominio con huellas (RDAP, NS, ASN, IDs de analytics, plantilla, interenlaces) y agruparlos para encontrar redes. Repetir después de cada update de spam de 2026 para medir si la política del 15 de mayo cambió algo.
3. **Laboratorio de bots del lado del servidor.** Montar sitios trampa en contenedores, con distintos robots.txt, que registren JA4, user agents, firmas de Web Bot Auth y si cada visitante cumple robots.txt. Es una réplica a pequeña escala del experimento de Cloudflare [46] y sirve para medir el "internet muerto" desde el servidor.
4. **Banco de pruebas de detectores con su tasa de error.** Medir varios detectores de texto IA con texto humano anterior a 2022 (Common Crawl o Wayback) y con páginas actuales del SERP, para publicar cifras de "% IA" con intervalos honestos [17][36].
5. **Mapa de lo confirmado y lo especulado sobre Google.** Un grafo que conecte los atributos de la filtración con las políticas públicas, el testimonio del juicio y los updates observados.
6. **Simulación multiagente de distribución frente a detección.** Productores honestos, escaladores con IA y redes, un detector con las tasas de error de la literatura y un motor que reparte la atención. Sirve para ver cuándo gana el contenido sintético aunque el detector sea bueno: el dilema del prisionero de [62].

---

## Huecos y preguntas abiertas

- **No hay métricas oficiales de spam desde 2022**: Google no ha publicado informes anuales de webspam desde entonces, y el "45 %" no tiene método. Fuera de Bevendorff et al., casi nadie mide de forma independiente.
- **Cómo se aplica la regla del 15 de mayo de 2026**: no hay casos públicos de acciones manuales por "manipular respuestas de IA".
- **Si Google usa detectores de IA y para qué**: solo hay un indicio de LinkedIn [42].
- **El "spam score" por URL en los remedios del juicio**: falta confirmarlo en la opinión ECF 1435. Si los competidores lo reciben, sería un dataset sin precedentes.
- **La divergencia regional de la política** (EEE frente al resto) no se ha medido, y no se sabe si se extenderá a otras políticas.
- **Cómo filtran fuentes ChatGPT search y Perplexity**: no hay documentación. ¿Dependen del índice y las señales de Bing?
- **Las plataformas sociales** no publican falsos negativos ni tiempos de detección.
- **Pendientes por el límite de búsquedas**:
  - "About this account" de X;
  - los planes de verificación humana de Reddit;
  - la prueba de The Guardian (diciembre de 2024) con texto oculto que manipuló ChatGPT search;
  - si las guías de Bing tratan la inyección de *prompts* como abuso;
  - las cifras exactas de Liang, de "Purchased Fame" y de Imperva.
- **Datos poco usados**:
  - el commit `e7e99f5`, que se puede analizar con código;
  - el historial del Search Status Dashboard, útil para estudios de evento;
  - Cloudflare Radar (bots y agentes firmados);
  - los PDFs de amenazas de Meta y OpenAI, que traen indicadores de infraestructura.
- **Pregunta de fondo**: si las firmas y las marcas de agua solo identifican a quien coopera, ¿la web va hacia una lista blanca donde solo cuenta lo firmado? En ese mundo, ¿quién controla la distribución?

---

## Fuentes

1. Google Search Central, "Spam policies for Google web search" (consultado el 25-11-2026). https://developers.google.com/search/docs/essentials/spam-policies
2. Google Search Status Dashboard, historial de incidentes de ranking (consultado el 25-11-2026). https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history
3. Search Engine Roundtable, "Google: Spam Policies Apply To AI Responses (AI Overviews & AI Mode)" (15-05-2026). https://www.seroundtable.com/google-spam-policies-apply-ai-responses-41331.html
4. Search Engine Land, "Google updates search spam policies to clarify it applies to generative AI responses" (05-2026; no se pudo leer, 403). https://searchengineland.com/google-updates-search-spam-policies-to-clarify-it-applies-to-generative-ai-responses-477657
5. Google Search Central, "Google Search's guidance on using generative AI content on your website" (consultado el 25-11-2026). https://developers.google.com/search/docs/fundamentals/using-gen-ai-content
6. Google Search Central Blog, "What web creators should know about our March 2024 core update and new spam policies" (05-03-2024). https://developers.google.com/search/blog/2024/03/core-update-spam-policies
7. Google (E. Tucker), "New ways we're tackling spammy, low-quality content on Search" (05-03-2024; nota del 26-04-2024). https://blog.google/products/search/google-search-update-march-2024/
8. Google Search Central Blog, "Updating our site reputation abuse policy" (19-11-2024; act. 06-12-2024 y 21-01-2025). https://developers.google.com/search/blog/2024/11/site-reputation-abuse
9. Google Search Central Blog, "Update to the Site Reputation Policy" (28-08-2026). https://developers.google.com/search/blog/2026/08/update-site-reputation-policy
10. Comisión Europea, "Commission opens investigation into potential Digital Markets Act breach by Google in demoting media publishers' content" (13-11-2025). https://digital-markets-act.ec.europa.eu/commission-opens-investigation-potential-digital-markets-act-breach-google-demoting-media-publishers-2025-11-13_en
11. Google Search Central, "A guide to Google Search ranking systems" (consultado el 25-11-2026). https://developers.google.com/search/docs/appearance/ranking-systems-guide
12. Google Search Central Blog, "December 2022 link spam update" (14-12-2022). https://developers.google.com/search/blog/2022/12/december-22-link-spam-update
13. Google Search Central Blog, "How we fought spam on Google Search in 2022" (04-2023). https://developers.google.com/search/blog/2023/04/webspam-report-2022
14. Google (P. Parakh), "Fighting scams on Search" (08-05-2025). https://blog.google/products/search/fighting-scams-on-search-report/
15. Search Engine Journal, "Google's March 2024 Core Update Impact: Hundreds Of Websites Deindexed" (03-2024); Originality.ai, estudio de acciones manuales (03-2024). https://www.searchenginejournal.com/googles-march-2024-core-update-impact-hundreds-of-websites-deindexed/510981/ · https://originality.ai/blog/google-march-2024-manual-action-ai-update-list
16. Bevendorff, Wiegmann, Potthast y Stein, "Is Google Getting Worse? A Longitudinal Investigation of SEO Spam in Search Engines", ECIR 2024, pp. 56–71. https://dblp.org/rec/conf/ecir/BevendorffWPS24.html · PDF: https://gwern.net/doc/technology/google/2024-bevendorff.pdf
17. Ahrefs, "Google Doesn't Punish AI Content; It Punishes Bad Content" (27-07-2026; datos de 06-2026). https://ahrefs.com/blog/google-doesnt-punish-ai-content/
18. R. Fishkin (SparkToro), "An Anonymous Source Shared Thousands of Leaked Google Search API Documents with Me…" (28-05-2024). https://sparktoro.com/blog/an-anonymous-source-shared-thousands-of-leaked-google-search-api-documents-with-me-everyone-in-seo-should-see-them/
19. M. King (iPullRank), "Secrets from the Algorithm: Google Search's Internal Engineering Documentation Has Leaked" (27-05-2024). https://ipullrank.com/google-algo-leak
20. GitHub, `googleapis/elixir-google-api`, commit `e7e99f57fa01f56ea6cdb2e40fc2faa25c6351fb` (27-03-2024): `per_doc_data.ex`, `compressed_quality_signals.ex`, `indexing_docjoiner_anchor_spam_info.ex`, `quality_navboost_craps_craps_data.ex`. https://github.com/googleapis/elixir-google-api/tree/e7e99f57fa01f56ea6cdb2e40fc2faa25c6351fb/clients/content_warehouse/lib/google_api/content_warehouse/v1/model
21. The Register, "Google confirms internal search documents are genuine" (29-05-2024). https://www.theregister.com/2024/05/29/internal_google_search_documents/
22. Search Engine Land, "How Google Search and ranking works, according to Google's Pandu Nayak" (11-2023). https://searchengineland.com/how-google-search-ranking-works-pandu-nayak-435395
23. Search Engine Land, "7 must-see Google Search ranking documents in antitrust trial exhibits" (11-2023); prueba del DOJ GOOG-DOJ-08488905. https://searchengineland.com/google-search-ranking-documents-434141 · https://www.justice.gov/d9/2023-11/417516.pdf
24. DOJ, "U.S. and Plaintiff States v. Google LLC [2020] – Trial Exhibits". https://www.justice.gov/atr/us-and-plaintiff-states-v-google-llc-2020-trial-exhibits
25. PPC Land, "Google's RankEmbed system forced to share secrets in antitrust remedy" (04-09-2025). https://ppc.land/googles-rankembed-system-forced-to-share-secrets-in-antitrust-remedy/
26. iPullRank, "Is Google Still Poised to Win the AI Race? Impacts of the Antitrust Trial Remedies" (05-09-2025). https://ipullrank.com/impacts-of-google-antitrust-remedies
27. Van Goethem, Miramirkhani, Joosen y Nikiforakis, "Purchased Fame: Exploring the Ecosystem of Private Blog Networks", AsiaCCS 2019, DOI 10.1145/3321705.3329830. https://www.securitee.org/files/backlinks-asiaccs2019.pdf
28. Spirin y Han, "A Survey on Web Spam Detection Methods: Taxonomy" (2012). https://arxiv.org/abs/1210.3131
29. CMU IDeaS, blog de Williams sobre enlaces manipulados y la red Pravda (2025). https://www.cmu.edu/ideas-social-cybersecurity/blog-posts/blog-williams-manipulatedweblinks.html
30. Search Engine Roundtable, "Google: PBNs Are Pretty Obvious" (fecha no confirmada). https://www.seroundtable.com/google-pbns-are-pretty-obvious-31426.html
31. Search Engine Land, "What are PBNs? Risks, rewards & SEO implications explained" (consultado el 25-11-2026). https://searchengineland.com/guide/private-blog-networks
32. OpenAI, "New AI classifier for indicating AI-written text" (31-01-2023; nota de retiro del 20-07-2023). https://openai.com/blog/new-ai-classifier-for-indicating-ai-written-text/
33. Liang, Yuksekgonul, Mao, Wu y Zou, "GPT detectors are biased against non-native English writers", Patterns (2023). https://arxiv.org/abs/2304.02819
34. Sadasivan et al., "Can AI-Generated Text be Reliably Detected?" (03-2023). https://arxiv.org/abs/2303.11156
35. Krishna et al., "Paraphrasing evades detectors of AI-generated text, but retrieval is an effective defense" (03-2023). https://arxiv.org/abs/2303.13408
36. Dugan et al., "RAID: A Shared Benchmark for Robust Evaluation of Machine-Generated Text Detectors", ACL 2024. https://arxiv.org/abs/2405.07940
37. Kirchenbauer et al., "A Watermark for Large Language Models" (01-2023). https://arxiv.org/abs/2301.10226
38. Dathathri et al., "Scalable watermarking for identifying large language model outputs", Nature (23-10-2024); Axios (24-10-2024). https://www.nature.com/articles/s41586-024-08025-4 · https://www.axios.com/2024/10/24/google-deepmind-ai-text-watermarking-tool
39. Jovanović, Gloaguen y Vechev (ETH SRI Lab), "Probing Google DeepMind's SynthID-Text Watermark" (20-12-2024). https://eth-sri.github.io/blog/probingsynthid
40. Gloaguen et al., "Black-Box Detection of Language Model Watermarks" (05-2024). https://arxiv.org/abs/2405.20777
41. Google, "SynthID Detector — a new portal to help identify AI-generated content" (05-2025); PPC Land sobre la apertura pública (10-2026). https://blog.google/technology/ai/google-synthid-ai-content-detector/ · https://ppc.land/googles-synthid-detector-gains-public-access-and-covers-4-companies/
42. Search Engine Roundtable, "Google Search Quality Analyst Detects & Treats AI-Generated Content" (11-2024). https://www.seroundtable.com/google-chris-nelson-detects-treats-ai-generated-content-38760.html
43. Cloudflare Docs, "Bot detection engines" (consultado el 25-11-2026). https://developers.cloudflare.com/bots/concepts/bot-detection-engines/
44. Cloudflare Docs, "JA3/JA4 fingerprint" (consultado el 25-11-2026). https://developers.cloudflare.com/bots/additional-configurations/ja3-ja4-fingerprint/
45. Cloudflare Docs, "Turnstile" (consultado el 25-11-2026). https://developers.cloudflare.com/turnstile/
46. Cloudflare Blog, "Perplexity is using stealth, undeclared crawlers to evade website no-crawl directives" (04-08-2025). https://blog.cloudflare.com/perplexity-is-using-stealth-undeclared-crawlers-to-evade-website-no-crawl-directives/
47. Cloudflare Blog, "The age of agents: cryptographically recognizing agent traffic" (28-08-2025). https://blog.cloudflare.com/signed-agents/
48. IETF, `draft-ietf-webbotauth-httpsig-protocol-01`, "HTTP Message Signatures for Bots" (29-10-2026). https://datatracker.ietf.org/doc/draft-ietf-webbotauth-httpsig-protocol/
49. Google Search Central, "Verifying Googlebot and other Google crawlers" (consultado el 25-11-2026). https://developers.google.com/search/docs/crawling-indexing/verifying-googlebot
50. OpenAI, "Overview of OpenAI Crawlers" (consultado el 25-11-2026). https://developers.openai.com/api/docs/bots
51. Imperva/Thales, "Bad Bot Report 2026: Bots in the Agentic Age" (29-04-2026); Help Net Security (30-04-2026). https://www.imperva.com/blog/bad-bot-report-2026-bots-agentic-age/ · https://www.helpnetsecurity.com/2026/04/30/thales-ai-driven-bot-traffic-rise-report/
52. Plesner, Vontobel y Wattenhofer, "Breaking reCAPTCHAv2" (13-09-2024). https://arxiv.org/abs/2409.08831
53. Searles, Prapty y Tsudik, "Dazed & Confused: A Large-Scale Real-World User Study of reCAPTCHAv2" (11-2023). https://arxiv.org/abs/2311.10911
54. Meta, "Meta's threat disruptions", índice de reportes (consultado el 25-11-2026). https://transparency.meta.com/metasecurity/threat-reporting/
55. Meta, "Integrity Reports, H2 2026" (08-2026). https://transparency.meta.com/reports/integrity-reports-h2-2026/
56. OpenAI, "Disrupting malicious uses of AI: June 2025" (05-06-2025). https://openai.com/global-affairs/disrupting-malicious-uses-of-ai-june-2025/
57. 404 Media, "Researchers Secretly Ran a Massive, Unauthorized AI Persuasion Experiment on Reddit Users" (28-04-2025). https://www.404media.co/researchers-secretly-ran-a-massive-unauthorized-ai-persuasion-experiment-on-reddit-users/
58. Google Search Central, "AI features and your website" (consultado el 25-11-2026). https://developers.google.com/search/docs/appearance/ai-features
59. Google (L. Reid), "AI Overviews: About last week" (30-05-2024). https://blog.google/products/search/ai-overviews-update-may-2024/
60. Aggarwal et al., "GEO: Generative Engine Optimization" (11-2023; KDD 2024). https://arxiv.org/abs/2311.09735
61. Kumar y Lakkaraju, "Manipulating Large Language Models to Increase Product Visibility" (04-2024). https://arxiv.org/abs/2404.07981
62. Nestaas, Debenedetti y Tramèr, "Adversarial Search Engine Optimization for Large Language Models" (06-2024). https://arxiv.org/abs/2406.18382
63. NewsGuard, "A well-funded Moscow-based global 'news' network has infected Western artificial intelligence tools…" (06-03-2025). https://www.newsguardtech.com/special-reports/moscow-based-global-news-network-infected-western-artificial-intelligence-russian-propaganda/
64. Search Engine Journal, "Google's Spam Update Now Reaches AI Answers; Enforcement Is Hard" (27-06-2026). https://searchenginejournal.com/googles-spam-update-now-reaches-ai-answers-enforcement-is-hard/580535
65. ITIF, "Google's Spam Policy Change Shows the Costs of DMA Compliance" (03-09-2026). https://itif.org/publications/2026/09/03/googles-spam-policy-change-shows-the-costs-of-dma-compliance/
66. Search Engine Journal, cobertura de acciones manuales por site reputation abuse (CNN, USA Today, LA Times) (11-2024); Search Engine Land (11-2024). https://searchenginejournal.com/google-strengthens-policy-against-site-reputation-abuse/533018/ · https://searchengineland.com/google-site-reputation-abuse-policy-now-includes-first-party-involvement-or-oversight-of-content-448432

---

## Verificación independiente

*Verificación hecha el 25-11-2026 por otro agente. Se leyeron las fuentes primarias (blog de Google, Search Central y su registro de cambios, GitHub, exhibits del DOJ, Nature, arXiv, Cloudflare, Imperva y la Comisión Europea) y una segunda fuente cuando fue posible. El presupuesto de búsquedas web se agotó a mitad de la verificación; lo que no se pudo cerrar se indica.*

| # | Afirmación | Veredicto | Detalle | Fuente |
|---|---|---|---|---|
| 1 | Google: *"45% less low-quality, unoriginal content"*; la meta era 40 %; cifra autodeclarada sin metodología | **Confirmado** | Texto literal en el post de Elizabeth Tucker (05-03-2024): la meta era reducir ese contenido *"by 40%"* y la nota del 26-04-2024 dice *"45% less low-quality, unoriginal content in search results"*. El post no da método ni muestra. La etiqueta de cifra autodeclarada es correcta. | https://blog.google/products/search/google-search-update-march-2024/ |
| 2 | 15-05-2026: las políticas de spam incluyen *"attempting to manipulate generative AI responses in Google Search"* | **Confirmado** | La frase está hoy en la página de políticas. El registro oficial de cambios de la documentación lo fecha el 15 de mayo (*"Clarifying that spam policies apply to generative AI responses in Google Search"*). SER (15-05-2026) coincide. | https://developers.google.com/search/docs/essentials/spam-policies · https://developers.google.com/search/updates · https://www.seroundtable.com/google-spam-policies-apply-ai-responses-41331.html |
| 3 | Desde el 30-08-2026 una acción manual por *site reputation abuse* no afecta los resultados en el EEE; fuera sí. Siguió a la investigación DMA del 13-11-2025 | **Confirmado, con matiz** | Post del 28-08-2026 (Google Search Quality team): *"For users inside the EEA, the impact of the manual action won't apply"*. Fuera del EEE la acción afecta *"the portion of the site affected"*. Google no menciona la investigación; dice *"Following discussion with the European Commission"*. La CE abrió el procedimiento el 13-11-2025 contra esa misma política, así que el vínculo es una inferencia razonable, no una cita. | https://developers.google.com/search/blog/2026/08/update-site-reputation-policy · https://digital-markets-act.ec.europa.eu/commission-opens-investigation-potential-digital-markets-act-breach-google-demoting-media-publishers-2025-11-13_en |
| 4 | Filtración: más de 2 500 páginas y 14 014 atributos; en GitHub del 27-03 al 07-05-2024; Google confirmó que era auténtica | **Corregido (fuente)** | Las cifras y fechas son correctas: SparkToro dice *"more than 2,500 pages"* y *"14,014 attributes"*, iPullRank cuenta 2 596 módulos y el commit `e7e99f5` está fechado el 2024-03-27 a las 13:20 UTC. Pero la fuente [21] no sirve: el artículo de The Register se titula "Google's technical info about search ranking leaks online" y no dice que Google confirmara nada, solo cita la advertencia sobre *"inaccurate assumptions"*. La confirmación la publicó The Verge (Mia Sato, 29-05-2024, "Google confirms the leaked Search documents are real", portavoz Davis Thompson). Es implícita: Google no usó la palabra "auténtico". | https://sparktoro.com/blog/an-anonymous-source-shared-thousands-of-leaked-google-search-api-documents-with-me-everyone-in-seo-should-see-them/ · https://www.theverge.com/2024/5/29/24167407/google-search-algorithm-documents-leak-confirmation |
| 5 | `hostAge`: *"used in twiddler to sandbox fresh spam in serving time"*; `spamrank`: *"the likelihood that this document links to known spammers"* | **Confirmado** | Texto literal en `per_doc_data.ex` del commit `e7e99f5`: *"These data are used in twiddler to sandbox fresh spam in serving time"* y *"The spamrank measures the likelihood that this document links to known spammers. Its value is between 0 and 65535."* | https://github.com/googleapis/elixir-google-api/tree/e7e99f57fa01f56ea6cdb2e40fc2faa25c6351fb/clients/content_warehouse/lib/google_api/content_warehouse/v1/model |
| 6 | NavBoost usa ~13 meses de clics (18 antes de 2017), según Lehman (20-09-2023) y Nayak | **Confirmado** | Lámina del DOJ PXRD016. Pregunta: *"Navboost trains on about 13 months of user data; right?"* Respuesta de Lehman: *"That is my understanding"* (testimonio del 20-09-2023 PM, 1805:6-13). Lehman añade que NavBoost *"is not a machine learning system. It's just a big table"*. Los 18 meses antes de 2017 vienen del resumen que hace SEL del testimonio de Nayak (octubre de 2023). Corrección menor: el artículo de SEL es de Danny Goodwin y se publicó el 05-12-2023, no en 11-2023. No encontré ahí la frase *"is not the only factor"*. | https://www.justice.gov/media/1398886/dl · https://searchengineland.com/how-google-search-ranking-works-pandu-nayak-435395 |
| 7 | Diapositiva interna (Search All Hands, Q4 2016): Google *"does not understand documents"* y lo compensa observando usuarios (*"we fake it"*) | **Confirmado** | El DOJ lista el exhibit UPX0203 como "Google presentation: Q4 Search All Hands (Dec. 8, 2016)". La lámina está en la sección Ranking, a cargo de Eric Lehman, y dice: *"We do not understand documents. We fake it."* y *"So we watch how people react to documents and memorize their responses."* Corrección menor: esa lámina lleva el Bates GOOG-DOJ-08488906; la 08488905 es la anterior. | https://www.justice.gov/d9/2023-11/417516.pdf · https://www.justice.gov/atr/us-and-plaintiff-states-v-google-llc-2020-trial-exhibits |
| 8 | Clasificador de OpenAI: 26 % de verdaderos positivos y 9 % de falsos positivos; retirado el 20-07-2023 | **Confirmado** | Texto literal: *"correctly identifies 26% of AI-written text (true positives)"* y *"incorrectly labeling human-written text as AI-written 9% of the time (false positives)"*. Nota de retiro: *"As of July 20, 2023, the AI classifier is no longer available due to its low rate of accuracy"*. El 26 % es sensibilidad (*recall*), no precisión. | https://openai.com/blog/new-ai-classifier-for-indicating-ai-written-text/ |
| 9 | SynthID-Text se probó en ~20 millones de respuestas de Gemini; ETH le borró la marca en más de 90 % de los casos; falsificarla tuvo ≈15 % de éxito | **Corregido (falta contexto)** | **Nature** (Dathathri et al., 23-10-2024): fueron ~20 M respuestas con y sin marca. El experimento en vivo midió la calidad con los pulgares de los usuarios, no la detección. **ETH** (Jovanović, Gloaguen y Vechev, 20-12-2024) no atacó Gemini: usó Llama2-7B con la implementación abierta de SynthID-Text, y en la API de Gemini 1.5 no halló *"reliable evidence of a watermark"*. **Borrado:** más de 90 % con el parafraseador DIPPER sobre los componentes de SynthID y casi 100 % si antes roban la marca; cuenta como éxito una paráfrasis de buena calidad que el detector no marca con FPR de 10⁻³. **Falsificación:** 4 % con la configuración por defecto (30 000 consultas), 15 % solo al triplicar a 90 000 y 5 % con el detector bayesiano. Citar "≈15 %" sin esas condiciones sobrestima el riesgo. | https://www.nature.com/articles/s41586-024-08025-4 · https://eth-sri.github.io/blog/probingsynthid |
| 10 | Imperva 2026: 53 % automatizado en 2025 (51 % el año previo) y 47 % humano; el desglose 40 % malos y 13 % buenos viene de prensa | **Confirmado** | Blog de Imperva (Tim Chang, 29-04-2026): *"more than 53% of all web traffic in 2025, up from 51% the year before"* y *"Human activity has declined to just 47%"*. El blog no da desglose ni metodología. Help Net Security (30-04-2026) publica *"bad bots making up 40%"* y *"benign automation accounting for 13%"*, y advierte que la visibilidad se limita a clientes de IA detectables o declarados. El [POR VERIFICAR] del §6 se puede quitar si se cita a HNS para el desglose. | https://www.imperva.com/blog/bad-bot-report-2026-bots-agentic-age/ · https://www.helpnetsecurity.com/2026/04/30/thales-ai-driven-bot-traffic-rise-report/ |
| 11 | Perplexity: el crawler no declarado hacía 3-6 M de peticiones diarias frente a 20-25 M del agente declarado, en decenas de miles de dominios; se detectó con ML y señales de red | **Confirmado** | Tabla del post (04-08-2025). Agente declarado: `Perplexity-User/1.0`, *"20-25m daily requests"*. Crawler oculto: Chrome 124 en macOS, *"3-6m daily requests"*. El post dice *"observed across tens of thousands of domains"* y *"using a combination of machine learning and network signals"*. Es una medición de parte interesada. | https://blog.cloudflare.com/perplexity-is-using-stealth-undeclared-crawlers-to-evade-website-no-crawl-directives/ |
| 12 | Un modelo YOLO resolvió 100 % de los reCAPTCHAv2 de imagen (trabajos previos: 68-71 %); reCAPTCHAv2 se basa sobre todo en cookies e historial | **Confirmado** | Abstract (Plesner, Vontobel y Wattenhofer, 13-09-2024; COMPSAC 2024): *"we can solve 100% of the captchas, while previous work only solved 68-71%"* y *"evidence that reCAPTCHAv2 is heavily based on cookie and browser history data"*. El 100 % se refiere a los desafíos de imagen en su montaje experimental, no a evadir reCAPTCHA en general. | https://arxiv.org/abs/2409.08831 |

### Problemas generales

- **`voterTokenCount` está mal interpretado** (§3 y tabla del §9). La documentación del campo dice *"a lower bound on the number of distinct users that contributed to the entry, used for privacy-related filtering"*: es un filtro de privacidad, no una defensa contra clics falsos. `unscaledIpPriorBadFraction` (*"Used to assign a prior based on IP address"*) sí apoya que existe un prior por IP, pero que sirva contra el fraude es interpretación.
- **Cita entre comillas que no es literal** (§1.1): *"search integrity"* no aparece en el post de Google. El texto dice *"an overbroad application of the DMA could prevent us from addressing real threats to the integrity of our search results"*.
- **La fuente [21] tiene mal el título y no respalda la afirmación** (fila 4). Hay que sustituirla por The Verge (29-05-2024).
- **Fechas y metadatos de fuentes**:
  - [22] es del 05-12-2023 (Danny Goodwin).
  - [23] corresponde al Bates GOOG-DOJ-08488906; la presentación es del 08-12-2016.
  - [55]: el reporte "H2 2026" de Meta está fechado el 16-10-2026, no en 08-2026, y casi todas sus métricas cubren el primer semestre de 2026. Por eso "su reporte de la segunda mitad de 2026" induce a error. El conteo de 35 cuentas cuadra (4 en Facebook y 31 en Instagram).
  - [48] se titula "HTTP Message Signatures for automated traffic" (Meunier, de Cloudflare, y Major, de Google). La revisión -01 del 29-10-2026 es correcta.
- **[POR VERIFICAR] que ya se pueden cerrar**:
  - Liang et al. sí reporta 61,22 % de falsos positivos promedio (7 detectores, 91 ensayos TOEFL; 97,8 % marcados por al menos uno).
  - El Search Status Dashboard sí lista el "December 2026 core update" con fecha 24-11-2026, y el spam update de marzo de 2026 duró 19 h 30 min.
  - El desglose 40/13 de Imperva viene de Help Net Security.
- **El preprint se cita de forma indirecta**: el de Cornell Tech (13 palabras, 38-51 %) solo aparece a través de SEJ [64] y falta la referencia primaria ("Deep-Research Agents Can Be Poisoned via User-Generated Content"). Además, [64] respalda afirmaciones distintas (cómo se aplicará la regla de mayo, el preprint, la falta de estudios), lo que dificulta rastrearlas.
- **Inferencias redactadas como explicación**: ninguna fuente dice que "que la edad del dominio cuente explica por qué existe la política de *expired domain abuse*" (§3). "Es un experimento natural que nadie ha medido" (En corto) es difícil de sostener cuando la búsqueda se interrumpió.
- **Ahrefs** [17]: la cifra de 5,3 % sí es del top 3 y las demás cifras coinciden. Aun así:
  - el detector es de Ahrefs y solo clasifica páginas de 350 palabras o más (unas 150 000 de 1 M en la muestra de SERPs);
  - la muestra de indexación sale de su propio crawler;
  - aun con poca IA, solo se indexa el 49 % de las páginas.
  La brecha de 9 puntos es correlacional.
- **Cifras autodeclaradas sin auditoría**: el 45 % de Google, el 99 % de visitas "libres de spam" de 2022 y los 65 M de anuncios con 94 % retirados de forma proactiva de Meta. Están bien etiquetadas, pero en la presentación conviene marcarlas como "dato de la empresa".
- **Huecos que siguen abiertos** por el límite de búsquedas, aquí y en el reporte:
  - las cifras exactas de "Purchased Fame";
  - si SynthID Detector cubre texto;
  - el "spam score" por URL en ECF 1435;
  - la frase de Nayak *"is not the only factor"*;
  - la fuente [4] (SEL, error 403).
