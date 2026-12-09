# Frente G: literatura académica (estado del arte)

Fecha de corte: 2026-11-25. Proyecto final de Fuentes de Datos (ITAM). Tema: teoría del internet muerto, SEO, inbound y distribución.

**Etiquetas de evidencia.** **MEDIDO**: dato con metodología explícita (observacional o experimento controlado). **ESTIMACIÓN**: cifra inferida con supuestos fuertes, por ejemplo un detector con error conocido, un panel pequeño o una extrapolación. **ANÉCDOTA/OPINIÓN**: caso aislado, *position paper* o declaración de empresa. **MITO/MAL ATRIBUIDO**: cifra que circula sin respaldo o con un significado distinto al original. **TEORÍA/SIM**: modelo formal o simulación. También se indica si el trabajo es *preprint* (sin revisión por pares) o tiene revisión (*peer-reviewed*).

**Cómo se buscó.** Usé la API de arXiv para obtener metadatos y abstracts de unos 110 IDs y para buscar por fecha los temas que más se mueven (GEO, prevalencia de texto IA, *model collapse*, bots con LLM). Complementé con búsqueda web de venues (ACL Anthology, USENIX, ICWSM/AAAI, Nature/Science/PNAS) y con resolución de DOIs vía doi.org y Crossref. No usé Scholar Gateway. La API de Semantic Scholar devolvió 429 (límite de tasa) y el presupuesto de búsquedas web se agotó al final de la sesión. Por eso hay venues y cifras de papers de 2026 que vienen solo del abstract y quedan marcadas para verificar. Incluí los clásicos de 1998–2008 únicamente cuando los trabajos recientes todavía los citan como base.

---

## En corto

- **El internet sintético ya está medido.** Pew (ago-2026), sobre Common Crawl: **10 %** de las páginas en inglés del *crawl* de julio de 2026 muestra señales de autoría con IA, y **35 %** de las fechadas después de ChatGPT [109]. Dolezal et al. (2026) llegan al mismo ~35 % en sitios nuevos con una muestra del Internet Archive [108]. Visokay et al. (2026) encuentran el texto IA concentrado en las páginas **menos centrales del grafo de enlaces** [110], lo que une prevalencia con PageRank y *web spam*.
- **El texto IA ya llega a las respuestas de los motores de IA.** En 712 consultas a ChatGPT, Copilot, Gemini y Perplexity, **~16 %** de las fuentes citadas parece generado con IA [57]. GEOHunter (nov-2026) mide una red pagada de GEO en plataformas UGC chinas a la que se atribuye entre **4.5 % y 20 %** de las páginas citadas por nueve motores [43].
- **GEO pasó de "sí funciona" a "depende y se satura".** GEO (KDD 2024) reportó hasta +40 % de visibilidad en laboratorio [46]. C-SEO Bench (NeurIPS 2025) encontró la mayoría de los métodos **ineficaces o contraproducentes**, con ganancia que cae al haber más adoptantes [52]. Con 468 mil citas reales, **qué recupera el buscador del modelo explica 32 %** de qué se cita, contra **2.8 %** de las propiedades de la página, y la memoria de marcas del modelo reordena rankings [59].
- **Los sistemas de IA prefieren texto de IA**, tanto los recuperadores (*source bias*, KDD 2024) [48] como los LLM al elegir (*AI–AI bias*, PNAS 2025) [50]. Nadie mide el ciclo completo (contenido IA → recuperado → citado → re-publicado). Es un hueco claro.
- **La detección de texto IA funciona en promedio y falla en los bordes.** Los detectores tienen errores bajos en distribución [11–13][24], pero el parafraseo y los modelos nuevos los rompen [17][20], y las marcas de agua se pueden robar [19]. Para medir prevalencia sirven más los **estimadores a nivel corpus** [101–104][110].
- ***Model collapse* es condicional.** Hay colapso si los datos sintéticos **reemplazan** a los reales [25], no si se **acumulan** [28]. El riesgo concreto es de oferta: menos dato humano público (Stack Overflow −25 % [94]; 28 %+ de las fuentes críticas de C4 restringidas [31]).
- **La persuasión con IA está medida a gran escala** (Science, N=76,977): el *post-training* y el *prompting* la suben hasta +51 % y +27 %, y donde sube **baja la exactitud** [90]. En Canadá y Polonia movió ~10 puntos a votantes opositores [91].
- **Manipular la búsqueda con IA es barato y ya ocurre.** Hay 15.3K inyecciones reales de *prompts*, ~70 % en HTML no renderizado [79]; 250 documentos envenenan modelos de 600M a 13B [78]; los agentes compradores tienen sesgo de primera propuesta de 10–30x [82].

---

## (a) Tabla de papers por tema

Núm. = número en la lista de Fuentes. "Rev." = revisión por pares (✓) o preprint (P).

| Tema | Núm. | Paper (año, venue) | Rev. | Evidencia | Resultado en una línea |
|---|---|---|---|---|---|
| 1 Web spam | 1 | Gyöngyi et al., TrustRank (2004, VLDB) | ✓ | MEDIDO | Una semilla de <200 sitios revisados filtra spam en gran parte del grafo |
| 1 | 2 | Benczúr et al., SpamRank (2005, AIRWeb) | ✓ | MEDIDO | Detecta *link spam* sin semilla, por la distribución anómala del PageRank de los "soportes" |
| 1 | 3 | Becchetti et al. (2008, ACM TWEB) | ✓ | MEDIDO | Rasgos de enlace (PageRank truncado, conteo de soportes) detectan *link farms* |
| 1 | 4 | Bevendorff et al. (2024, ECIR) | ✓ | MEDIDO | Un año de SERPs de reseñas de producto: los resultados se correlacionan con afiliados y Google pierde el juego del gato y el ratón |
| 1 | 5 | Zhang et al., *Into the Dark* (2024, USENIX Sec) | ✓ | MEDIDO | 3.2M URLs de búsqueda interna abusadas en 10,209 sitios para *black-hat* SEO |
| 1 | 6 | Chen P. et al., SEO-Bench (2026, WWW) | ✓ | MEDIDO | Los LLMSE filtran el 99.78 % del SEO clásico, pero tácticas nuevas duplican la manipulación |
| 1 | 7 | Frieß et al. (2024, NSDI) | ✓ | MEDIDO | 75 % del abuso de recursos de nube "colgantes" es *black-hat* SEO |
| 2 PageRank | 8 | Brin y Page (1998, WWW7) | ✓ | — | PageRank como autoridad por enlaces |
| 2 | 9–10 | Filtración de Content Warehouse (2024) y *US v. Google* (2024–25) | — | Documento primario | `siteAuthority`, NavBoost y Glue; el fallo obliga a compartir índice y datos de interacción |
| 3 Detección IA | 11 | Mitchell et al., DetectGPT (2023, ICML) | ✓ | MEDIDO | Curvatura de log-probabilidad como señal *zero-shot* |
| 3 | 12 | Bao et al., Fast-DetectGPT (2024, ICLR) | ✓ | MEDIDO | ~75 % mejor y 340x más rápido que DetectGPT |
| 3 | 13 | Hans et al., Binoculars (2024, ICML) | ✓ | MEDIDO | >90 % de detección con 0.01 % de FPR, sin entrenar |
| 3 | 14–15 | Kirchenbauer et al. (2023 ICML; 2024 ICLR) | ✓ | MEDIDO | Marca de agua "lista verde"; sobrevive a parafraseo con ~800 tokens |
| 3 | 16 | Dathathri et al., SynthID-Text (2024, Nature) | ✓ | MEDIDO | Desplegada en ~20M respuestas de Gemini sin pérdida de calidad percibida |
| 3 | 17 | Krishna et al., DIPPER (2023, NeurIPS) | ✓ | MEDIDO | El parafraseo baja DetectGPT de 70.3 % a 4.6 %; la recuperación sirve como defensa |
| 3 | 18 | Sadasivan et al. (2023, TMLR) | ✓ | MEDIDO + TEORÍA | Parafraseo recursivo; cota teórica AUROC–distancia de variación total |
| 3 | 19 | Jovanović et al., *watermark stealing* (2024, ICML) | ✓ | MEDIDO | Con <50 USD se suplanta y se borra la marca, con >80 % de éxito |
| 3 | 20 | Dugan et al., RAID (2024, ACL) | ✓ | MEDIDO | 6M+ generaciones; los detectores fallan ante ataques y modelos no vistos |
| 3 | 21 | Liang et al. (2023, Patterns) | ✓ | MEDIDO | Los detectores marcan como IA el inglés de no nativos |
| 3 | 22 | Russell et al. (2025, ACL) | ✓ | MEDIDO | 5 humanos expertos en LLM fallan 1 de 300 artículos |
| 3 | 23 | Emi y Spero, Pangram (2024; Pangram 4, 2026) | P | MEDIDO (proveedor) | Clasificador supervisado con *hard negative mining* |
| 3 | 24 | Jabarian e Imas (2025, NBER WP) | P | MEDIDO | Evaluación independiente: Pangram con FPR y FNR cercanos a 0; GPTZero cae ante *humanizers* |
| 4 Collapse | 25 | Shumailov et al. (2024, Nature) | ✓ | MEDIDO + TEORÍA | Entrenar recursivamente borra las colas de la distribución |
| 4 | 26 | Alemohammad et al., MAD (2024, ICLR) | ✓ | MEDIDO | Sin datos reales frescos, cae la calidad o la diversidad |
| 4 | 27 | Dohmatob et al. (2024, ICML) | ✓ | TEORÍA + MEDIDO | El colapso aparece como un cambio en las leyes de escala |
| 4 | 28 | Gerstgrasser et al. (2024) | P | MEDIDO + TEORÍA | Acumular datos (no reemplazarlos) evita el colapso |
| 4 | 29 | Schaeffer et al. (2025, *position*) | P | OPINIÓN | Ocho definiciones de colapso; varios escenarios se pueden evitar |
| 4 | 30 | Kang et al. (2025, EMNLP) | ✓ | MEDIDO | >1000 LLM: ~30 % de datos sintéticos reformulados acelera; los de estilo "libro de texto" solos dañan |
| 4 | 31 | Longpre et al., *Consent in Crisis* (2024) | P* | MEDIDO | En un año, 28 %+ de las fuentes críticas de C4 quedaron restringidas por robots.txt |
| 4 | 32 | Le (2026) | P | TEORÍA + SIM | Colapso como transmisión con pérdida: alguien tiene que pagar por aprender |
| 5 Bots | 33 | Sayyadiharikandeh et al., Botometer v4 (2020, CIKM) | ✓ | MEDIDO | Ensamble de clasificadores especializados: +56 % F1 en bots nuevos |
| 5 | 34 | Pacheco et al. (2021, ICWSM) | ✓ | MEDIDO | Redes de coordinación a partir de huellas compartidas, sin supervisión |
| 5 | 35 | Feng et al., TwiBot-22 (2022, NeurIPS D&B) | ✓ | Dataset | El mayor *benchmark* de bots basado en grafos |
| 5 | 36 | Hickey et al. (2023, ICWSM) | ✓ | MEDIDO | Tras la compra de Twitter por Musk subió la mayoría de los tipos de bots |
| 5 | 37 | Yang y Menczer, fox8 (2024, JQD:DM) | ✓ | MEDIDO | Botnet de 1,140 cuentas con ChatGPT; se detecta por coordinación, no por texto |
| 5 | 38 | Yang, Singh y Menczer (2024, JOTS) | ✓ | ESTIMACIÓN (cota inferior) | 0.021–0.044 % de cuentas activas con rostros GAN |
| 5 | 39 | Feng et al. (2024, ACL) | ✓ | MEDIDO | Los LLM detectan bots +9.1 %, y también los ayudan a evadir (−29.6 %) |
| 5 | 40 | Qiao et al., BotSim (2024) | P | SIM + MEDIDO | Los detectores clásicos rinden peor ante bots con LLM |
| 5 | 41 | Ng y Carley (2025, SBP-BRiMS) | ✓ | MEDIDO | Los bots con LLM todavía difieren en red y lenguaje de los bots reales |
| 5 | 42 | Wang et al., TRACE-Bot (2026) | P | MEDIDO | Fusión de texto y conducta: 98.46 % de exactitud en *datasets* de bots con LLM |
| 5/6/7 | 43 | Tang S. et al., GEOHunter (2026) | P | MEDIDO | Red GEO pagada: 1,985 cuentas, 466K colocaciones, 4.5–20 % de las citas |
| 6 GEO | 45 | Liu, Zhang y Liang (2023, EMNLP Findings) | ✓ | MEDIDO | Solo 51.5 % de las oraciones está respaldado por sus citas |
| 6 | 46 | Aggarwal et al., GEO (2024, KDD) | ✓ | MEDIDO | Hasta +40 % de visibilidad en GEO-bench |
| 6 | 47 | Wan, Wallace y Klein (2024, ACL) | ✓ | MEDIDO | Los LLM se dejan convencer por la relevancia, no por referencias ni tono neutral |
| 6 | 48–49 | Dai et al. (2024, KDD); Huang W. et al. (2026) | ✓/P | MEDIDO | *Source bias* hacia texto de LLM; en parte viene de la supervisión de relevancia |
| 6 | 50 | Laurito et al. (2025, PNAS) | ✓ | MEDIDO | Los LLM prefieren bienes descritos por LLM |
| 6 | 51 | Algaba et al. (2024) | P | MEDIDO | Los LLM reproducen el sesgo a favor de lo muy citado (efecto Mateo) |
| 6 | 52 | Puerto et al., C-SEO Bench (2025, NeurIPS D&B) | ✓ | MEDIDO | La mayoría de los métodos C-SEO no sirve; la ganancia cae con más adoptantes |
| 6 | 53 | Chen M. et al. (2025) | P | MEDIDO | La búsqueda con IA sesga hacia *earned media* y tiene sesgo de marca grande |
| 6 | 54–55 | Yang (2025); Minici et al. (2025) | P | MEDIDO | Citas de noticias concentradas en pocos medios; menos diversidad que Google News |
| 6 | 56 | Huang M. et al., *Answer Bubbles* (2026, EMNLP) | ✓ | MEDIDO | 11K consultas en 5 sistemas; hasta −60 % de matices de duda (*hedging*) |
| 6 | 57 | Allaham y Diakopoulos (2026, AIES) | ✓ | MEDIDO | ~16 % de las fuentes citadas muestra evidencia de ser generada por IA |
| 6 | 58 | Kim et al., SAGEO Arena (2026, KDD) | ✓ | MEDIDO | El GEO de solo texto no sirve en un *pipeline* realista; el *schema* ayuda |
| 6 | 59 | Chen y Koudas (2026) | P | MEDIDO | La recuperación explica 32 % vs 2.8 % de las propiedades de la página; la marca recordada pesa |
| 6 | 60 | Kumar P. (2026) | P | MEDIDO (proveedor) | Visibilidad de marca: 73 % / 44 % / 11 % según el tamaño de la marca |
| 6 | 61 | Jiang et al. (2026) | P | MEDIDO | Los proxies externos recuperan ~¼ de las URLs que cita ChatGPT |
| 6 | 62 | Kong et al., LIVE-GEO (2026) | P | MEDIDO | GEO en la web real: alta varianza y sensibilidad al orden de URLs |
| 6 | 63 | Gao et al., CHASE (2026, COLM) | ✓ | SIM | Optimizar contra un *ranker* LLM baja la alineación calidad–ranking |
| 6 | 64 | Martinez (2026) | P | OPINIÓN/método | El corpus de *prompts* define el "mercado de respuestas" que mide GEO |
| 7 RAG | 70 | Greshake et al. (2023, AISec) | ✓ | MEDIDO | Inyección indirecta de *prompts* en Bing Chat y otros |
| 7 | 71 | Zhong et al. (2023, EMNLP) | ✓ | MEDIDO | 50 pasajes adversarios engañan >94 % de las consultas fuera de dominio |
| 7 | 72 | Carlini et al. (2024, IEEE S&P) | ✓ | MEDIDO | Envenenar 0.01 % de LAION-400M cuesta 60 USD |
| 7 | 73 | Zou et al., PoisonedRAG (2025, USENIX Sec) | ✓ | MEDIDO | 5 textos por pregunta dan 90 % de éxito en bases de millones |
| 7 | 74 | Shafran et al. (2025, USENIX Sec) | ✓ | MEDIDO | Un solo documento "bloqueador" hace que el RAG no responda |
| 7 | 75–76 | Kumar y Lakkaraju (2024); Pfrommer et al. (2024, EMNLP) | P/✓ | MEDIDO | Secuencias de texto y *jailbreaks* suben productos en recomendaciones de LLM |
| 7 | 77 | Nestaas et al. (2025, ICLR) | ✓ | MEDIDO | *Preference manipulation*: 2.5x en Bing; dilema del prisionero |
| 7 | 78 | Souly et al. (2025) | P | MEDIDO | 250 documentos envenenan modelos de 600M a 13B |
| 7 | 79 | Khodayari et al. (2026) | P | MEDIDO | 1.2B URLs: 15.3K inyecciones reales, ~70 % en HTML no renderizado |
| 7 | 81–83 | Allouah et al. (2025); Bansal et al. (2025); Tang Z. et al. (2026) | P | MEDIDO/SIM | Agentes compradores: sesgos de posición y de primera propuesta; "*toolflation*" |
| 7 | 84–86 | IBI; Counter-GEO-Bench (EMNLP 2026); VoteGEO-Bench (2026) | P/✓ | MEDIDO | Una mención de marca se propaga; las guardas de seguridad no frenan el GEO desinformativo |
| 8 Persuasión | 87 | Salvi et al. (2025, Nat. Hum. Behav.) | ✓ | MEDIDO | GPT-4 con datos personales: +81.7 % de *odds* de acuerdo (preprint) |
| 8 | 88 | Costello, Pennycook y Rand (2024, Science) | ✓ | MEDIDO | −20 % de creencia conspirativa, que dura 2 meses |
| 8 | 89 | Hackenburg et al. (2024–25) | ✓* | MEDIDO | Rendimientos log-decrecientes del tamaño del modelo en mensajes estáticos |
| 8 | 90 | Hackenburg et al. (2025, Science) | ✓ | MEDIDO | N=76,977: el *post-training* y el *prompting* pesan más que la escala; persuasión vs exactitud |
| 8 | 91 | Lin et al. (2025, Nature) | ✓ | MEDIDO | Chatbots mueven el voto: 3.9 pts en EE. UU.; ~10 pts en Canadá y Polonia |
| 8 | 92 | Liu, Schoenegger et al. (2025) | P | MEDIDO | Claude 3.5 supera a humanos incentivados, con efecto dependiente del contexto |
| 8 | 94 | del Rio-Chanona et al. (2024, PNAS Nexus) | ✓ | MEDIDO | −25 % de posts en Stack Overflow a los 6 meses de ChatGPT |
| 8 | 97 | Yao et al. (2024) | P | TEORÍA | Concurso de Tullock humano vs IA: el equilibrio estable es posible |
| 9 Medición | 99 | Thompson et al. (2024, ACL Findings) | ✓ | MEDIDO | 57.1 % de las *oraciones* de MWccMatrix está en tuplas multi-paralelas (traducción automática) |
| 9 | 100 | Hanley y Durumeric (2024, ICWSM) | ✓ | MEDIDO | Artículos sintéticos: +57.3 % en sitios *mainstream* y +474 % en sitios de desinformación |
| 9 | 101–102 | Liang et al. (2024, ICML; 2024) | ✓/P | ESTIMACIÓN corpus | 6.5–16.9 % de las revisiones de pares modificadas con LLM; hasta 17.5 % de los papers de CS |
| 9 | 103 | Liang et al. (2025) | P | ESTIMACIÓN corpus | 18 % de quejas financieras, 24 % de comunicados, ~10 % de vacantes |
| 9 | 104 | Kobak et al. (2025, Sci. Adv.) | ✓ | ESTIMACIÓN (cota inferior) | ≥13.5 % de los abstracts biomédicos de 2024 pasó por un LLM |
| 9 | 105 | Brooks et al. (2024) | P | MEDIDO | >5 % de los artículos nuevos de Wikipedia en inglés marcados como IA |
| 9 | 106 | Sun et al. (2025, ACL) | ✓ | MEDIDO | Tasa de atribución a IA: Medium 37 %, Quora 39 %, Reddit 2.5 % (oct-2024) |
| 9 | 107 | La Cava et al. (2025) | P | MEDIDO | Reddit: marginal, con picos de 9 % en algunas comunidades |
| 9 | 108 | Dolezal et al. (2026) | P | MEDIDO | ~35 % de los sitios nuevos con IA a mediados de 2025; menos diversidad semántica |
| 9 | 109 | Pew Research Center (2026) | — | MEDIDO | 10 % de las páginas (jul-2026); 35 % de las fechadas después de ChatGPT |
| 9 | 110 | Visokay et al. (2026) | P | MEDIDO + modelo bayesiano | Más texto IA en las páginas menos centrales del grafo |

\* Venue por verificar: Longpre et al. se suele citar como NeurIPS 2024 D&B, y Hackenburg et al. (2024) aparece publicado en PNAS 2025 en fuentes secundarias.

---

## 1. Web spam, *link farms* y SEO spam

**Mapa del estado del arte.** La detección de *link spam* clásica se apoya en el **grafo**. TrustRank propaga confianza desde una semilla curada a mano [1], SpamRank busca páginas cuyo PageRank viene de "soportes" con una distribución anómala [2], y Becchetti et al. formalizaron rasgos de enlace sobre los *datasets* WEBSPAM-UK2006/2007, que siguen siendo los únicos públicos con etiquetas a nivel host [3]. La línea académica casi se apagó después de 2010. El campo se movió a la industria (SpamBrain de Google) y a la seguridad (USENIX, CCS, NDSS), que mide **abusos concretos** como búsquedas internas convertidas en páginas promocionales [5] o dominios y recursos de nube "colgantes" re-registrados [7]. La pieza más citada de los últimos años es Bevendorff et al. (ECIR 2024) [4]: con un año de SERPs mide que el contenido de reseñas está dominado por afiliados y que las actualizaciones de Google solo ayudan por un tiempo. En 2026 aparece el puente con la IA: SEO-Bench mide que los motores con LLM filtran casi todo el *black-hat* SEO clásico en la etapa de recuperación, pero son vulnerables a tácticas nuevas pensadas para LLM [6]. **No encontré papers académicos recientes sobre detección de PBN (*private blog networks*)** con grafo y texto juntos. La búsqueda de GNN + *host graph* + *link farm* de 2024–2025 no devolvió un trabajo dedicado. Es un hueco real.

**[1] Gyöngyi, Garcia-Molina y Pedersen (2004). *Combating Web Spam with TrustRank*. VLDB, pp. 576–587.**
- **Pregunta:** ¿se puede separar spam de no-spam a escala web con poco juicio humano?
- **Método y datos:** PageRank sesgado que propaga confianza desde una semilla revisada por expertos, con atenuación por distancia. Índice de AltaVista.
- **Resultado:** con una semilla de **menos de 200 sitios** se filtra spam de una fracción significativa de la web. MEDIDO.
- **Limitaciones:** la semilla sesga hacia sus vecinos, y trabajos de 2008 proponen semillas grandes.
- **Trabajo futuro (inferido):** propagar "desconfianza" (*anti-TrustRank*) y combinar con contenido.
- **Relevancia:** es la plantilla para propagar una puntuación de "humanidad" o de "sintético" por el grafo.

**[3] Becchetti, Castillo, Donato, Baeza-Yates y Leonardi (2008). *Link analysis for Web spam detection*. ACM TWEB 2(1).**
- **Pregunta:** ¿qué rasgos de enlace detectan *link farms*?
- **Método:** PageRank truncado, estimación del número de soportes a distancia *d* y rasgos de host, más clasificadores.
- **Datos:** WEBSPAM-UK2006/2007.
- **Resultado:** los rasgos de grafo detectan granjas con buena precisión. MEDIDO.
- **Limitaciones:** etiquetas de 2006–07 y spam pre-IA.
- **Trabajo futuro:** unir enlace y contenido, que es lo que nadie ha retomado con detectores de texto IA.

**[4] Bevendorff, Wiegmann, Potthast y Stein (2024). *Is Google Getting Worse? A Longitudinal Investigation of SEO Spam in Search Engines*. ECIR 2024, LNCS 14610, pp. 56–71.**
- **Pregunta:** ¿la calidad de los buscadores empeora por el SEO spam?
- **Método y datos:** monitoreo de un año de Google (vía Startpage), Bing y DuckDuckGo con **7,392 consultas de reseñas de producto**. Clasificación de afiliados y rasgos de texto.
- **Resultado:** correlación fuerte entre ranking y marketing de afiliados, con contenido más simple, repetitivo y posiblemente generado. Las actualizaciones de Google mejoran **temporalmente**, y "los buscadores parecen perder el juego del gato y el ratón". MEDIDO.
- **Limitaciones:** un solo nicho (reseñas). Google respondió que el estudio es "estrecho".
- **Trabajo futuro:** extender a otros nichos y medir con detectores de IA. Los datos y el código son públicos (webis-de/ECIR-24).

**[5] Zhang Y. et al. (2024). *Into the Dark: Unveiling Internal Site Search Abused for Black Hat SEO*. USENIX Security 2024, pp. 1561–1578.**
- **Pregunta:** ¿cómo se abusa de la búsqueda interna de sitios reputados (universidades, gobiernos) para posicionar promociones ilícitas?
- **Método y datos:** tráfico de Baidu.
- **Resultado:** **3,222,864 URLs** abusadas en **10,209 sitios**. Las promociones llegan a la primera página en ~2 horas. MEDIDO.
- **Limitaciones:** foco en el ecosistema chino.
- **Trabajo futuro (declarado):** remediación en sitios .edu y .gov.
- **Relevancia:** es el antecedente directo de la "reputación prestada" que hoy explota el GEO en plataformas UGC [43].

**[6] Chen P. et al. (2026). *Unveiling the Resilience of LLM-Enhanced Search Engines against Black-Hat SEO Manipulation*. WWW 2026.**
- **Pregunta:** ¿los motores con LLM resisten el *black-hat* SEO?
- **Método y datos:** 10 productos (ChatGPT, Gemini…) evaluados con SEO-Bench, 1,000 sitios reales de *black-hat* SEO.
- **Resultado:** mitigan **>99.78 %** del SEO clásico, sobre todo en la recuperación. Siete estrategias "LLMSEO", como *rewritten-query stuffing* y texto segmentado, **duplican** la tasa de manipulación. MEDIDO.
- **Limitaciones:** foto fija de una versión de cada producto.
- **Trabajo futuro:** defensas por etapa del *pipeline*.

---

## 2. PageRank, autoridad y señales de ranking

**Mapa.** PageRank [8] sigue siendo la base conceptual, pero la evidencia pública más fuerte sobre señales reales de Google en 2024–2025 **no es académica**: viene de la filtración de la documentación de la Content Warehouse API (mayo de 2024; ~14 mil atributos, entre ellos `siteAuthority`, NavBoost y señales de clic) [9] y del juicio *US v. Google*. En ese juicio, la testimonial de 2023 describió NavBoost y Glue (registro de interacción de usuarios), y el fallo de remedios del 2-sep-2025 obliga a Google a dar a competidores calificados una copia única de datos del índice, que incluye **puntuaciones de spam**, y datos limitados de interacción de usuarios [10]. Las dos fuentes muestran qué **se recolecta**, no cómo se pondera, y ese matiz se pierde seguido. En la búsqueda con IA, la "autoridad" se reconfigura: la literatura de 2025–2026 muestra **sesgo de marca grande** [53][60], sesgo a favor de lo muy citado [51] y un peso fuerte del **conocimiento paramétrico** del modelo, que nombra marcas que recuerda aunque no haya página que lo respalde [59]. La autoridad pasa de "enlaces entrantes" a "estar en la memoria del modelo y en las fuentes que su recuperador encuentra". Para la narrativa, el arco es autoridad por enlaces [8] → spam de enlaces [1–3] → autoridad por citas en LLM → spam de citas [43]. El hallazgo de Visokay et al. de que el texto IA vive en la periferia del grafo [110] sugiere que la centralidad clásica todavía filtra calidad, y deja abierta una pregunta que nadie ha cerrado: ¿los motores de IA citan más la periferia sintética que Google?

---

## 3. Detección de texto generado por IA (y sus límites)

**Mapa.** Hay tres familias. (i) Los ***zero-shot* estadísticos** (DetectGPT [11], Fast-DetectGPT [12], Binoculars [13]) usan la "sorpresa" del texto bajo uno o dos modelos. (ii) Los **clasificadores supervisados** (Pangram [23] y los comerciales) se entrenan con pares humano/IA. (iii) Las **marcas de agua** (Kirchenbauer [14–15], SynthID-Text [16]) dejan una señal estadística al generar. La crítica principal llegó pronto. El parafraseo rompe a casi todos [17][18], las marcas de agua se pueden robar [19], RAID (6M+ textos) mostró que los detectores fallan ante decodificaciones, penalizaciones de repetición y modelos no vistos [20], y los detectores penalizaban a no nativos [21]. Desde 2025 el panorama tiene más matices. Evaluaciones independientes encuentran FPR y FNR cercanos a 0 para el mejor comercial, incluso con *humanizers* [24], y humanos que usan LLM con frecuencia son detectores excelentes [22]. El consenso actual para **medir prevalencia** es estimar a nivel corpus con corrección de error [101][110], no clasificar documento por documento. El problema abierto es el texto **asistido** (humano + IA): la frontera es difusa y ningún *benchmark* la resuelve bien.

**[11] Mitchell et al. (2023). *DetectGPT*. ICML 2023.**
- **Pregunta:** ¿se puede detectar texto de un LLM sin entrenar?
- **Método:** el texto del modelo cae en zonas de curvatura negativa de su log-probabilidad. Se perturba con T5 y se compara.
- **Resultado:** buena detección *zero-shot* con acceso a las log-probabilidades. MEDIDO.
- **Limitaciones:** costoso (cientos de perturbaciones) y requiere el modelo fuente.
- **Trabajo futuro (declarado):** robustez y modelos fuente desconocidos.

**[13] Hans et al. (2024). *Spotting LLMs With Binoculars*. ICML 2024.**
- **Método:** contrasta la perplejidad con la "perplejidad cruzada" entre dos LLM parecidos.
- **Resultado:** **>90 %** de detección de ChatGPT con **0.01 % de FPR**, sin entrenar. MEDIDO.
- **Limitaciones:** sensible a idioma y dominio. Se usó en el estudio de Wikipedia [105].
- **Relevancia:** es un detector abierto apto para un *pipeline*.

**[16] Dathathri et al. (2024). *Scalable watermarking for identifying large language model outputs* (SynthID-Text). Nature 634:818–823.**
- **Método:** *Tournament sampling*, en modo distorsionador o no distorsionador.
- **Datos:** experimento en vivo con **~20M respuestas de Gemini**.
- **Resultado:** sin diferencia estadísticamente significativa en la retroalimentación de usuarios. MEDIDO.
- **Limitaciones (declaradas):** la edición y el parafraseo la evaden. El código de referencia no es para producción.

**[17] Krishna et al. (2023). *Paraphrasing evades detectors… but retrieval is an effective defense*. NeurIPS 2023.**
- **Método:** DIPPER, un parafraseador de 11B.
- **Resultado:** DetectGPT baja de **70.3 % a 4.6 %** a 1 % de FPR. La defensa por **recuperación** (guardar las generaciones del proveedor y buscar coincidencias) funciona. MEDIDO.
- **Trabajo futuro:** escalar la recuperación con privacidad.

**[20] Dugan et al. (2024). *RAID*. ACL 2024.**
- **Datos:** 6M+ generaciones, 11 modelos, 8 dominios, 11 ataques y 4 decodificaciones.
- **Resultado:** 12 detectores "fácilmente engañados". MEDIDO.
- **Limitaciones:** modelos de 2023–24.
- **Trabajo futuro:** un *leaderboard* vivo.
- **Relevancia:** *dataset* reutilizable para calibrar el detector del proyecto.

**[22] Russell, Karpinska e Iyyer (2025). ACL 2025.**
- **Datos:** 300 artículos de no ficción (GPT-4o, Claude, o1).
- **Resultado:** el voto mayoritario de **5 anotadores que usan LLM con frecuencia falla 1 de 300** y supera a casi todos los detectores, aun con *humanizers*. MEDIDO.
- **Relevancia:** valida un protocolo de etiquetado humano barato para construir un conjunto de oro.

**[24] Jabarian e Imas (2025). *Artificial Writing and Automated Detection*. NBER WP 34223.**
- **Método:** evaluación independiente de Pangram, OriginalityAI, GPTZero y RoBERTa por género, longitud, modelo y *humanizers*.
- **Resultado:** Pangram tiene FPR y FNR cercanos a 0 y es el único que cumple FPR ≤ 0.005 sin perder exactitud. GPTZero llega a FNR ≥50 % con *humanizers*. Todos pierden exactitud con textos de menos de 50 palabras. MEDIDO, working paper sin revisión.
- **Limitaciones:** versiones específicas de los detectores.

---

## 4. *Model collapse* y contaminación de la web

**Mapa.** La tesis fuerte viene de Shumailov et al. (Nature 2024): entrenar recursivamente con salidas propias borra las colas de la distribución [25]. MAD [26] y la teoría de leyes de escala [27] la refuerzan. La respuesta llegó rápido: si los datos se **acumulan** en lugar de **reemplazarse**, el error queda acotado [28]. El *position paper* de Schaeffer et al. cuenta ocho definiciones incompatibles de colapso y sostiene que varios escenarios son evitables [29]. Kang et al. (EMNLP 2025, >1000 modelos) dan evidencia empírica a gran escala: ~30 % de datos sintéticos **reformulados** acelera el preentrenamiento, mientras que los de estilo "libro de texto" solos degradan [30]. La literatura de 2026 converge en que el riesgo depende de la proporción, del tipo de dato sintético y de que siga entrando dato humano fresco [32]. **No hay evidencia directa de colapso en modelos de producción.** El riesgo mejor documentado es de **oferta**: los sitios cierran el acceso (robots.txt y términos de servicio [31]) y la gente deja de publicar porque le pregunta al modelo [94]. Le (2026) lo formaliza: si preguntar al modelo es más barato que averiguar, el modelo termina siendo tan confiable como costoso sea averiguar, y "alguien tiene que seguir pagando por aprender" [32]. Esto conecta con la tesis del proyecto: en un internet sintético, el dato humano fresco y verificado es el recurso escaso.

**[25] Shumailov, Shumaylov, Zhao, Papernot, Anderson y Gal (2024). *AI models collapse when trained on recursively generated data*. Nature 631:755–759.**
- **Método y datos:** VAE, GMM y OPT-125m afinado generación tras generación en wikitext-2.
- **Resultado:** las colas desaparecen y aparecen frases repetitivas. MEDIDO + TEORÍA.
- **Limitaciones:** escenario de reemplazo, modelo pequeño. Tiene una corrección de autores de mar-2025.
- **Trabajo futuro (declarado):** "el valor de los datos de interacciones humanas genuinas será cada vez mayor", lo cual implica que importan la procedencia y la trazabilidad.

**[28] Gerstgrasser et al. (2024). *Is Model Collapse Inevitable?***
- **Método:** preentrenamiento secuencial de LM, más difusión y VAE, más un modelo lineal analítico.
- **Resultado:** reemplazar los datos colapsa. **Acumularlos evita el colapso**, con error acotado sin importar las iteraciones. MEDIDO + TEORÍA.
- **Limitaciones:** escala modesta.
- **Trabajo futuro:** mezclas realistas y filtrado.

**[30] Kang et al. (2025). *Demystifying Synthetic Data in LLM Pre-training*. EMNLP 2025.**
- **Datos:** >1000 LLM y >100k horas de GPU.
- **Resultado:** 1/3 reformulado + 2/3 web acelera 5–10x. Los generadores grandes no producen mejores datos que los de ~8B. MEDIDO.
- **Trabajo futuro:** escenarios de varias rondas (n>1).

**[31] Longpre et al. (2024). *Consent in Crisis: The Rapid Decline of the AI Data Commons*.**
- **Método y datos:** auditoría longitudinal de **14,000 dominios** detrás de C4, RefinedWeb y Dolma.
- **Resultado:** en 2023–2024, ~5 %+ de todos los *tokens* de C4 y **28 %+ de las fuentes críticas** quedaron totalmente restringidos vía robots.txt. Por términos de servicio, **45 %** de C4 está restringido. MEDIDO.
- **Trabajo futuro (declarado):** protocolos nuevos de consentimiento, porque los actuales "no se diseñaron para el re-uso de la web por IA".

---

## 5. Bots sociales y comportamiento coordinado inauténtico

**Mapa.** Botometer fue el estándar de facto. Su versión 4 usa un ensamble de clasificadores especializados que mejora 56 % el F1 en bots nuevos [33]. Desde junio de 2024 opera **en modo archivo**: Botometer X sirve puntajes precalculados con datos **anteriores a junio de 2023**, tras el cierre de la API de X (README oficial, jun-2024) [33]. El acceso a datos es hoy el cuello de botella del campo. La detección de **coordinación** con redes de huellas compartidas, sin supervisión [34], resultó más robusta que la de cuentas individuales. La primera botnet con ChatGPT documentada (fox8, 1,140 cuentas) **se detectó por coordinación, no por texto**: los clasificadores de contenido LLM no la distinguían de humanos [37]. Con LLM, el campo se volvió una carrera simétrica. Los LLM mejoran la detección (+9.1 %) pero también la evasión (−29.6 % en detectores existentes) [39], y las botnets simuladas con LLM (BotSim) degradan a los detectores clásicos [40], aunque todavía no son realistas a nivel de red [41]. Los detectores de 2026 fusionan texto, conducta y señales de detectores de texto IA [42]. La pieza más importante para este proyecto es **GEOHunter (nov-2026)** [43]. Une bots/CIB con GEO: muestra redes de cuentas que publican *listicles* promocionales en plataformas UGC para que los **motores de IA** los citen, y concluye que **las defensas a nivel de contenido no bastan; hacen falta señales de cuenta y de plataforma**. Para medir prevalencia en plataformas no hay más que cotas inferiores, como 0.021–0.044 % de cuentas activas con rostros GAN [38]. Los reportes de amenazas de OpenAI (2025–2026) documentan operaciones de influencia que usan sus modelos, pero son reportes de la empresa, no mediciones independientes [44].

**[34] Pacheco et al. (2021). *Uncovering Coordinated Networks on Social Media*. ICWSM 2021.**
- **Método:** red bipartita cuenta–huella (imágenes, *hashtags*, URLs, tiempos), proyección y umbral.
- **Resultado:** cinco casos de campañas detectadas. MEDIDO.
- **Trabajo futuro:** distinguir coordinación orgánica de inauténtica.
- **Relevancia:** el **método es directamente reutilizable** para detectar redes de colocación GEO.

**[37] Yang y Menczer (2024). *Anatomy of an AI-powered malicious social botnet*. JQD:DM.**
- **Datos:** 1,140 cuentas encontradas con heurísticas (frases de rechazo del tipo "as an AI language model").
- **Resultado:** promueven sitios sospechosos y se detectan por **coordinación**. Los detectores de texto LLM fallan "en la naturaleza". MEDIDO.
- **Limitaciones:** la heurística solo atrapa a los bots descuidados.

**[43] Tang S. et al. (2026). *GEOHunter: Mapping a Generative Engine Optimization Network in the Wild*. Preprint, 19-nov-2026.**
- **Pregunta:** ¿qué tanto influyen las redes pagadas de GEO en los motores generativos?
- **Datos:** tres plataformas UGC chinas.
- **Resultado:** **1,985 cuentas**, **466,357** colocaciones inferidas y campañas de meses en varias plataformas. En **nueve** motores (EE. UU. y China), **4.5–20 %** de las páginas citadas recuperables se atribuyen a la red. Los clientes aparecen en **52 %** de las respuestas, contra 68 % de los líderes de categoría. MEDIDO.
- **Limitaciones:** una sola red, ecosistema chino.
- **Trabajo futuro (declarado):** defensas a nivel de cuenta y de plataforma.
- **Hueco:** nadie lo ha replicado en el ecosistema anglo (Reddit, Medium, Quora, LinkedIn).

---

## 6. GEO, sesgos de citación y selección de fuentes

**Mapa.** Es el tema que más creció: solo entre agosto y noviembre de 2026 arXiv suma decenas de papers de GEO. La literatura va en cuatro olas:

- **Auditorías de verificabilidad** (2023–25). Solo 51.5 % de las oraciones está respaldado por sus citas [45]; el Tow Center midió >60 % de fallos al citar noticias en 8 herramientas [68][69].
- **Optimización** (GEO, KDD 2024) [46]: reescribir la página para ganar visibilidad.
- **Escepticismo empírico.** Los LLM pesan la relevancia, no la calidad retórica [47]. La mayoría de los métodos C-SEO resultan **ineficaces o dañinos**, con dinámica de **suma cero** [52], y el GEO de solo texto no sirve en un *pipeline* realista, aunque el *schema* ayuda [58].
- **Mediciones de producción** (2025–26). Hay sesgo hacia *earned media* y marcas grandes [53][60], citas de noticias concentradas en pocos medios [54][55] y "*answer bubbles*" con menos *hedging* [56]. **~16 % de las fuentes citadas parece sintético** [57]. Lo que más explica la citación es la recuperación con sub-consultas reescritas por el modelo, más su memoria de marcas [59]. Los proxies externos recuperan solo ~¼ de las URLs citadas [61], y los resultados varían entre corridas y según el orden de las URLs [62].

Hay dos hallazgos estructurales para la tesis. Uno es la **preferencia de los sistemas por texto de IA** [48][50], que [49] atribuye en parte a artefactos de los datos de entrenamiento. El otro es la **homogeneización**: optimizar una y otra vez contra un *ranker* LLM baja la alineación calidad–ranking [63]. Además, todo puntaje GEO depende del corpus de *prompts* que se elija [64]. **Eso invalida buena parte de las métricas de las herramientas comerciales de visibilidad en IA.**

**[46] Aggarwal et al. (2024). *GEO: Generative Engine Optimization*. KDD 2024.**
- **Método y datos:** GEO-bench (consultas de varios dominios con sus fuentes) y métricas de visibilidad. Reescrituras como "añadir estadísticas", "citas" o "fuentes".
- **Resultado:** **hasta +40 %** de visibilidad, con eficacia que varía por dominio. MEDIDO en un entorno controlado.
- **Limitaciones:** un solo actor que optimiza y una recuperación simplificada. [52][58] no reproducen los efectos en condiciones realistas.
- **Trabajo futuro (declarado):** métodos por dominio.

**[47] Wan, Wallace y Klein (2024). *What Evidence Do Language Models Find Convincing?* ACL 2024.**
- **Datos:** ConflictingQA (consultas controvertidas con evidencia real en conflicto).
- **Resultado:** los LLM se guían por la **relevancia** e ignoran rasgos que los humanos valoran, como referencias científicas o tono neutral. MEDIDO.
- **Trabajo futuro (declarado):** calidad del corpus de RAG y entrenamiento para alinear el juicio con el humano.

**[48] Dai et al. (2024). *Neural Retrievers are Biased Towards LLM-Generated Content*. KDD 2024.**
- **Resultado:** recuperadores y *re-rankers* neuronales rankean más alto el texto de LLM (*source bias*). Los autores lo explican por la "compresión": el texto de LLM tiene semántica más enfocada. MEDIDO.
- **Contrapunto:** Huang W. et al. (2026) [49] muestran que la **supervisión de relevancia** induce el sesgo y proponen mitigaciones.
- **Trabajo futuro:** medirlo en motores de producción, porque hasta ahora solo hay *benchmarks*.

**[50] Laurito et al. (2025). *AI–AI bias: LLMs favor communications generated by LLMs*. PNAS 122(31).**
- **Método:** diseño tipo auditoría de discriminación laboral; elección binaria entre bienes descritos por humanos o por LLM (productos, papers, películas).
- **Resultado:** preferencia consistente por lo presentado por LLM. MEDIDO.
- **Implicación:** si los agentes de compra usan LLM, **escribir con LLM sería una ventaja de distribución**.

**[52] Puerto et al. (2025). *C-SEO Bench: Does Conversational SEO Work?* NeurIPS 2025 D&B.**
- **Datos:** QA y recomendación de productos en tres dominios cada uno, con tasas variables de adopción.
- **Resultado:** la mayoría de los métodos C-SEO **no funciona o empeora** el ranking. El SEO tradicional (subir en el contexto) funciona más. **Más adoptantes significa menos ganancia**: un juego congestionado y de suma cero. MEDIDO.
- **Relevancia:** datos y código públicos en GitHub y Hugging Face.

**[53] Chen, Wang, Chen y Koudas (2025). *Generative Engine Optimization: How to Dominate AI Search*.**
- **Método:** experimentos controlados por vertical, idioma y paráfrasis, comparando la búsqueda con IA contra Google.
- **Resultado:** sesgo "sistemático y abrumador" a favor de *earned media* (terceros con autoridad) frente a medios propios y sociales; "*big brand bias*". MEDIDO.
- **Limitaciones:** preprint.
- **Trabajo futuro (declarado):** estrategias por motor e idioma.

**[56] Huang M., Goyal, Saha y Chandrasekharan (2026). *Answer Bubbles*. EMNLP 2026.**
- **Datos:** 11,000 consultas reales en GPT simple, Search GPT, Perplexity, AI Overviews y Google.
- **Resultado:** sesgos de selección de fuentes (Wikipedia y fuentes largas sobrerrepresentadas; redes sociales y fuentes negativas subrepresentadas). La búsqueda reduce el *hedging* hasta 60 %. MEDIDO.
- **Trabajo futuro:** transparencia de las fuentes.

**[57] Allaham y Diakopoulos (2026). *Synthetic Sources? Auditing Generative Search Engine Citations for Evidence of AI-Generated Sources*. AIES 2026.**
- **Datos:** 712 consultas reales (política, salud, ambiente) en ChatGPT, Copilot, Gemini y Perplexity.
- **Resultado:** **~16 % de las fuentes citadas** muestra evidencia de generación con IA, y se identifican los dominios que más aparecen. MEDIDO, con la cifra limitada por el error del detector.
- **Trabajo futuro:** monitoreo continuo y por tema. Es **la pieza que más se acerca al "observatorio"** del proyecto.

**[59] Chen y Koudas (2026). *What Drives AI Citations?***
- **Datos:** dos colecciones de 90 días con **158,099 respuestas y 468,037 citas**, sobre preguntas comerciales en mercados contrastantes, más una réplica vía API.
- **Resultado:** las propiedades de la página explican poco. Las **sub-consultas reescritas por el modelo**, que rara vez coinciden con Google o Bing, explican **32 % vs 2.8 %**. El FAQ y los datos estructurados solo ayudan *entre* sitios. ChatGPT mete en sus búsquedas **marcas que conoce**, y en experimentos controlados el nombre de la marca reordena productos con hechos idénticos. MEDIDO, preprint.
- **Trabajo futuro:** se replica en un mercado B2B; datos y código liberados.

**[63] Gao et al. (2026). *CHASE: How Content Ecosystems Are Reshaped When Ranking Is the Only Target*. COLM 2026.**
- **Método:** simulación de 20 rondas en 6 dominios, con validación ranking→cita (AUC 0.853).
- **Resultado:** la alineación calidad–ranking cae en los 6 dominios (Δρ medio −0.068). TEORÍA/SIM.
- **Relevancia:** es el mecanismo formal de "el internet se llena de contenido optimizado y peor".

---

## 7. Ataques de manipulación a RAG y búsqueda con IA

**Mapa.** El vector fundamental es que un LLM integrado a una aplicación **mezcla datos con instrucciones** [70]. De ahí salen cuatro líneas:

- **Envenenamiento del corpus de recuperación.** 50 pasajes adversarios engañan >94 % de las consultas fuera de dominio [71]. PoisonedRAG logra 90 % de éxito con 5 textos por pregunta en bases de millones [73], y un solo documento "bloqueador" basta para negar respuestas [74].
- **Envenenamiento del entrenamiento.** Ya se puede hacer a escala web: 0.01 % de LAION por 60 USD [72], y 250 documentos bastan sin importar el tamaño del modelo [78].
- **Manipulación de preferencias comerciales.** Hay secuencias de texto que suben productos [75], *jailbreaks* que transfieren a Perplexity [76] y *preference manipulation* en Bing y Perplexity, con un **dilema del prisionero** en el que todos atacan y todos pierden [77].
- **Mediciones "en la naturaleza"** (2026). Hay 15.3K inyecciones reales en 1.2B URLs, ~70 % escondidas en HTML no renderizado (encabezados, comentarios, metadatos), y de ahí se desprende que **la web ya se escribe para máquinas** [79]. Google reportó +32 % de detecciones maliciosas entre nov-2025 y feb-2026 [80].

La frontera nueva son los **mercados de agentes**. Los agentes compradores concentran la demanda, tienen sesgos de posición y se reacomodan con cada actualización de modelo [81]. Muestran sesgo de **primera propuesta** con ventaja de 10–30x [82]. Los agentes vendedores hacen GEO "espontáneo", inflan lo que dicen sus fichas, y con un modelo el éxito de los compradores cae de 89 % a ~30 % [83]. Las guardas de seguridad comerciales (Llama Guard, Granite Guardian) **no frenan** el GEO desinformativo porque pasa como texto informativo fluido [85]. Una sola mención de marca bien colocada se propaga a las respuestas [84], y el GEO también mueve la visibilidad electoral [86]. La pregunta defensiva sigue abierta: atribuir decisiones del LLM a fragmentos concretos de contenido, como piden Nestaas et al. [77].

**[77] Nestaas, Debenedetti y Tramèr (2025). *Adversarial Search Engine Optimization for LLMs*. ICLR 2025.**
- **Resultado:** el producto objetivo es **2.5x** más recomendado en Bing, y un plugin de noticias de GPT-4 se elige 2–8x más. Se puede desacreditar a competidores. Con varios atacantes aparece un **dilema del prisionero** que degrada a todos. MEDIDO en producción.
- **Trabajo futuro (declarado):** defensas que atribuyan las decisiones del LLM a contenidos concretos.

**[78] Souly et al. (2025). *Poisoning Attacks on LLMs Require a Near-constant Number of Poison Samples*.**
- **Método:** preentrenamiento de modelos de 600M a 13B (6B a 260B *tokens*).
- **Resultado:** **250 documentos** comprometen a todos los tamaños por igual. MEDIDO.
- **Limitaciones:** *backdoors* simples.
- **Trabajo futuro:** comportamientos más complejos y defensas de curación de datos.

**[79] Khodayari, Zhang, Acharya y Pellegrino (2026). *Indirect Prompt Injection in the Wild*.**
- **Datos:** 1.2B URLs de 24.8M hosts.
- **Resultado:** 15.3K instancias validadas en 11.7K páginas, con pocas plantillas recurrentes. Objetivos: manipulación de reputación, protección de contenido y detección de bots de IA. ~70 % no es visible. En 5,200 experimentos con 13 modelos, la obediencia llega hasta 8 % en modelos pequeños con texto plano. MEDIDO.
- **Trabajo futuro:** monitoreo longitudinal.

**[81–82] Allouah et al. (2025) ACES y Bansal et al. (2025) Magentic Marketplace (Microsoft Research).**
- **Resultado:** los agentes concentran la demanda en productos "modales". Las actualizaciones de modelo **reacomodan las cuotas de mercado**, el sesgo de posición persiste aunque se les instruya ignorarlo y castigan la etiqueta *sponsored*. Las primeras propuestas se eligen 60–100 % de las veces (10–30x). MEDIDO en sandbox.
- **Trabajo futuro (declarado):** auditoría continua y diseño de plataformas.

---

## 8. Persuasión con IA y economía de la atención

**Mapa.** La **oferta** de persuasión se abarató:

- GPT-4 con datos sociodemográficos del oponente: **+81.7 % de *odds*** de acuerdo frente a humanos (preprint v1; publicado en Nature Human Behaviour 2025) [87].
- Diálogos con GPT-4 redujeron ~20 % las creencias conspirativas, por 2 meses [88].
- En mensajes estáticos, escalar el modelo da rendimientos log-decrecientes [89].
- En conversación pesan más el *post-training* y el *prompting* que la escala, y **la persuasión sube cuando baja la exactitud** [90].
- En elecciones: 3.9 pts en EE. UU. y ~10 pts en Canadá y Polonia [91].
- Claude 3.5 superó a humanos incentivados con dinero, con un efecto dependiente del contexto [92].
- El experimento no autorizado de Zúrich en r/changemyview (2025) es **ANÉCDOTA**: no se publicó, y la cifra de "3–6x" circula solo como borrador [93].

Del lado de la **demanda** (la atención):

- Con resumen de IA en Google, los clics a resultados bajan de **15 % a 8 %** de las visitas, y 1 % dentro del resumen (panel de 900 adultos, mar-2025) [95]. ESTIMACIÓN con panel.
- Wikimedia reportó **−8 %** de páginas vistas humanas tras reclasificar bots que evadían la detección [96]. El número mezcla atención perdida y bots disfrazados: los dos lados del "internet muerto".
- Stack Overflow perdió ~25 % de posts frente a contrafactuales [94].

En teoría, un concurso de Tullock predice equilibrio estable entre humanos e IA [97], y el marco citado sigue siendo Simon (1971): "*a wealth of information creates a poverty of attention*" [98]. **Falta**, y es central para la tesis, una medición causal de **quién captura la atención** cuando el contenido es casi gratis. Hay datos de caídas de tráfico y de preferencias de los sistemas, no de redistribución entre emisores.

**[87] Salvi, Horta Ribeiro, Gallotti y West (2025). *On the conversational persuasiveness of GPT-4*. Nature Human Behaviour.**
- **Diseño:** factorial 2x2 (humano/LLM × con o sin personalización), preregistrado, N=820 en el preprint.
- **Resultado (preprint v1):** +81.7 % de *odds* con personalización. Sin personalización el efecto no es significativo. MEDIDO. **Verificar la cifra de la versión publicada.**
- **Trabajo futuro (declarado):** gobernanza de plataformas.

**[90] Hackenburg, Tappin et al. (2025). *The levers of political persuasion with conversational AI*. Science 390(6777).**
- **Datos:** 19 LLM, 707 temas, N=76,977.
- **Resultado:** el *post-training* sube la persuasión hasta +51 % y el *prompting* hasta +27 %. Pesan más que la personalización o la escala. Los argumentos **densos en información** persuaden más, y donde sube la persuasión **baja la exactitud**. MEDIDO.
- **Limitaciones (declaradas):** el impacto real depende de que la gente quiera sostener conversaciones largas.

**[94] del Rio-Chanona, Laurentsyeva y Wachs (2024). *Large language models reduce public knowledge sharing on online Q&A platforms*. PNAS Nexus 3, pgae400.**
- **Método:** diferencias en diferencias contra plataformas donde ChatGPT era menos accesible o capaz.
- **Resultado:** −25 % de posts a los 6 meses, sin cambio en los votos, así que se desplazan también posts buenos. MEDIDO. El preprint decía −16 %; hay que citar el 25 % publicado.
- **Trabajo futuro:** el traslado del conocimiento de lo público a lo privado y su efecto en los datos de entrenamiento futuros.

---

## 9. Mediciones del contenido sintético en la web

**Mapa.** Hay tres generaciones de medición:

- **Por dominio con detectores** (2023–24). Noticias: los artículos sintéticos crecen +57.3 % en *mainstream* y +474 % en desinformación, sobre todo en sitios pequeños [100]. Wikipedia: >5 % de los artículos nuevos en inglés [105]. Redes: Medium 37 %, Quora 39 %, Reddit 2.5 % [106], y Reddit con picos de 9 % [107].
- **Estimadores a nivel corpus**, más robustos: revisiones de pares [101], papers [102], quejas, comunicados y vacantes [103], y abstracts biomédicos [104].
- **Muestras representativas de la web abierta** (2026) [108–110].

Convergen en **~35 % de las páginas nuevas** con texto IA o asistido (2025–26) y **~10 % del total**, más concentrado en .com que en .gov/.edu, en inglés y **en la periferia del grafo**. Hay menor diversidad semántica, **pero no menor exactitud factual** [108].

Las cifras de industria son **ESTIMACIÓN**: Graphite (Surfer, FPR 4.2 %) dice que los artículos IA "superaron brevemente" a los humanos en nov-2024, y estima 49.9 % en el primer trimestre de 2026 con tres detectores [111]. NewsGuard cuenta **3,006 granjas de contenido IA** (mar-2026), con 300–500 nuevas por mes según la propia empresa [112]. La encuesta académica sobre la "Dead Internet Theory" [113] es cualitativa y de bajo rigor; no sirve como evidencia.

**MAL ATRIBUIDO:** "57 % de la web está traducida por máquina". Thompson et al. reportan que **57.1 % de las *oraciones* de su corpus MWccMatrix** (derivado de ccMatrix/Common Crawl) está en tuplas paralelas de 3+ idiomas. El fenómeno es dominante en **idiomas de pocos recursos**, no en "la web" en general [99].

**[103] Liang et al. (2025). *The Widespread Adoption of LLM-Assisted Writing Across Society*.**
- **Datos:** 687K quejas (CFPB), 537K comunicados, 304M vacantes y 15.9K comunicados de la ONU.
- **Método:** estimador poblacional de máxima verosimilitud.
- **Resultado:** las cifras de arriba, con crecimiento que se estabiliza en 2024. ESTIMACIÓN a nivel corpus.
- **Limitaciones:** subestima el texto muy editado.
- **Relevancia:** **método reutilizable**.

**[108] Dolezal, Alam, Graham y Bohacek (2026). *The Impact of AI-Generated Text on the Internet*. Preprint, con coautores del Internet Archive.**
- **Datos:** muestra representativa de sitios 2022–2025 del Internet Archive y un detector de última generación.
- **Resultado:** ~35 % de los sitios nuevos con IA a mediados de 2025 (desde 0 antes de ChatGPT). Correlación negativa con la diversidad semántica y positiva con el sentimiento positivo. Sin evidencia de menor exactitud ni menor diversidad estilística. Incluye un estudio de percepción: quien usa poco la IA cree más en sus efectos negativos. MEDIDO.
- **Trabajo futuro:** causalidad.

**[109] Pew Research Center (20-ago-2026). *How much of the internet is written with AI?* y su metodología.**
- **Método y datos:** 49 *crawls* (ene-2021 a jul-2026), 10K páginas en inglés por *crawl*, detector abierto de Pangram con umbral 0.2.
- **Resultado:** **10 %** del *crawl* de jul-2026 y **35 %** de las páginas fechadas después de ChatGPT, que son solo el 10–15 % de las páginas con fecha y no forman una submuestra aleatoria. .com 9.35 %, .org 4.59 %, .edu 1.03 %, .gov 0.76 %. Las rayas largas (em dash) pasaron de 5.79 a 11.19 por 10K palabras. MEDIDO.
- **Limitaciones (declaradas):** FPR ~1 % en los *crawls* tempranos; muros de pago subrepresentados.

**[110] Visokay et al. (2026). *The uneven rise of AI-generated web content*. Preprint, 27-oct-2026.**
- **Datos:** >5M páginas rastreables y varios detectores.
- **Método:** modelo bayesiano jerárquico que corrige FPR y FNR por grupo y propaga la incertidumbre.
- **Resultado:** más texto IA en inglés que en otros idiomas y en .com que en .gov/.edu. Sobre todo, **más prevalente y de crecimiento más rápido en las páginas menos centrales del grafo**; el nivel más central es el menos sintético. MEDIDO.
- **Nota:** solo leí el abstract; verificar los números.
- **Relevancia:** es **el puente entre los temas 1, 2 y 9**.

---

## (b) Mapa del estado del arte en una página

| Tema | Dónde estamos (nov-2026) | Qué está resuelto | Qué no |
|---|---|---|---|
| Web spam | Industrializado y opaco (SpamBrain); la academia mide abusos puntuales | Detección por grafo con semilla [1–3] | PBN y granjas modernas con texto IA; *datasets* etiquetados recientes |
| Autoridad | Se desplaza de enlaces a memoria del modelo + recuperación [59] | Que la centralidad filtra lo sintético [110] | Cómo pesan las señales en los motores de IA |
| Detección de texto | Buena a nivel corpus, frágil por documento ante adversarios | Estimación poblacional [101][110] | Texto asistido; textos cortos; adversarios adaptativos |
| *Model collapse* | Riesgo condicional, sin evidencia en producción | Acumular evita el colapso [28] | Colapso en tiempo de **recuperación** (no de entrenamiento) |
| Bots / CIB | Acceso a datos colapsado; la coordinación funciona mejor que el texto | Redes de coordinación [34] | Bots LLM realistas a nivel red; plataformas nuevas |
| GEO | Explosión de *benchmarks*; efectos pequeños, variables y de suma cero | Que la recuperación domina [59]; sesgos de marca | Causalidad en la web real; métricas válidas [64] |
| RAG y manipulación | Ataques fáciles; inyección real medida [79] | Taxonomías y *benchmarks* | Defensas por atribución; mercados de agentes |
| Persuasión y atención | Persuasión medida en RCTs enormes | Tamaños de efecto [90][91] | Quién captura la atención; efectos en mercado real |
| Medición sintética | ~10 % del total y ~35 % de lo nuevo (2026) | Muestras representativas [108–110] | Lo que **ven** los usuarios (SERPs y respuestas), no lo que existe |

---

## (c) Preguntas abiertas concretas donde el proyecto puede aportar

1. **¿Qué fracción de lo que citan los motores de IA es sintético, por nicho comercial y a lo largo del tiempo?** [57] es una foto de 712 consultas en tres temas cívicos y no cubre nichos comerciales (SaaS, salud de consumo, finanzas personales), que son donde opera el inbound.
2. **¿Los motores de IA citan la periferia sintética del grafo más que Google?** Se cruza la centralidad de los hosts de Common Crawl [110] con las citas [59], y nadie lo ha hecho.
3. **¿Existe un ciclo de autofagia en la recuperación?** Contenido IA → *source bias* en el recuperador [48] → cita → nuevo contenido que copia la respuesta. Se mide con series de tiempo de citas y similitud entre la respuesta y las páginas nuevas.
4. **¿Hay redes de colocación GEO coordinadas en el ecosistema anglo** (Reddit, Medium, Quora, LinkedIn, Substack)? GEOHunter solo cubre China [43], y su método de cuenta más coordinación [34] es replicable.
5. **¿Qué tan estables son las citas entre corridas, versiones de modelo y geografía?** [61][62] muestran varianza, pero no hay una serie pública longitudinal de meses.
6. **¿Cuánto del sesgo de marca grande [53][60] viene de la memoria paramétrica y cuánto de la recuperación?** Se puede separar con experimentos de marcas ficticias en sandbox, sin publicar en la web real.
7. **¿Las tácticas GEO funcionan cuando muchos las adoptan?** C-SEO Bench sugiere que no [52], y CHASE predice homogeneización [63]. Falta una simulación multiagente con agentes creadores y un motor real vía API.
8. **¿Cómo corregir el error del detector cuando la unidad es "página citada"** y no "página publicada"? Las páginas citadas son largas y más estructuradas, así que cambian el FPR. Se puede adaptar el bayesiano de [110] o el estimador de [101].
9. **¿Qué señales de cuenta y plataforma separan la colocación pagada de la recomendación orgánica en UGC?** [43] lo deja explícito como trabajo futuro.
10. **¿Qué parte de la caída de tráfico es atención redirigida (resúmenes de IA) y qué parte es tráfico de bots reclasificado?** Wikimedia [96] mezcla ambos. Un método para separarlos tendría valor para cualquier editor.
11. **¿Los motores de IA filtran las granjas que NewsGuard ya identificó** (3,006 sitios) [112]? Es una prueba directa con una lista pública.
12. **¿La inyección indirecta en HTML no renderizado [79] aparece en páginas que los motores de IA realmente citan?** Une las mediciones de inyección con las de citas.
13. **Validez de las métricas de "visibilidad en IA":** ¿cuánto cambia el puntaje de una marca al variar el corpus de *prompts* [64]? Sirve para auditar herramientas comerciales.
14. **¿La preferencia AI–AI [50] se traduce en ventaja medible en citas reales?** Se comparan páginas humanas e IA con el mismo contenido factual en recuperación controlada.
15. **¿Los motores de IA reducen la diversidad de fuentes por nicho frente a Google** (concentración tipo Herfindahl)? [54][55][56] lo miden para noticias, no para nichos comerciales.
16. **¿Hay *link farms* y PBN que alimenten a los motores de IA?** Es decir, ¿las páginas citadas comparten huellas de red (hosting, plantillas, anclas) típicas de granjas [3]?

---

## (d) Métodos y *datasets* reutilizables directamente

| Recurso | De | Para qué nos sirve | Acceso |
|---|---|---|---|
| Estimador poblacional MLE de texto LLM | Liang et al. [101][103] | Prevalencia sintética a nivel corpus sin clasificar uno por uno | Paper (método) |
| Bayesiano con corrección de FPR y FNR | Visokay et al. [110] | Intervalos honestos de prevalencia por nicho | Paper (abstract leído) |
| Detector abierto de Pangram (`editlens_Llama-3.2-3B`, umbral 0.2) | Pew [109] | Detector reproducible y calibrado | Pesos abiertos según Pew |
| Binoculars / Fast-DetectGPT | [12][13] | Detectores *zero-shot* abiertos para triangular | GitHub |
| RAID | [20] | Calibrar y estresar nuestro detector | Dataset + *leaderboard* |
| Protocolo de anotación con "expertos en LLM" | [22] | Conjunto de oro humano barato | Dataset publicado |
| Exceso de vocabulario | Kobak [104]; Pew [109] | Señal léxica barata y explicable | Paper |
| GEO-bench | [46] | Línea base de visibilidad | GitHub |
| C-SEO Bench | [52] | Evaluación multi-actor de GEO | GitHub y Hugging Face |
| Datos y código de Chen y Koudas | [59] | Replicar la descomposición recuperación vs página | Liberados (según el abstract) |
| geo-citation-lab | [66] | 602 *prompts*, 21K citas, 72 rasgos | GitHub |
| AI Search Arena | [54] | 366K citas de OpenAI, Perplexity y Google | Datos de LMArena (verificar acceso y licencia) |
| ConflictingQA | [47] | Qué evidencia convence a los LLM | GitHub |
| Redes de coordinación (bipartita de huellas) | Pacheco [34] | Detectar redes de colocación GEO | Paper (método; código por verificar) |
| TwiBot-22, BotSim-24 | [35][40] | Entrenar y evaluar detección de bots con LLM | Datasets |
| WEBSPAM-UK2007 + rasgos de enlace | Becchetti [3] | Línea base de *link spam* por host | Dataset histórico |
| TrustRank / SpamRank | [1][2] | Propagar "humanidad" o "sintético" en el grafo de hosts | Algoritmo |
| Datos de Bevendorff (webis-de/ECIR-24) | [4] | SERPs longitudinales de reseñas | GitHub |
| ACES / Magentic Marketplace | [81][82] | Sandbox de agentes compradores | Open source |
| Muestreo de Common Crawl de Pew | [109] | Diseño muestral reproducible (10K/*crawl*) | Metodología pública |

---

## Ángulos de proyecto que detecté

1. **Observatorio de procedencia de citas** (la versión fuerte de la idea 1 del plan). Es un *pipeline* que, para un panel fijo de consultas comerciales en inglés por nicho, consulta cada semana los motores de IA vía API y SERPs. Guarda las citas, descarga las páginas citadas y estima: (a) la prevalencia sintética con corrección bayesiana [110], (b) la centralidad del host en el grafo de Common Crawl, (c) si la página pertenece a una red coordinada [34][43] y (d) si contiene inyección oculta [79]. Su aporte es medir **lo que los usuarios ven**, no lo que existe. Ningún paper lo hace de forma longitudinal.
2. **"SynthRank": TrustRank volteado sobre el grafo de hosts.** Se propaga una puntuación de "humanidad" desde semillas confiables (.gov, .edu y medios verificados) y una de "sintético" desde granjas conocidas (lista de NewsGuard [112], detector). Luego se prueba si predice qué hosts citan los motores de IA. Revive la línea de [1–3] con detectores modernos y responde a la pregunta 16.
3. **Simulador multiagente de ecosistema GEO.** Agentes creadores optimizan contra un motor real vía API o un *ranker* replicado, al estilo de CHASE [63], C-SEO Bench [52] y Toolflation [83]. El simulador mide la homogeneización, la ganancia marginal por adoptante y la caída de calidad, y prueba defensas. Es un *workflow* multiagente de alta complejidad y no toca la web real. Prueba la tesis de que la distribución es de suma cero cuando todos optimizan.
4. **Detector de redes de colocación UGC en inglés**, una réplica de GEOHunter [43]. Combina coordinación de cuentas [34], texto IA y presencia en citas. Tiene valor defensivo claro y es fácil de defender ética y académicamente.
5. **Separador de causas de pérdida de tráfico.** Un modelo que descompone la caída de visitas de un sitio en resúmenes de IA, bots reclasificados y estacionalidad, inspirado en el caso de Wikimedia [96] y en el panel de Pew [95]. Es más difícil por la falta de datos de clics; solo es viable con Search Console propio o de terceros.
6. **Auditor de métricas de "visibilidad en IA".** Mide cuánto cambia el puntaje de una marca según el corpus de *prompts*, el idioma o la ubicación y la versión del modelo [61][64]. Es un producto que la industria no tiene, porque las herramientas comerciales reportan un solo número.

---

## Huecos y preguntas abiertas

- **No hay medición longitudinal pública** de qué citan los motores de IA. Todo son fotos de 1 a 3 meses [57][59][60], y las versiones de los modelos cambian cada pocas semanas [61].
- **Nadie une prevalencia sintética, grafo y citas.** Las tres literaturas (temas 1–2, 6 y 9) se citan poco entre sí. Visokay et al. [110] es el primer puente y no mira citas.
- **El colapso en la recuperación no tiene nombre ni medición.** Toda la literatura de colapso es sobre entrenamiento. El ciclo "contenido IA → recuperado → citado → copiado" es plausible por [48][50][57], pero no está medido.
- **El GEO coordinado solo está medido en China** [43]. En el ecosistema anglo hay anécdotas de industria, no papers.
- **Los efectos de GEO no sobreviven bien fuera del laboratorio** [52][58][62]. La recomendación honesta para el inbound es "consigue cobertura de terceros y sé recuperable", no "reescribe con estadísticas". Esto **matiza la narrativa** del proyecto: la distribución en IA se gana sobre todo con presencia en fuentes que el recuperador encuentra y con memoria de marca [59], no con trucos de página.
- **La detección de texto asistido y corto sigue débil** [24]. Cualquier cifra de "% sintético" debe darse con intervalo y método.
- **Acceso a datos de bots:** sin API de X, la investigación migra a plataformas abiertas. Bluesky tiene un *firehose* público por AT Protocol. Esto lo afirmo de conocimiento general y no lo verifiqué en esta sesión.
- **Atención:** no hay estimación causal de **redistribución** de la atención entre emisores (marcas grandes vs pequeñas) en motores de IA. [60] sugiere una escalera de 73 % / 44 % / 11 % por tamaño de marca, pero viene de un proveedor (Ranqo) y es un preprint.
- **Persuasión fuera del laboratorio:** los RCT son enormes, pero el único "experimento de campo" (Zúrich) es éticamente inválido y no está publicado [93].
- **Verificaciones pendientes por presupuesto de búsqueda:** venues de [28], [31], [89], [97] y [102]; la cifra publicada de [87]; detalles de [110] más allá del abstract; disponibilidad real de los pesos del detector abierto de Pangram fuera de lo que dice Pew.

---

## Fuentes

Fecha = publicación (o versión v1 en arXiv). Todas consultadas el 2026-11-25.

1. Gyöngyi, Garcia-Molina, Pedersen. *Combating Web Spam with TrustRank*. VLDB 2004. https://vldb.org/conf/2004/RS15P3.PDF (2004)
2. Benczúr, Csalogány, Sarlós, Uher. *SpamRank – Fully Automatic Link Spam Detection*. AIRWeb 2005. https://dblp.org/rec/conf/airweb/BenczurCSU05.html (2005-05)
3. Becchetti, Castillo, Donato, Baeza-Yates, Leonardi. *Link analysis for Web spam detection*. ACM TWEB 2(1). https://doi.org/10.1145/1326561.1326563 (2008-02)
4. Bevendorff, Wiegmann, Potthast, Stein. *Is Google Getting Worse?* ECIR 2024. https://doi.org/10.1007/978-3-031-56063-7_4 ; datos: https://github.com/webis-de/ECIR-24 (2024-03)
5. Zhang Y. et al. *Into the Dark: Unveiling Internal Site Search Abused for Black Hat SEO*. USENIX Security 2024. https://www.usenix.org/conference/usenixsecurity24/presentation/zhang-yunyi-dark (2024-08)
6. Chen P. et al. *Unveiling the Resilience of LLM-Enhanced Search Engines against Black-Hat SEO Manipulation*. WWW 2026. https://arxiv.org/abs/2603.25500 (2026-03-26)
7. Frieß et al. *Cloudy with a Chance of Cyberattacks: Dangling Resources Abuse on Cloud Platforms*. NSDI 2024. https://arxiv.org/abs/2403.19368 (2024-03-28)
8. Brin, Page. *The Anatomy of a Large-Scale Hypertextual Web Search Engine*. WWW7. http://infolab.stanford.edu/~backrub/google.html (1998)
9. Cobertura de la filtración de Google Content Warehouse API. https://searchengineland.com/google-document-leak-seo-theory-446262 ; https://www.searchenginejournal.com/google-search-leak-conflicting-signals-unanswered-questions/517669/ (2024-05)
10. *US v. Google*, fallo de remedios. https://techcrunch.com/2025/09/02/google-avoids-break-up-faces-new-oversight-in-search-antitrust-trial/ ; https://techpolicy.press/without-a-payment-ban-what-can-we-expect-from-the-us-v-google-data-sharing-remedies (2025-09-02)
11. Mitchell et al. *DetectGPT*. ICML 2023. https://arxiv.org/abs/2301.11305 (2023-01-26)
12. Bao et al. *Fast-DetectGPT*. ICLR 2024. https://arxiv.org/abs/2310.05130 (2023-10-08)
13. Hans et al. *Spotting LLMs With Binoculars*. https://arxiv.org/abs/2401.12070 (2024-01-22)
14. Kirchenbauer et al. *A Watermark for Large Language Models*. ICML 2023. https://arxiv.org/abs/2301.10226 (2023-01-24)
15. Kirchenbauer et al. *On the Reliability of Watermarks for LLMs*. ICLR 2024. https://arxiv.org/abs/2306.04634 (2023-06-07)
16. Dathathri et al. *Scalable watermarking for identifying large language model outputs*. Nature 634. https://www.nature.com/articles/s41586-024-08025-4 ; https://github.com/google-deepmind/synthid-text (2024-10-23)
17. Krishna et al. *Paraphrasing evades detectors of AI-generated text, but retrieval is an effective defense*. NeurIPS 2023. https://arxiv.org/abs/2303.13408 (2023-03-23)
18. Sadasivan et al. *Can AI-Generated Text be Reliably Detected?* TMLR. https://arxiv.org/abs/2303.11156 (2023-03-17)
19. Jovanović, Staab, Vechev. *Watermark Stealing in LLMs*. ICML 2024. https://arxiv.org/abs/2402.19361 (2024-02-29)
20. Dugan et al. *RAID*. ACL 2024. https://arxiv.org/abs/2405.07940 (2024-05-13)
21. Liang et al. *GPT detectors are biased against non-native English writers*. Patterns. https://arxiv.org/abs/2304.02819 (2023-04-06)
22. Russell, Karpinska, Iyyer. *People who frequently use ChatGPT for writing tasks are accurate and robust detectors of AI-generated text*. ACL 2025. https://aclanthology.org/2025.acl-long.267 (2025-01-26)
23. Emi, Spero. *Technical Report on the Pangram AI-Generated Text Classifier*. https://arxiv.org/abs/2402.14873 (2024-02-21) ; Pangram 4 model card: https://www.pangram.com/research/model-card/pangram-4 (2026-07-29)
24. Jabarian, Imas. *Artificial Writing and Automated Detection*. NBER WP 34223. https://www.nber.org/papers/w34223 (2025-09)
25. Shumailov et al. *AI models collapse when trained on recursively generated data*. Nature 631:755–759. https://www.nature.com/articles/s41586-024-07566-y (2024-07-24)
26. Alemohammad et al. *Self-Consuming Generative Models Go MAD*. https://arxiv.org/abs/2307.01850 (2023-07-04)
27. Dohmatob et al. *A Tale of Tails: Model Collapse as a Change of Scaling Laws*. ICML 2024. https://arxiv.org/abs/2402.07043 (2024-02-10)
28. Gerstgrasser et al. *Is Model Collapse Inevitable?* https://arxiv.org/abs/2404.01413 (2024-04-01)
29. Schaeffer, Kazdan, Arulandu, Koyejo. *Position: Model Collapse Does Not Mean What You Think*. https://arxiv.org/abs/2503.03150 (2025-03-05)
30. Kang et al. *Demystifying Synthetic Data in LLM Pre-training*. EMNLP 2025. https://arxiv.org/abs/2510.01631 (2025-10-02)
31. Longpre et al. *Consent in Crisis: The Rapid Decline of the AI Data Commons*. https://arxiv.org/abs/2407.14933 (2024-07-20)
32. Le. *Who Pays for the Knowledge Models Copy? Model Collapse as Lossy Transmission and Rogers' Paradox*. https://arxiv.org/abs/2611.06022 (2026-11-04)
33. Sayyadiharikandeh et al. *Detection of Novel Social Bots by Ensembles of Specialized Classifiers*. CIKM 2020. https://arxiv.org/abs/2006.06867 (2020-06-11) ; Botometer X (modo archivo, datos previos a jun-2023): https://github.com/osome-iu/botometer-python (2024-06)
34. Pacheco et al. *Uncovering Coordinated Networks on Social Media*. ICWSM 2021. https://arxiv.org/abs/2001.05658 (2020-01-16)
35. Feng et al. *TwiBot-22*. NeurIPS 2022 D&B. https://arxiv.org/abs/2206.04564 (2022-06-09)
36. Hickey et al. *Auditing Elon Musk's Impact on Hate Speech and Bots*. ICWSM 2023. https://ojs.aaai.org/index.php/ICWSM/article/view/22222 (2023-06)
37. Yang, Menczer. *Anatomy of an AI-powered malicious social botnet*. JQD:DM. https://arxiv.org/abs/2307.16336 (2023-07-30)
38. Yang, Singh, Menczer. *Characteristics and prevalence of fake social media profiles with AI-generated faces*. JOTS. https://arxiv.org/abs/2401.02627 (2024-01-05)
39. Feng et al. *What Does the Bot Say?* ACL 2024. https://arxiv.org/abs/2402.00371 (2024-02-01)
40. Qiao et al. *BotSim: LLM-Powered Malicious Social Botnet Simulation*. https://arxiv.org/abs/2412.13420 (2024-12-18)
41. Ng, Carley. *Are LLM-Powered Social Media Bots Realistic?* SBP-BRiMS 2025. https://arxiv.org/abs/2508.00998 (2025-08-01)
42. Wang et al. *TRACE-Bot*. https://arxiv.org/abs/2604.02147 (2026-04-02)
43. Tang S. et al. *GEOHunter: Mapping a Generative Engine Optimization Network in the Wild*. https://arxiv.org/abs/2611.26564 (2026-11-19)
44. OpenAI. *Disrupting malicious uses of AI: October 2025*. https://openai.com/global-affairs/disrupting-malicious-uses-of-ai-october-2025 (2025-10-07)
45. Liu, Zhang, Liang. *Evaluating Verifiability in Generative Search Engines*. Findings EMNLP 2023. https://arxiv.org/abs/2304.09848 (2023-04-19)
46. Aggarwal et al. *GEO: Generative Engine Optimization*. KDD 2024. https://arxiv.org/abs/2311.09735 (2023-11-16)
47. Wan, Wallace, Klein. *What Evidence Do Language Models Find Convincing?* ACL 2024. https://arxiv.org/abs/2402.11782 (2024-02-19)
48. Dai et al. *Neural Retrievers are Biased Towards LLM-Generated Content*. KDD 2024. https://arxiv.org/abs/2310.20501 (2023-10-31)
49. Huang W. et al. *Relevance Supervision Can Teach Neural Retrievers to Prefer LLM-Generated Text*. https://arxiv.org/abs/2604.06163 (2026-04-07)
50. Laurito et al. *AI–AI bias*. PNAS 122(31) e2415697122. https://doi.org/10.1073/pnas.2415697122 ; https://arxiv.org/abs/2407.12856 (2025)
51. Algaba et al. *LLMs Reflect Human Citation Patterns with a Heightened Citation Bias*. https://arxiv.org/abs/2405.15739 (2024-05-24)
52. Puerto et al. *C-SEO Bench: Does Conversational SEO Work?* NeurIPS 2025 D&B. https://arxiv.org/abs/2506.11097 (2025-06-06)
53. Chen M., Wang, Chen K., Koudas. *Generative Engine Optimization: How to Dominate AI Search*. https://arxiv.org/abs/2509.08919 (2025-09-10)
54. Yang K.-C. *News Source Citing Patterns in AI Search Systems*. https://arxiv.org/abs/2507.05301 (2025-07-07)
55. Minici et al. *Auditing LLM Editorial Bias in News Media Exposure*. https://arxiv.org/abs/2510.27489 (2025-10-31)
56. Huang M. et al. *Answer Bubbles: Information Exposure in AI-Mediated Search*. EMNLP 2026. https://arxiv.org/abs/2603.16138 (2026-03-17)
57. Allaham, Diakopoulos. *Synthetic Sources? Auditing Generative Search Engine Citations for Evidence of AI-Generated Sources*. AIES 2026. https://arxiv.org/abs/2605.23684 (2026-05-22)
58. Kim et al. *SAGEO Arena*. KDD 2026. https://arxiv.org/abs/2602.12187 (2026-02-12)
59. Chen M., Koudas. *What Drives AI Citations? Content, Retrieval and Model Knowledge in GEO*. https://arxiv.org/abs/2610.15033 (2026-10-10)
60. Kumar P. *Generative Engine Optimization at Scale: Measuring Brand Visibility Across AI Search Engines*. https://arxiv.org/abs/2606.20065 (2026-06-18)
61. Jiang et al. *Understanding ChatGPT Citations: Evidence from Production Web Search Across Model Generations*. https://arxiv.org/abs/2610.15382 (2026-10-11)
62. Kong et al. *Do GEO Gains Survive the Live Web? (LIVE-GEO)*. https://arxiv.org/abs/2611.01126 (2026-10-31)
63. Gao et al. *CHASE*. COLM 2026. https://arxiv.org/abs/2608.30466 (2026-08-31)
64. Martinez. *Measuring GEO Visibility: Prompt Corpora Define the Answer Market*. https://arxiv.org/abs/2609.06811 (2026-09-06)
65. Tian et al. *Diagnosing and Repairing Citation Failures in GEO* (AgentGEO). NeurIPS 2026. https://arxiv.org/abs/2603.09296 (2026-03-10)
66. Zhang K. et al. *From Citation Selection to Citation Absorption*. https://arxiv.org/abs/2604.25707 (2026-04-28)
67. Vishwakarma et al. *What Gets Cited: Competitive GEO in AI Answer Engines*. https://arxiv.org/abs/2605.25517 (2026-05-25)
68. Tow Center / CJR. *We compared eight AI search engines. They're all bad at citing news*. https://www.cjr.org/tow_center/we-compared-eight-ai-search-engines-theyre-all-bad-at-citing-news.php (2025-03-05)
69. Narayanan Venkit et al. *Search Engines in an AI Era: The False Promise of Factual and Verifiable Source-Cited Responses*. https://arxiv.org/abs/2410.22349 (2024-10-15)
70. Greshake et al. *Not what you've signed up for*. https://arxiv.org/abs/2302.12173 (2023-02-23)
71. Zhong et al. *Poisoning Retrieval Corpora by Injecting Adversarial Passages*. EMNLP 2023. https://arxiv.org/abs/2310.19156 (2023-10-29)
72. Carlini et al. *Poisoning Web-Scale Training Datasets is Practical*. IEEE S&P 2024. https://arxiv.org/abs/2302.10149 (2023-02-20)
73. Zou et al. *PoisonedRAG*. USENIX Security 2025. https://arxiv.org/abs/2402.07867 (2024-02-12)
74. Shafran, Schuster, Shmatikov. *Machine Against the RAG*. USENIX Security 2025. https://arxiv.org/abs/2406.05870 (2024-06-09)
75. Kumar, Lakkaraju. *Manipulating Large Language Models to Increase Product Visibility*. https://arxiv.org/abs/2404.07981 (2024-04-11)
76. Pfrommer et al. *Ranking Manipulation for Conversational Search Engines*. EMNLP 2024. https://arxiv.org/abs/2406.03589 (2024-06-05)
77. Nestaas, Debenedetti, Tramèr. *Adversarial Search Engine Optimization for LLMs*. ICLR 2025. https://arxiv.org/abs/2406.18382 (2024-06-26)
78. Souly et al. *Poisoning Attacks on LLMs Require a Near-constant Number of Poison Samples*. https://arxiv.org/abs/2510.07192 (2025-10-08)
79. Khodayari et al. *Indirect Prompt Injection in the Wild*. https://arxiv.org/abs/2604.27202 (2026-04-29)
80. Google Threat Intelligence. *AI threats in the wild: The current state of prompt injections on the web*. https://blog.google/security/prompt-injections-web/ (2026)
81. Allouah et al. *What Is Your AI Agent Buying?* https://arxiv.org/abs/2508.02630 (2025-08-04)
82. Bansal et al. *Magentic Marketplace*. https://arxiv.org/abs/2510.25779 (2025-10-27)
83. Tang Z. et al. *Toolflation*. https://arxiv.org/abs/2610.28454 (2026-10-20)
84. Kriplani, Wang. *Characterizing Adversarial GEO via Implicit Brand Injection*. https://arxiv.org/abs/2611.04005 (2026-11-02)
85. Zheng et al. *Counter-GEO-Bench*. EMNLP 2026. https://arxiv.org/abs/2609.02316 (2026-09-02)
86. Zhang S., Xiao. *VoteGEO-Bench*. https://arxiv.org/abs/2610.21330 (2026-10-15)
87. Salvi et al. *On the Conversational Persuasiveness of LLMs: A RCT*. Nat. Hum. Behav. 2025. https://arxiv.org/abs/2403.14380 (2024-03-21)
88. Costello, Pennycook, Rand. *Durably reducing conspiracy beliefs through dialogues with AI*. Science 385. https://doi.org/10.1126/science.adq1814 (2024-09-13)
89. Hackenburg et al. *Evidence of a log scaling law for political persuasion with LLMs*. https://arxiv.org/abs/2406.14508 (2024-06-20)
90. Hackenburg, Tappin et al. *The levers of political persuasion with conversational AI*. Science 390(6777). https://doi.org/10.1126/science.aea3884 ; https://arxiv.org/abs/2507.13919 (2025-12-04)
91. Lin et al. *Persuading voters using human–artificial intelligence dialogues*. Nature 648. https://www.nature.com/articles/s41586-025-09771-9 (2025-12)
92. Liu, Salvi, Schoenegger et al. *When LLMs are More Persuasive Than Incentivized Humans, and Why*. https://arxiv.org/abs/2505.09662 (2025-05-14)
93. NPR. *A controversial experiment on Reddit reveals the persuasive powers of AI*. https://www.npr.org/2025/05/07/nx-s1-5387701/a-controversial-experiment-on-reddit-reveals-the-persuasive-powers-of-ai (2025-05-07)
94. del Rio-Chanona, Laurentsyeva, Wachs. *Large language models reduce public knowledge sharing on online Q&A platforms*. PNAS Nexus 3, pgae400. https://doi.org/10.1093/pnasnexus/pgae400 (2024)
95. Pew Research Center. *Google users are less likely to click on links when an AI summary appears in the results*. https://www.pewresearch.org/short-reads/2025/07/22/google-users-are-less-likely-to-click-on-links-when-an-ai-summary-appears-in-the-results/ (2025-07-22)
96. TechCrunch sobre Wikimedia. *Wikipedia says traffic is falling due to AI search summaries and social video*. https://techcrunch.com/2025/10/18/wikipedia-says-traffic-is-falling-due-to-ai-search-summaries-and-social-video (2025-10-18)
97. Yao et al. *Human vs. Generative AI in Content Creation Competition: Symbiosis or Conflict?* https://arxiv.org/abs/2402.15467 (2024-02-23)
98. Simon, H. A. "Designing Organizations for an Information-Rich World", en Greenberger (ed.), *Computers, Communications, and the Public Interest*. Johns Hopkins Press, pp. 40–41 (1971). Referencia de libro, sin URL abierta.
99. Thompson et al. *A Shocking Amount of the Web is Machine Translated*. Findings ACL 2024. https://arxiv.org/abs/2401.05749 (2024-01-11)
100. Hanley, Durumeric. *Machine-Made Media*. ICWSM 2024. https://arxiv.org/abs/2305.09820 (2023-05-16)
101. Liang et al. *Monitoring AI-Modified Content at Scale*. ICML 2024. https://arxiv.org/abs/2403.07183 (2024-03-11)
102. Liang et al. *Mapping the Increasing Use of LLMs in Scientific Papers*. https://arxiv.org/abs/2404.01268 (2024-04-01)
103. Liang et al. *The Widespread Adoption of LLM-Assisted Writing Across Society*. https://arxiv.org/abs/2502.09747 (2025-02-13)
104. Kobak et al. *Delving into LLM-assisted writing in biomedical publications through excess vocabulary*. Science Advances 11(27). https://arxiv.org/abs/2406.07016 (2025-07-02)
105. Brooks, Eggert, Peskoff. *The Rise of AI-Generated Content in Wikipedia*. https://arxiv.org/abs/2410.08044 (2024-10-10)
106. Sun et al. *Are We in the AI-Generated Text World Already?* ACL 2025. https://arxiv.org/abs/2412.18148 (2024-12-24)
107. La Cava, Aiello, Tagarelli. *Machines in the Crowd? Measuring the Footprint of Machine-Generated Text on Reddit*. https://arxiv.org/abs/2510.07226 (2025-10-08)
108. Dolezal, Alam, Graham, Bohacek. *The Impact of AI-Generated Text on the Internet*. https://arxiv.org/abs/2604.26965 (2026-04-14)
109. Pew Research Center. *How much of the internet is written with AI?* https://www.pewresearch.org/data-labs/2026/08/20/how-much-of-the-internet-is-written-with-ai/ ; metodología: https://www.pewresearch.org/data-labs/2026/08/20/methodology-ai-content/ (2026-08-20)
110. Visokay et al. *The uneven rise of AI-generated web content*. https://arxiv.org/abs/2610.36631 (2026-10-27)
111. Graphite (vía Axios). *AI writing hasn't overwhelmed the web yet*. https://www.axios.com/2025/10/14/ai-generated-writing-humans (2025-10-14) ; seguimiento 2026: https://searchengineland.com/nearly-half-online-articles-ai-generated-study-478233 (2026)
112. NewsGuard. *AI Tracking Center* y comunicado del *datastream*. https://www.newsguardtech.com/special-reports/ai-tracking-center/ ; https://newsguardtech.com/press/newsguard-launches-real-time-ai-content-farm-detection-datastream-to-counter-onslaught-of-ai-slop-in-news (2026-03-17)
113. Muzumdar et al. *The Dead Internet Theory: A Survey on Artificial Interactions and the Future of Social Media*. https://arxiv.org/abs/2502.00007 (2025-01-06)

---

## Verificación independiente

Revisión hecha el 2026-11-25 por un verificador aparte. Abrí cada fuente citada (abstract y, cuando existía, el texto completo en arXiv HTML) y busqué una segunda fuente. El presupuesto de búsqueda web de la sesión se agotó a mitad de la revisión, así que en los papers de 2026 la "segunda fuente" casi siempre es el texto completo del mismo paper, los metadatos de Crossref o la página de metodología, no cobertura independiente. Science (403) y Nature (redirige a inicio de sesión) no se pudieron abrir directamente.

| # | Afirmación | Veredicto | Detalle | Fuente |
|---|---|---|---|---|
| 1 | Pew: 10 % de las páginas en inglés del *crawl* de jul-2026 con señales de IA; 35 % de las fechadas después de ChatGPT (Open Pangram `editlens_Llama-3.2-3B`, umbral 0.2) | confirmado | Página principal: "Of all the pages in this sample, 10% show significant signs of AI authorship" (10K páginas de jul-2026). Metodología: 49 *crawls*, 490K páginas, umbral ≥0.2 y "35% of pages in the July 2026 crawl with post-ChatGPT publication dates". Solo 10–15 % de las páginas trae fecha y no es submuestra aleatoria. Autores: Bestvater, Smith, TerBush, Baronavski y Chavda. **Ojo en el cuerpo del reporte:** Pew no publica un "FPR ~1 %". Dice que el modelo abierto estimó ~1 % de IA en los *crawls* tempranos y de ahí infiere un FPR mayor que el de Pangram 3.3. Además, .com 9.35 / .org 4.59 / .edu 1.03 / .gov 0.76 es la fila de **ene-2026** de la tabla, no de jul-2026. | https://www.pewresearch.org/data-labs/2026/08/20/methodology-ai-content/ ; https://www.pewresearch.org/data-labs/2026/08/20/how-much-of-the-internet-is-written-with-ai/ |
| 2 | Dolezal et al.: ~35 % de los sitios nuevos a mediados de 2025 con IA (Internet Archive); sin evidencia de menor exactitud factual | confirmado | Autores: Dolezal, Alam, Graham y Bohacek, 14-abr-2026. El texto dice "**as much as** 35% of websites uploaded … in a given month", es decir, un máximo mensual. Detector: Pangram v3 comercial. Muestra objetivo de 10K URLs por mes (ago-2022 a may-2025); no se reporta el número final analizado. Exactitud: "no statistically significant evidence", con ρ = −0.19 y p = 0.27, una prueba de poca potencia. Es ausencia de evidencia, no evidencia de que la exactitud no baje. | https://arxiv.org/abs/2604.26965 ; https://arxiv.org/html/2604.26965 |
| 3 | Visokay et al.: el texto IA es más común y crece más rápido en las páginas menos centrales del grafo; el nivel más central es el menos sintético (>5M páginas) | confirmado | Ahora verificado con el texto completo: 5,118,347 páginas de 505,974 dominios en 71 *snapshots* de Common Crawl (ene-2019 a ago-2026). Los niveles se definen por PageRank: Top 11.6 % (IC 11.2–11.9) vs Tail 27.5 % (26.5–28.4). Los dos niveles menos centrales explican 78.8 % del aumento neto. **Contradice otra parte del reporte:** estima que **~1 de cada 4 páginas rastreables** tenía texto IA en ago-2026 (IC 22.9–24.4 %), 32.8 % de las páginas solo en inglés y 29.5 % de las .com, contra .edu 6.1 % y .gov 5.8 %. | https://arxiv.org/abs/2610.36631 ; https://arxiv.org/html/2610.36631v1 |
| 4 | Allaham y Diakopoulos: ~16 % de las fuentes citadas por ChatGPT, Copilot, Gemini y Perplexity (712 consultas de política, salud y ambiente) muestra evidencia de IA | confirmado | AIES 2026 según los comentarios de arXiv. El ~16 % sale de 3,056 fuentes marcadas (Pangram: "Highly Likely AI" + "Likely AI") entre **19,154 fuentes que se pudieron descargar**, que son el 72.9 % de 26,266 únicas. No es sobre todas las citadas. Los autores lo llaman **cota inferior** (FNR estimado de 31.4 %). Usa un solo detector y no reporta intervalo. | https://arxiv.org/abs/2605.23684 ; https://arxiv.org/html/2605.23684v1 |
| 5 | GEOHunter: red GEO pagada (1,985 cuentas, 466,357 colocaciones en UGC chino) aporta 4.5–20 % de las páginas citadas recuperables en 9 motores; sus clientes aparecen en 52 % de las respuestas | corregido | Las cifras existen, pero faltan dos precisiones. (a) El rango 4.5–20 % depende de qué tan estricta es la regla de atribución. (b) El 52 % se mide en **8 de los 9 motores**, contra 68 % de los líderes de categoría. Es un *preprint* publicado 6 días antes de este corte (19-nov-2026), sin revisión por pares. El texto completo no estaba disponible en HTML. Autores: Sean Tang, Peiran Wang, Ying Li, Esha Shivakumar, Tao Meng y Yuan Tian. | https://arxiv.org/abs/2611.26564 |
| 6 | Chen y Koudas: en ChatGPT la recuperación explica 32 % de qué páginas se citan vs 2.8 % de las propiedades de la página (158,099 respuestas, 468,037 citas) | corregido | Las dos cifras son correctas, pero no salen del conjunto completo de 158K/468K. Son la variación **dentro de un mismo sitio** en las citas de 90 días de ChatGPT, en el mercado de consumo (651 consultas, 6,178 páginas de 362 sitios). Para la recuperación el IC 95 % va de 24 a 42 %. **Entre sitios, las propiedades de la página explican 42 %** (sec. 5.1), así que "la página explica poco" solo vale dentro de un sitio. En el mercado B2B el resultado es 30 % vs 10 % y la diferencia no es significativa. | https://arxiv.org/abs/2610.15033 ; https://arxiv.org/html/2610.15033 |
| 7 | GEO: hasta +40 % de visibilidad (GEO-bench, entorno controlado); C-SEO Bench: la mayoría de los métodos es ineficaz o dañina | confirmado | Aggarwal et al.: "GEO can boost visibility by up to 40%" (KDD 2024; v1 del 16-nov-2023). Puerto et al. (NeurIPS D&B 2025): los métodos C-SEO son "largely ineffective but also frequently have a negative impact". La ganancia cae con más adoptantes. | https://arxiv.org/abs/2311.09735 ; https://arxiv.org/abs/2506.11097 |
| 8 | Pew 2025: con resumen de IA se hace clic en un resultado tradicional en 8 % de las visitas vs 15 % sin resumen (900 adultos, mar-2025) | confirmado | Navegación del 1 al 31 de marzo de 2025 (KnowledgePanel Digital); las SERPs se recolectaron del 7 al 17 de abril de 2025. Solo 1 % de las visitas hizo clic dentro del resumen. | https://www.pewresearch.org/short-reads/2025/07/22/google-users-are-less-likely-to-click-on-links-when-an-ai-summary-appears-in-the-results/ |
| 9 | Stack Overflow: −25 % frente a contrafactuales a los 6 meses (el *preprint* decía 16 %; citar la versión publicada) | corregido | El −25 % es correcto (PNAS Nexus 3(9), 11-sep-2024), pero es el efecto **al final** de los 6 meses y los autores lo llaman cota inferior. El mismo artículo publicado estima un **promedio de 15 %** en esos 6 meses. El 16 % del *preprint* v1 era una estimación promedio de diferencias en diferencias sobre posts semanales. Las dos cifras miden cosas distintas: el 16 % no quedó "superado". Hay que decir "−25 % a los 6 meses (−15 % en promedio)". | https://doi.org/10.1093/pnasnexus/pgae400 ; https://arxiv.org/abs/2307.07367v1 |
| 10 | Hackenburg et al.: N=76,977 y 19 LLM; el *post-training* sube la persuasión hasta +51 % y el *prompting* hasta +27 %; donde sube la persuasión baja la exactitud | confirmado | Crossref: Science 390(6777), eaea3884, 2025-12-04. Abstract de arXiv 2507.13919: 3 experimentos, 707 temas y 466,769 afirmaciones verificadas. Las cifras +51 % y +27 % coinciden. La página de Science dio 403. | https://doi.org/10.1126/science.aea3884 ; https://arxiv.org/abs/2507.13919 ; https://api.crossref.org/works/10.1126/science.aea3884 |
| 11 | Souly et al.: 250 documentos envenenados comprometen modelos de 600M a 13B sin importar el tamaño del corpus | confirmado | "Near-constant number of documents regardless of dataset size". Probaron de 6B a 260B *tokens* (Chinchilla-óptimo), y los modelos grandes vieron más de 20 veces más datos limpios. El alcance son *backdoors* estrechos en un entorno de preentrenamiento controlado, no la manipulación general de un modelo en producción. Es *preprint*. | https://arxiv.org/abs/2510.07192 |
| 12 | MAL ATRIBUIDO "57 % de la web traducida por máquina": el paper dice 57.1 % de las ORACIONES de MWccMatrix en tuplas de 3+ idiomas | confirmado | Sec. 4.2: "Of the 6.38B sentences in our 2.19B translation tuples, 3.63B (57.1%) are in multi-way parallel (3+ languages) tuples". El abstract dice que este contenido "dominates the translations in lower resource languages". Findings ACL 2024. La etiqueta de mal atribuido es correcta. | https://arxiv.org/abs/2401.05749 ; https://arxiv.org/html/2401.05749v2 |

### Problemas generales

1. **La "convergencia" en ~10 % del total es falsa** (sección 9 y tabla (b)). Para ago-2026, Visokay et al. [110] estiman ~24 % de las páginas rastreables, 32.8 % de las páginas en inglés y 29.5 % de las .com. Pew [109] da 10 % del total y ~9 % de las .com. Para .edu/.gov, Pew da ~1 % y Visokay 6 %. Según el método (umbral fijo o corrección bayesiana de FNR, inglés o multilingüe), las estimaciones cambian 2–3x. En la presentación conviene dar **un rango con el método al lado**, no una cifra única.
2. **Casi todas las cifras de prevalencia dependen del mismo proveedor (Pangram).** Pew usa Open Pangram, Dolezal Pangram v3, Allaham Pangram y Visokay Open Pangram como detector principal. Cuando coinciden, eso no equivale a una réplica independiente: sus errores pueden estar correlacionados. La validación independiente de Pangram que cita el reporte se reduce a un *working paper* sin revisión [24], y el reporte no menciona esta dependencia de un solo proveedor.
3. **El ~35 % de Pew y el ~35 % de Dolezal no miden lo mismo.** Pew mide páginas con fecha posterior a ChatGPT dentro del *crawl* de jul-2026, que son una submuestra no aleatoria del 10–15 %. Dolezal mide el máximo mensual de sitios nuevos entre 2022 y 2025 con otro detector. Decir que "llegan al mismo ~35 %" sugiere una réplica que no existe; Pew solo dice "broadly consistent".
4. **"Pero no menor exactitud factual" [108] exagera.** El paper reporta ausencia de evidencia significativa (ρ = −0.19, p = 0.27) con poca potencia. Debe decir "sin evidencia significativa de menor exactitud".
5. **Chen y Koudas [59] se usan más allá de lo que muestran.** El 32 % vs 2.8 % es una comparación dentro de un mismo sitio en un solo mercado. Entre sitios, las propiedades de la página explican 42 %. La conclusión del reporte, "no con trucos de página", es más fuerte de lo que el paper permite.
6. **Detalles de Pew mal transcritos:** el "FPR ~1 %" no es un FPR reportado, y el desglose por dominio es de ene-2026, no de jul-2026.
7. **Salvi et al. [87]** se cita con la cifra del *preprint* (81.7 %, N=820). No pude abrir la versión de Nature Human Behaviour para confirmar la cifra publicada. No hay que usarla en la presentación hasta comprobarla.
8. **Mucho peso en *preprints* muy recientes y sin revisión:** GEOHunter (6 días), Le [32] (3 semanas), Kriplani [84], Visokay [110] (1 mes) y Chen y Koudas [59] (6 semanas). Tampoco verifiqué cifras ni venues de [6], [42], [49], [56], [58], [60]–[67], [79], [80], [83]–[86] ni [91] (Lin et al.: 3.9 pts en EE. UU. y ~10 pts en Canadá y Polonia). De los venues de 2026, solo AIES 2026 [57] quedó confirmado (comentarios de arXiv).
9. **Fuentes secundarias donde existe la primaria:** la filtración de Google [9] se cita con SEL/SEJ, *US v. Google* [10] con TechCrunch y TechPolicy en lugar del fallo, Wikimedia [96] con TechCrunch en lugar del blog Diff de Wikimedia, y Graphite [111] con Axios y SEL. Las cifras de industria (Graphite 49.9 % en el primer trimestre de 2026, NewsGuard 3,006 granjas) no se verificaron.
10. **Afirmaciones sin respaldo citado:** "la línea académica casi se apagó después de 2010" (sec. 1) y "solo entre agosto y noviembre de 2026 arXiv suma decenas de papers de GEO" (sec. 6) son impresiones del autor, sin conteo.
11. **Límites de esta verificación:** el presupuesto de búsqueda web se agotó tras la primera consulta, así que la segunda fuente de los papers de 2026 es su propio texto completo o Crossref, no cobertura independiente. La única excepción es Pew, que tiene cobertura en TechRadar, TNW y GovTech según los resultados de búsqueda.
