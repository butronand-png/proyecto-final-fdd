# 1. Cómo salieron al mercado los competidores (go-to-market)

Investigación hecha el 2026-12-03 para el frente 1 del encargo (`_encargo.md`). Solo se usaron búsquedas web y lectura de páginas públicas. No se contactó a nadie ni se usaron herramientas pagadas.

Formato de las citas: cada afirmación lleva su enlace y la fecha de la fuente. "Consultado 2026-12-03" quiere decir que la página no trae fecha y se leyó ese día (por ejemplo, páginas de precios). Las cifras que vienen de estimadores como Sacra, PricingSaaS o IndustryLens se marcan como **estimación** o **de segunda mano**.

---

## Resumen en 12 puntos

1. **Los primeros clientes llegaron por la red del fundador y por mucho outbound, no por estudios.** El primer cliente de Profound fue una agencia de branding grande, y su CEO venía de dirigir una agencia de marketing de influencers para marcas Fortune 500 ([TechCrunch, 2024-08-13](https://techcrunch.com/2024/08/13/move-over-seo-profound-is-helping-brands-with-ai-search-optimization)). Peec consiguió 8 o 9 cartas de intención con un prototipo hecho en día y medio, buscando a gente que ya publicaba sobre búsqueda con IA en LinkedIn y X. Le respondía alrededor del 4% de los contactados ([SaaS Club ep. 481, 2026](https://saasclub.io/podcast/ai-search-optimization-marius-meiners-peec-ai/)).
2. **Los estudios con datos propios llegaron después, cuando ya tenían datos a gran escala** (680 millones de citas, 1,500 millones de prompts). Sirven para hacer PR y captar leads, pero no explican cómo consiguieron a los primeros clientes.
3. **El software B2B fue el primer comprador.** "When we began, we saw more demand from software companies" ([Cadwallader en Sequoia, 2026-12-02](https://sequoiacap.com/podcast/from-seo-to-agent-led-growth-profounds-james-cadwallader/)). Los primeros clientes de Peec fueron n8n, Attio y ElevenLabs ([Sacra, 2026-07-14](https://sacra.com/research/peec-vs-profound/)). Esto respalda el cliente que proponemos.
4. **Las agencias son un canal grande.** Según Sacra, cerca de la mitad de los clientes de Peec son agencias (**estimación**, [Sacra, consultado 2026-12-03](https://sacra.com/c/peec/)). Peec, Scrunch y Profound les dan **auditorías gratis para prospectos** ("pitch projects" o licencias de prospección).
5. **Hay dos estrategias de precio que funcionaron y se contradicen.** Peec crece con planes desde €75–95 al mes y llegó a más de 20 M USD de ARR ([GlobeNewswire vía AiThority, 2026-11-03](https://aithority.com/machine-learning/peec-ai-doubles-revenue-in-six-months-to-hit-20m-arr/)). Profound, en cambio, **retiró sus planes de 99 y 399 USD en septiembre de 2026** y hoy solo vende Enterprise ([página de precios, FAQ actualizada 2026-11-16](https://www.tryprofound.com/pricing)).
6. **El mercado está saturado y ya se está consolidando.** Graphite cuenta 81 herramientas dedicadas a AEO. Las 19 que publican su financiamiento suman al menos 608.9 M USD ([Graphite, 2026-11-20](https://graphite.io/five-percent/research/aeo-tools)). Sitecore compró Scrunch (cerca de 225 M USD según Bloomberg, [Adweek, ~2026-06-03](https://www.adweek.com/media/sitecore-snaps-up-geo-startup-scrunch-for-225m/)), Bloomreach compró AthenaHQ ([2026-11-16](https://bloomreach.com/en/news/2026/as-ai-reshapes-how-consumers-discover-brands-bloomreach-acquires-aeo-leader-athenahq-to-turn-ai-visibility-into-measurable-revenue)) y Adobe anunció la compra de Semrush ([2025-11-19](https://news.adobe.com/news/2025/11/adobe-to-acquire-semrush)).
7. **Los precios bajaron mucho.** HubSpot ofrece un grader gratis sin cuenta y su producto AEO cuesta 50 USD al mes ([HubSpot, consultado 2026-12-03](https://www.hubspot.com/aeo-grader)). Evertune lanzó un plan Starter de 60 USD al mes el 2026-10-20 ([IndustryLens, captura 2026-11-21](https://industry-lens.com/companies/evertune)). Otterly cuesta desde 29 USD ([PricingSaaS, revisado 2026-11-23](https://pricingsaas.com/companies/otterly)).
8. **Los contenidos que más circularon** tenían una de cuatro formas: (a) un ranking simple de nombres famosos, como el de Profound sobre Wikipedia y Reddit; (b) una pregunta de interés general dada en exclusiva a un medio, como el estudio de Graphite con Axios sobre artículos escritos por IA; (c) un dato que movió una acción en bolsa (la caída de Reddit como fuente en ChatGPT); o (d) un ataque contra la propia categoría (SparkToro: "las listas casi nunca se repiten").
9. **Evidencia en contra (1).** Profound vende que captura respuestas "from the consumer experience, not API outputs" ([consultado 2026-12-03](https://tryprofound.com/aeo-report)). Un preprint encontró que la API de OpenAI coincide con solo el 22–23% de las páginas que cita ChatGPT ([SEJ, 2026-10-18](https://searchenginejournal.com/openais-api-only-partly-matched-chatgpts-citations-paper-finds/593304/)). Es la objeción "la API no es lo que ve el usuario", y nos toca de lleno.
10. **Evidencia en contra (2).** Según Profound, la capa de fuentes cambia más que la de marcas: tras un cambio de ChatGPT, 9 de cada 10 marcas líderes conservaron su lugar ([Profound, 2026-08-19](https://www.tryprofound.com/reports-guides/profound-index-report-summer-2026)). Según Graphite, las marcas que ChatGPT casi no nombra sin búsqueda siguen casi sin aparecer con búsqueda, aunque muchas páginas citadas las mencionen ([SEJ, 2026-10-26](https://searchenginejournal.com/chatgpt-brand-mentions-cited-pages-graphite/594379)). Las dos cosas sugieren que, en las marcas fuertes, quitar fuentes puede mover poco.
11. **Evidencia en contra (3).** Graphite ya hace experimentos con grupo de prueba y grupo control para sus clientes ([caso Webflow, 2026-01](https://graphite.io/five-percent/case-studies/webflow-llm-signups)), y en su estudio de octubre de 2026 activó y desactivó la búsqueda por API. Nuestra comparación "con búsqueda / sin búsqueda" no es única. No encontré a nadie que bloquee dominios en dosis crecientes como nosotros.
12. **Evidencia a favor.** El estudio de SparkToro y Gumshoe concluye que la métrica defendible es **la frecuencia de aparición en muchas corridas**, no la posición en la lista ([SEJ, 2026-01-30](https://www.searchenginejournal.com/ai-recommendations-change-nearly-every-query-sparktoro/566242)). Eso es justo lo que mide la tasa de recomendación de Quitafuentes.

---

## Tabla 1. Financiamiento y estado (a 2026-12-03)

| Empresa | Ronda | Monto | Fecha | Líder | Fuente |
|---|---|---|---|---|---|
| Profound | Seed | 3.5 M USD | 2024-08 | South Park Commons y otros | [TechCrunch, 2024-08-13](https://techcrunch.com/2024/08/13/move-over-seo-profound-is-helping-brands-with-ai-search-optimization) |
| Profound | Serie A | 20 M USD | 2025-06-19 | Kleiner Perkins | [PR Newswire vía Yahoo, 2025-06-19](https://finance.yahoo.com/news/profound-raises-20m-brands-race-130000616.html) |
| Profound | Serie B | 35 M USD (total 58.5 M) | 2025-08-12 | Sequoia | [Fortune, 2025-08-12](https://fortune.com/2025/08/12/ai-search-startup-profound-raises-35-million-series-b-sequoia/) |
| Profound | Serie C | 96 M USD, valuación 1,000 M (total 155 M) | 2026-02-24 | Lightspeed | [Fortune, 2026-02-24](https://fortune.com/2026/02/24/exclusive-as-ai-threatens-search-profound-raises-96-million-to-help-brands-stay-visible/) |
| Profound | Serie D | 180 M USD, valuación 1,800 M (total >335 M) | 2026-09-15 | Sequoia y Kleiner | [TNW, 2026-09-15](https://thenextweb.com/news/profound-180m-series-d-ai-answer-engine-optimisation) |
| Peec AI | Pre-seed + seed | €1.8 M (abr-2025) + €5.2 M | 2025-07-02 | 20VC (seed) | [tech.eu, 2025-07-02](https://tech.eu/2025/07/02/peec-ai-raises-eur7m-to-empower-companies-to-improve-their-visibility-through-ai-search/) |
| Peec AI | Serie A | 21 M USD (total 29 M), valuación >100 M | 2025-11-17 | Singular | [TechCrunch, 2025-11-17](https://techcrunch.com/2025/11/17/as-ai-search-upends-brand-discovery-peec-ai-hits-4m-arr-and-raises-21m) |
| Peec AI | En negociación | ~10 M USD con 200 M pre-money (según Sifted) | 2026-06 | — | [TNW, 2026-06-29](https://thenextweb.com/news/peec-ai-200m-valuation-geo-ai-search) |
| Evertune | Seed | 4 M USD | 2024-10/11 | Eniac | [NextView, 2024-11-26](https://genuinevc.com/2024/11/26/why-we-at-nextview-ventures-are-investing-in-evertune-crafting-brand-voices-in-the-llm-age/) |
| Evertune | Serie A | 15 M USD | 2025-08-12 | Felicis | [Evertune, 2025-08-12](https://www.evertune.ai/resources/insights-on-ai/our-15m-series-a-raise-unlocks-the-future-of-marketing-in-ai) |
| Otterly.AI | Sin capital externo | — | — | — | [TechCrunch, 2024-12-18](https://techcrunch.com/2024/12/18/ai-is-burying-company-web-sites-in-search-results-but-otterly-ai-thinks-it-can-help) |
| AthenaHQ | YC W25 + seed | ~2.2 M USD | 2025-06-18 | YC y ángeles de SEO | [FounderLodge, 2025-06-18](https://www.founderlodge.com/round/AthenaHQ-raises-2200000-Seed-2025-06-18-Andrew-Yan--MjMyODc) (segunda mano) |
| AthenaHQ | **Adquirida por Bloomreach** | No revelado | 2026-11-16 | — | [Bloomreach, 2026-11-16](https://bloomreach.com/en/news/2026/as-ai-reshapes-how-consumers-discover-brands-bloomreach-acquires-aeo-leader-athenahq-to-turn-ai-visibility-into-measurable-revenue) |
| Scrunch | Serie A | 15 M USD | 2025-07-22 | Decibel | [Scrunch, 2025-07-22](https://scrunch.com/blog/2025-07-announcing-our-series-a) |
| Scrunch | **Adquirida por Sitecore** | ~225 M USD (Bloomberg, sin confirmar) | ~2026-06-03 | — | [Adweek](https://www.adweek.com/media/sitecore-snaps-up-geo-startup-scrunch-for-225m/) |
| Graphite | Agencia; no encontré rondas | — | — | — | [Graphite, 2026-11-20](https://graphite.io/five-percent/research/aeo-tools) |

---

## Fichas por competidor

### Profound (Nueva York, fundada en 2024)

**Cómo consiguió sus primeros clientes**
- James Cadwallader (CEO) y Dylan Babbs (CTO) se conocieron en South Park Commons. Cadwallader había fundado Kyra, una agencia de marketing de influencers que trabajaba con marcas Fortune 500 ([TechCrunch, 2024-08-13](https://techcrunch.com/2024/08/13/move-over-seo-profound-is-helping-brands-with-ai-search-optimization)).
- Al salir de stealth, ya trabajaba con "a large branding agency" y tenía otros dos contratos en camino. Un inversionista de Saga escuchó llamadas de ventas y dijo que los prospectos entendían la necesidad enseguida ([TechCrunch, 2024-08-13](https://techcrunch.com/2024/08/13/move-over-seo-profound-is-helping-brands-with-ai-search-optimization)). **Su primer cliente fue una agencia**, no una marca.
- La demanda inicial vino del software: "when we began, we saw more demand from software companies" ([Sequoia Training Data, 2026-12-02](https://sequoiacap.com/podcast/from-seo-to-agent-led-growth-profounds-james-cadwallader/)).
- Trabajaron 6 días a la semana durante los primeros 14 meses. Su CTO dice que el diseño premium del sitio les da confianza ante compradores enterprise ([Double Diamond, 2026-03-25](https://doublediamondnyc.substack.com/p/dylan-babbs-co-founder-and-cto-of-profound)).

**Cómo creció**
- 2025-06: procesaba más de 100 M de consultas al mes, en 18 países. Clientes: Indeed, MongoDB y Ramp. Afirmaba que "early adopters report a 25-40 percent lift in AI answer share-of-voice within 60 days" ([PR Newswire, 2025-06-19](https://finance.yahoo.com/news/profound-raises-20m-brands-race-130000616.html)).
- 2025-08: clientes "Fortune 10" y 2,000 marketers de más de 500 organizaciones usando la plataforma a diario ([Fortune, 2025-08-12](https://fortune.com/2025/08/12/ai-search-startup-profound-raises-35-million-series-b-sequoia/)).
- 2026-02: más de 700 clientes enterprise, ~10% del Fortune 500 y menos de 120 empleados ([Fortune, 2026-02-24](https://fortune.com/2026/02/24/exclusive-as-ai-threatens-search-profound-raises-96-million-to-help-brands-stay-visible/)). En diciembre de 2026 hablaba de "close to 12 percent" ([Sequoia, 2026-12-02](https://sequoiacap.com/podcast/from-seo-to-agent-led-growth-profounds-james-cadwallader/)).
- No publica ingresos ([TNW, 2026-09-15](https://thenextweb.com/news/profound-180m-series-d-ai-answer-engine-optimisation)).
- Según Sacra, su ciclo de venta enterprise suele empezar con "an AI visibility audit" (**segunda mano**, [Sacra, consultado 2026-12-03](https://sacra.com/c/profound)).

**Precios a lo largo del tiempo**
| Fecha | Cambio | Fuente |
|---|---|---|
| 2025-06 | "Profound Lite", autoservicio, 499 USD/mes | [PR Newswire, 2025-06-19](https://finance.yahoo.com/news/profound-raises-20m-brands-race-130000616.html) |
| 2025-10-21 | Starter (desde 99 USD/mes) y Growth reemplazan a Lite | [Blog de Profound, 2025-10-21](https://www.tryprofound.com/blog/making-answer-engine-optimization-accessible-to-every-business) |
| Semana del 2026-09-14 | Starter (99) y Growth (399) se cambian por una prueba gratis; Enterprise queda "Contact" | [PricingSaaS, consultado 2026-12-03](https://pricingsaas.com/companies/tryprofound) |
| Semana del 2026-11-16 | Se retira también la prueba; solo queda Enterprise | [PricingSaaS](https://pricingsaas.com/companies/tryprofound) |
| Hoy | Solo Enterprise "Custom". La FAQ dice: "Profound retired its Starter and Growth plans for brands in September 2026" | [tryprofound.com/pricing, FAQ 2026-11-16](https://www.tryprofound.com/pricing) |

**Canales y contenido**
- **Conferencia propia, Zero Click.** La primera fue el 2025-10-08 en las oficinas de Ramp, con más de 300 asistentes. Hablaron figuras conocidas de SEO (Lily Ray de Amsive, Mike King de iPullRank, Ross Simmonds) y gente de holdings de agencias (Omnicom PR, WPP Media, dentsu, Edelman) y de Reddit ([Profound, 2025-11-17](https://www.tryprofound.com/blog/zero-click-new-york-inagaural-ai-search-nyc-summit)). La de Nueva York 2026 fue el 2026-06-11, con más de 1,000 asistentes, y ahí lanzaron un podcast y un marketplace de agentes ([Profound, 2026-06-15](https://www.tryprofound.com/blog/zero-click-new-york-2026-recap)).
- **Estudios.** "AI Platform Citation Patterns" (2025-06-05, 680 M de citas): Wikipedia como fuente principal de ChatGPT y Reddit para AI Overviews y Perplexity ([Profound](https://www.tryprofound.com/blog/ai-platform-citation-patterns)). Ver la Tabla 3 sobre su difusión.
- **Índice con leaderboards por industria.** Profound Index, lanzado el 2026-06-29: más de 1,500 M de prompts y más de 50 industrias. Los clientes ven todo; los demás ven un preview y deben registrarse para ver más ([Profound newsroom, 2026-06-29](https://www.tryprofound.com/newsroom/profound-launches-the-profound-index-at-zero-click-new-york-creating-the-definitive-benchmark-for-ai-search-visibility)). El reporte de verano está detrás de un formulario con correo de trabajo ([Profound, 2026-08-19](https://www.tryprofound.com/reports-guides/profound-index-report-summer-2026)).
- **Gancho gratuito.** El "AEO Report" se entrega por correo ([blog, 2026-01-29](https://www.tryprofound.com/blog/free-aeo-report-check-ai-visibility)). La página insiste en que los datos vienen "from the consumer experience, not API outputs" ([consultado 2026-12-03](https://tryprofound.com/aeo-report)).
- **Podcasts como invitado.** Sequoia, Kleiner Perkins (Grit, [2025-12-22](https://www.kleinerperkins.com/perspectives/how-brands-stay-visible-when-ai-decides-profound-ceo-james-cadwallader/)) y Lightspeed.
- **Posicionamiento.** Inventaron el puesto de "marketing engineer" y dicen que su plataforma "is for them" ([TNW, 2026-09-15](https://thenextweb.com/news/profound-180m-series-d-ai-answer-engine-optimisation)).

**Agencias**
- Tiene un programa de partners con directorio, co-marketing y acceso anticipado. Los "Service Partners" se evalúan por ser clientes, tener la certificación "Profound University", referencias y resultados. **No publica comisiones** ([consultado 2026-12-03](https://www.tryprofound.com/partners/apply)).

### Peec AI (Berlín, lanzada en febrero de 2025)

**Cómo consiguió sus primeros clientes** (la fuente principal es la entrevista del CEO Marius Meiners en [SaaS Club ep. 481, 2026](https://saasclub.io/podcast/ai-search-optimization-marius-meiners-peec-ai/); la página no trae fecha exacta y se publicó hacia abril de 2026)
- **Validación sin presentar el producto.** Preguntaba a los prospectos cuál era su prioridad número uno. Si la búsqueda con IA no salía sola en unas 50 conversaciones, descartaba la idea.
- **Prototipo en V0 en día y medio y 8 o 9 cartas de intención** antes de escribir código de producción. Él mismo dice que "letters of intent in general are pretty worthless" y que "nothing beats someone paying".
- **A quién contactaba:** gente que ya publicaba sobre búsqueda con IA en LinkedIn y X, porque eran los leads más "tibios".
- **Volumen:** respondía alrededor del **4%**, así que corrieron "a massive campaign on maxing out every channel": LinkedIn, correo, llamadas, su red y conferencias. Antes mandaban videos de Loom personalizados con el perfil de LinkedIn del prospecto en pantalla, una táctica que según él ya está gastada. A un fundador con 100 correos sin respuesta le aconseja mandar "a thousand or more".
- **Primer cobro:** prueba gratis y, unos 7 días después, pedían el pago.
- **Apuesta por el mercado medio:** su competidor más grande apuntaba a las marcas más grandes; Peec eligió el mercado medio con planes de unos 89 USD al mes.
- **Canales en 2026:** el boca a boca es ~**30% del ingreso** y "about **20%** of our conversions are coming through AI search". Para B2B, "you have to be on social, you have to love content".
- Los tres fundadores (Meiners, Siwonia y Drabo) se conocieron en el programa de Antler en Berlín ([Peec, 2025-11-18](https://peec.ai/blog/we-raised-21m-series-a-to-help-brands-win-in-ai-search)).

**Cómo creció**
| Fecha | Dato | Fuente |
|---|---|---|
| 2025-11 | Más de 4 M USD de ARR en 10 meses; más de 1,300 marcas y agencias; +300 clientes al mes | [TechCrunch, 2025-11-17](https://techcrunch.com/2025/11/17/as-ai-search-upends-brand-discovery-peec-ai-hits-4m-arr-and-raises-21m) |
| 2026-05 | Más de 10 M USD de ARR (TechCrunch vio el dashboard) | [TechCrunch, 2026-05-23](https://techcrunch.com/2026/05/23/peec-one-of-berlins-rising-startups-more-than-doubled-annualized-revenue-in-months-to-10m-sources-say/) |
| 2026-06 | Oficina en Nueva York (mayo); "low entry price… without a procurement process" | [TNW, 2026-06-29](https://thenextweb.com/news/peec-ai-200m-valuation-geo-ai-search) |
| 2026-11 | Más de 20 M USD de ARR, más de 4,000 clientes, más de 100 empleados | [GlobeNewswire vía AiThority, 2026-11-03](https://aithority.com/machine-learning/peec-ai-doubles-revenue-in-six-months-to-hit-20m-arr/) |
| Estimación | ARR promedio por cliente: ~2,000 → 3,100 → 4,000 USD; EE. UU. es más del 50% del ingreso | [Sacra](https://sacra.com/c/peec/), [Sacra, 2026-07-14](https://sacra.com/research/peec-vs-profound/) |

**Precios a lo largo del tiempo**
- 2025-11: €75/mes (25 prompts), €169/mes (100) y Enterprise desde €424 ([TechCrunch, 2025-11-17](https://techcrunch.com/2025/11/17/as-ai-search-upends-brand-discovery-peec-ai-hits-4m-arr-and-raises-21m)).
- Hoy, para marcas: Starter 95 USD (50 prompts), Pro 245 USD (150), Advanced 495 USD (350) y Enterprise a medida; usuarios ilimitados ([peec.ai/pricing, consultado 2026-12-03](https://peec.ai/pricing)).
- Hoy, para agencias: Essential 245 USD al mes (205 anual), Growth 495 USD (420), Scale 795 USD (675). Incluyen **"pitch projects": "Free projects to run audits for prospects before they sign"**, de 3 a 10 según el plan, con datos que duran 7 días ([peec.ai/pricing-agencies, consultado 2026-12-03](https://peec.ai/pricing-agencies)).

**Agencias y afiliados**
- Programa de partners solo por invitación, para los primeros ~20. **"Peec AI does not take commissions or revenue share."** Da directorio público, promoción, video de presentación y materiales de venta. El estatus "Trusted Partner" pide más de 1,000 prompts rastreados ([consultado 2026-12-03](https://peec.ai/partnerships/agencies)).
- Programa de creadores: acceso gratis a la plataforma y ningún pago por contenido ([consultado 2026-12-03](https://peec.ai/partnerships/creators)).

**Contenido**
- Estudio de 30 M de fuentes, de libre acceso (2026-03-31), que retomó Search Engine Land ([Peec](https://peec.ai/blog/top-domains-cited-by-ai-search-analysis-based-on-30m-sources)).
- Espectaculares en Berlín, sobre todo para atraer talento ([TechCrunch, 2025-11-17](https://techcrunch.com/2025/11/17/as-ai-search-upends-brand-discovery-peec-ai-hits-4m-arr-and-raises-21m)).
- Testimonial de Ethan Smith, CEO de Graphite, en el anuncio de la Serie A ([Peec, 2025-11-18](https://peec.ai/blog/we-raised-21m-series-a-to-help-brands-win-in-ai-search)). Smith es además inversionista de Peec ([Graphite, 2026-11-20](https://graphite.io/five-percent/research/aeo-tools)).

### Evertune (Nueva York, fundada en 2024)

**Cómo consiguió sus primeros clientes**
- Los fundadores, Brian Stempeck, Ed Chater y Poul Costinsky, son veteranos de The Trade Desk. Su inversionista destaca sus "robust brand and agency relationships" ([NextView, 2024-11-26](https://genuinevc.com/2024/11/26/why-we-at-nextview-ventures-are-investing-in-evertune-crafting-brand-voices-in-the-llm-age/)). Su red de ad tech es el canal.
- Lanzamiento comercial en 2024-11. Venden reportes a "advertisers and agencies"; el AI Brand Index viene incluido y el análisis extra se cobra por uso. Clientes sin nombre: una marca de TVs, una de calzado y automotrices ([AdExchanger, 2024-11-13](https://www.adexchanger.com/marketers/meet-evertune-a-gen-ai-startup-founded-by-trade-desk-vets/)).
- Para 2025-08 nombra a Canada Goose, Miro y Choreograph (de WPP). Dice correr "100,000+ AI prompts per report" ([Evertune, 2025-08-12](https://www.evertune.ai/resources/insights-on-ai/our-15m-series-a-raise-unlocks-the-future-of-marketing-in-ai)).

**Contenido**
- **AI Brand Index** por categoría. La edición Holiday 2025 cubrió 6 categorías, **CRM entre ellas**; Tesla sacó 94/100 en autos eléctricos ([Evertune, Holiday 2025](https://www.evertune.ai/resources/insights-on-ai/the-ai-brand-index-holiday-2025-what-six-categories-reveal-about-the-future-of-marketing); lo vi en el buscador, no lo abrí).

**Precios y giro**
- Algunos sitios citaban un piso de 3,000 USD al mes (**no verificado**; la página actual ya no lo muestra).
- Hoy: Starter 60 USD al mes con un "Ads Agent" para anuncios en ChatGPT (cobra 10% de la inversión en medios), Pro 800 USD al mes con pago anual y Enterprise a medida ([evertune.ai/pricing, consultado 2026-12-03](https://www.evertune.ai/pricing)). IndustryLens fecha el Starter el 2026-10-20 y el agente de anuncios de ChatGPT el 2026-08-23 (**segunda mano**, [IndustryLens](https://industry-lens.com/companies/evertune)).
- Lectura: Evertune está pasando de medir a **vender medios** (anuncios en ChatGPT y retargeting en The Trade Desk y DV360).
- No encontré un programa de agencias publicado.

### Otterly.AI (Austria, sin capital externo)

**Cómo consiguió sus primeros clientes**
- Lo fundaron tres veteranos de SaaS: Thomas Peham (antes VP de Marketing en Storyblok), Josef Trauner (cofundador de Usersnap, vendida en 2023) y Klaus-M. Schremser. Rehicieron el producto desde cero cuando Google lanzó AI Overviews (mayo de 2024). En 2024-12 salieron de stealth con más de 1,000 usuarios, dijeron que no buscarían capital y anunciaron una alianza con Semrush ([TechCrunch, 2024-12-18](https://techcrunch.com/2024/12/18/ai-is-burying-company-web-sites-in-search-results-but-otterly-ai-thinks-it-can-help)).
- **Product Hunt:** lanzamiento el 2024-04-30, n.º 2 del día. Segundo lanzamiento el 2024-12-18, n.º 4 del día ([Product Hunt, consultado 2026-12-03](https://www.producthunt.com/products/otterly-ai)).
- Lo que les funcionó, según un podcast: Product Hunt (que trajo "hundreds of signups"), las redes de los fundadores, **una agencia de PR que les consiguió TechCrunch**, publicar contenido propio, escribir uno a uno a usuarios e influencers, y empezar con una hoja de cálculo como primera versión ([saas.group, 2025-02-12](https://saas.group/podcasts/riding-the-ai-wave-in-saas-with-josef-trauner-and-thomas-peham-otterlyai/); el resumen es del anfitrión y no trae citas textuales).
- **Distribución por marketplace:** app en el Semrush App Center desde 2025-01-15, con plan base de 27 USD al mes ([Product Hunt](https://www.producthunt.com/products/otterly-for-semrush/launches), [Semrush News](https://www.semrush.com/news/375538-introducing-otterly-ai-search-monitoring-follow-your-brands-ai-search-visibility/)).

**Cómo creció**
- Dice tener "40,000+ Marketing Pros", haber sido Gartner Cool Vendor 2025 y tener 4.8/5 en G2 ([otterly.ai, consultado 2026-12-03](https://otterly.ai/)). Es un dato de usuarios registrados, no de clientes que pagan.
- Latka estima unos 770 mil USD de ingreso en 2025 con 7 personas (**estimación no verificada**, [Latka](https://getlatka.com/companies/otterly.ai/customers)).

**Precios**
- Hoy: Lite 29 USD al mes, Standard 189 USD, Premium 489 USD, Enterprise 1,000 USD al mes y prompts extra por 99 USD ([PricingSaaS, revisado 2026-11-23](https://pricingsaas.com/companies/otterly)). Antes había un nivel de 989 USD y un Lite de 10 prompts (**segunda mano**, [TrustRadius](https://www.trustradius.com/products/otterly-ai/pricing)).

**Contenido y ganchos**
- "AI Citations Report" con más de 1 M de citas (actualizado 2026-02-01). Tiene cifras que se contradicen entre sí: 52.5% de las citas son de marcas o de comunidades, según la sección ([Otterly](https://otterly.ai/blog/the-ai-citations-report-2025/)).
- Herramientas GEO gratis, curso por correo y guía ([otterly.ai, consultado 2026-12-03](https://otterly.ai/)).
- El programa de referidos es solo para agencias partner, embajadores y "friends", y no publica la comisión ([ayuda de Otterly, consultado 2026-12-03](https://help.otterly.ai/referral-program)).

### AthenaHQ (San Francisco, YC W25; comprada por Bloomreach)

- Fundadores: Andrew Yan y Alan Yao; 12 personas ([YC, consultado 2026-12-03](https://www.ycombinator.com/companies/athenahq)).
- Su post de Launch YC no trae datos de tracción. Solo pide que los sigan en LinkedIn, que escriban al correo del CEO, que agenden una llamada y que la compartan con contactos de marketing ([Launch YC](https://www.ycombinator.com/launches/MnK-athenahq-get-your-brand-discovered-on-chatgpt)).
- Seed de ~2.2 M USD con ángeles de SEO como Eli Schwartz (**segunda mano**, [FounderLodge, 2025-06-18](https://www.founderlodge.com/round/AthenaHQ-raises-2200000-Seed-2025-06-18-Andrew-Yan--MjMyODc)).
- Precios hoy: Essential gratis (300 créditos), Starter 295 USD al mes (3,600 créditos) y Enterprise a medida, donde también entran las agencias ([athenahq.ai/plans, consultado 2026-12-03](https://www.athenahq.ai/plans)).
- La compró Bloomreach el 2026-11-16 sin revelar términos. Clientes nombrados: Coinbase y Cozy Earth ([Bloomreach, 2026-11-16](https://bloomreach.com/en/news/2026/as-ai-reshapes-how-consumers-discover-brands-bloomreach-acquires-aeo-leader-athenahq-to-turn-ai-visibility-into-measurable-revenue)). CMSWire menciona que Adobe, Conductor, Siteimprove, Webflow y HubSpot ya tienen productos de AEO ([CMSWire, 2026-11-17](https://www.cmswire.com/digital-experience/bloomreach-buys-athenahq-to-tie-ai-visibility-to-revenue/)).

### Scrunch (Salt Lake City; comprada por Sitecore)

- Chris Andrew fue el primer empleado y CPO de Hearsay Systems. En 2025-07: "over 500 brands", clientes de pago creciendo "over 50% month-over-month" en los tres meses anteriores, y la promesa de +40% de tráfico referido ([Scrunch, 2025-07-22](https://scrunch.com/blog/2025-07-announcing-our-series-a)).
- **Programa de agencias desde 2025-05-15** ([Scrunch](https://ai-cdn.scrunchai.com/blog/2025-05-announcing-scrunch-ai's-agency-partnership-program); visto en buscador). Su FAQ ofrece **hasta 20% de comisión por referido**, un asiento gratis en las cuentas referidas y licencias gratis de prospección para armar demos de pitch ([FAQ de Scrunch](https://scrunch.com/faqs/does-scrunch-pay-agencies-commissions-on-customer-referrals/); visto en buscador, son páginas de la empresa).
- Precios hoy: Core 250 USD al mes con 7 días de prueba y Enterprise a medida ([scrunch.com/pricing, consultado 2026-12-03](https://scrunch.com/pricing)). Otros sitios citan un Starter de 300 USD (**segunda mano**).
- La compró Sitecore hacia el 2026-06-03, por unos 225 M USD según Bloomberg, cifra que Sitecore no confirmó ([Adweek](https://www.adweek.com/media/sitecore-snaps-up-geo-startup-scrunch-for-225m/)).

### Graphite (agencia de crecimiento que publica investigación)

- **No vende una herramienta de AEO:** "Graphite does not sell AEO tools". Se presenta como "research-driven growth agency" y trabaja para Webflow, Adobe y Upwork. Su CEO, Ethan Smith, invierte en Peec ([Graphite, 2026-11-20](https://graphite.io/five-percent/research/aeo-tools)). En el contexto común aparece como herramienta de observación, pero es una agencia que mide con experimentos.
- **Su canal es el contenido:**
  - Smith fue invitado a Lenny's Podcast con "The ultimate guide to AEO" ([2025-09-14](https://www.lennysnewsletter.com/p/the-ultimate-guide-to-aeo-ethan-smith)).
  - Su estudio sobre artículos escritos por IA salió como exclusiva de Axios ([2025-10-14](https://axios.com/2025/10/14/ai-generated-writing-humans), visto en buscador) y lo retomaron eWeek ([act. 2025-10-20](https://www.eweek.com/news/ai-writes-half-internet/)), Yahoo, AOL y sitios de TV local.
  - Publica casos con cifras: Webflow duplicó sus registros desde LLMs y esos visitantes convierten 24%, contra 4% del SEO sin marca. Lo midieron con grupos de prueba y control y pruebas t ([Graphite, 2026-01](https://graphite.io/five-percent/case-studies/webflow-llm-signups)).
  - Hizo un estudio con y sin búsqueda en ChatGPT (2026-10-16) que retomó SEJ ([2026-10-26](https://searchenginejournal.com/chatgpt-brand-mentions-cited-pages-graphite/594379)).
- Su comparativa de herramientas usa un "Reddit Recommendation Score". Peec, Otterly y SE Ranking empatan con 66/100, y el 55% de las opiniones se excluyeron por venir probablemente de promotores ([Graphite, 2026-11-20](https://graphite.io/five-percent/research/aeo-tools)).

---

## Tabla 2. Programas para agencias y afiliados

| Empresa | Qué ofrece | Comisión | Fuente |
|---|---|---|---|
| Peec | Planes para agencias de 205 a 675 USD al mes; asientos y clientes ilimitados; pitch projects gratis; directorio; "get matched" para recibir leads | **0%** ("does not take commissions or revenue share") para los primeros ~20 | [pricing-agencies](https://peec.ai/pricing-agencies), [partnerships](https://peec.ai/partnerships/agencies) (consultados 2026-12-03) |
| Scrunch | Precio especial, asiento gratis en cuentas referidas, licencias de prospección, acceso a la API de datos | **Hasta 20%** | [FAQ de Scrunch](https://scrunch.com/faqs/does-scrunch-pay-agencies-commissions-on-customer-referrals/) |
| Profound | Directorio, co-marketing, certificación Profound University | No publica | [partners/apply](https://www.tryprofound.com/partners/apply) |
| Otterly | Referidos solo para agencias partner y embajadores; Semrush App Center | No publica | [ayuda](https://help.otterly.ai/referral-program) |
| AthenaHQ | Las agencias van en Enterprise; formulario de solicitud | No publica | [plans](https://www.athenahq.ai/plans) |
| Evertune | No encontré programa; vende a "advertisers and agencies" | — | [AdExchanger, 2024-11-13](https://www.adexchanger.com/marketers/meet-evertune-a-gen-ai-startup-founded-by-trade-desk-vets/) |

Lo que se repite: **la auditoría para el prospecto va incluida y gratis** en las herramientas que más venden a agencias.

---

## Tabla 3. Contenido que más se difundió y por qué

No encontré conteos de veces compartidas. Lo que sigue se basa en **qué medios retomaron cada pieza**.

| Pieza | Quién y cuándo | Quién la retomó | Por qué circuló (mi lectura) |
|---|---|---|---|
| "AI Platform Citation Patterns" (680 M de citas) | Profound, [2025-06-05](https://www.tryprofound.com/blog/ai-platform-citation-patterns) | SE Roundtable ([2025-06-11](https://www.seroundtable.com/chatgpt-google-aio-sources-39578.html)), Press Gazette y Nieman Lab ([2025-08-05](https://www.niemanlab.org/reading/reddit-claims-top-spot-as-most-cited-domain-in-ai-generated-answers/)) | Ranking de marcas que todos conocen (Wikipedia, Reddit), una sola idea y un N enorme. Se difundió mal leído: el "47.9%" es la parte de Wikipedia dentro del top 10 de ChatGPT, no del total, donde tiene 7.8% |
| Artículos escritos por IA contra humanos | Graphite, [Axios, 2025-10-14](https://axios.com/2025/10/14/ai-generated-writing-humans) | eWeek ([act. 2025-10-20](https://www.eweek.com/news/ai-writes-half-internet/)), Yahoo, AOL, sitios de TV local | Pregunta de interés general, exclusiva en un medio grande, gráfica de cruce clara y límites del método explícitos |
| Caída de Reddit como fuente de ChatGPT | Promptwatch (no está en nuestra lista) | Motley Fool: Reddit cayó ~14.9% en la semana ([2025-10-02](https://www.fool.com/investing/2025/10/02/why-reddit-stock-tumbled-this-week)) | Dato ligado a una empresa en bolsa, con una serie de tiempo que "colapsa" |
| "Las listas de recomendaciones casi nunca se repiten" | SparkToro y Gumshoe ([SEJ, 2026-01-30](https://www.searchenginejournal.com/ai-recommendations-change-nearly-every-query-sparktoro/566242)) | SEJ, Search Engine Land, MediaPost, prensa en Portugal y España | Autor conocido, tesis que va contra la propia categoría ("baloney"), una cifra simple (<1%) y método reproducible |
| Lenny's Podcast con Ethan Smith | Graphite, [2025-09-14](https://www.lennysnewsletter.com/p/the-ultimate-guide-to-aeo-ethan-smith) | Hubo una segunda parte en otro podcast | Audiencia enorme de producto y crecimiento, formato de guía práctica |
| Profound Index y sus leaderboards | Profound, [2026-06-29](https://www.tryprofound.com/newsroom/profound-launches-the-profound-index-at-zero-click-new-york-creating-the-definitive-benchmark-for-ai-search-visibility) | Gráficas de eMarketer, sindicación por GlobeNewswire | Ganadores y perdedores con nombre (Ambetter y Humana con caídas de más de 50%) |
| AI Brand Index Holiday 2025 | Evertune | Encontré poca cobertura externa | Formato de índice por categoría; no encontré evidencia de que circulara fuera de su sitio |

Patrón: lo que circuló **nombra a marcas o sitios famosos**, cabe en un titular y trae un número fácil de citar. A menudo hubo **una exclusiva o una figura conocida** detrás. Los estudios con un método complicado se difundieron menos o se difundieron mal leídos.

---

## Tabla 4. Canales que usó cada uno (evidencia encontrada)

| Canal | Profound | Peec | Evertune | Otterly | AthenaHQ | Scrunch | Graphite |
|---|---|---|---|---|---|---|---|
| Red del fundador o agencia previa | Sí (Kyra) | Sí (Antler) | Sí (Trade Desk) | Sí (SaaS) | Sí (YC, ángeles de SEO) | ? | Sí (clientes de agencia) |
| Outbound personalizado | Llamadas de venta | Sí, masivo (~4% de respuesta) | ? | Sí, uno a uno | Correo directo | ? | ? |
| LinkedIn y X | ? (no pude leer LinkedIn) | Sí, como fuente de leads | ? | Sí | Sí | ? | ? |
| Estudios con datos propios | Sí, muy fuerte | Sí | Sí (índice) | Sí | ? | ? | Sí, muy fuerte |
| Índice o leaderboard | Sí (2026-06) | No encontré | Sí (2024-11) | No | No | No | No |
| Gancho gratuito | AEO Report por correo | Pitch projects para agencias | No | Herramientas GEO gratis | Plan gratis | Prueba de 7 días | No |
| Conferencia propia | Sí (Zero Click) | No encontré | Masterclass en línea | No | No | No | No |
| Podcasts como invitado | Sí (VCs) | Sí (SaaS Club y otros) | Sí (VentureFizz) | Sí | ? | ? | Sí (Lenny's) |
| Product Hunt | No encontré | No encontré | No | Sí (#2 y #4 del día) | ? | ? | No |
| Marketplace de un tercero | ? | ? | Google Cloud Marketplace (segunda mano) | Semrush App Center | ? | ? | ? |
| Programa para agencias | Sí | Sí | No | Sí | Sí (Enterprise) | Sí (20%) | Es agencia |
| Medios pagados o espectaculares | ? | Espectaculares en Berlín | ? | Agencia de PR | ? | ? | ? |

"?" quiere decir que no encontré evidencia, no que no lo usen.

---

## Evidencia en contra de nuestras suposiciones

1. **"Intervenir en vez de observar" diferencia menos de lo que creemos.**
   - Graphite ya mide con experimentos de prueba y control para clientes ([2026-01](https://graphite.io/five-percent/case-studies/webflow-llm-signups)) y en su estudio de octubre activó y desactivó la búsqueda por API ([SEJ, 2026-10-26](https://searchenginejournal.com/chatgpt-brand-mentions-cited-pages-graphite/594379)).
   - En arXiv ya hay experimentos controlados sobre qué cambia la recomendación de marcas, aunque manipulan atributos del producto y no fuentes ([arXiv 2606.17443, 2026-06-16](https://arxiv.org/abs/2606.17443)).
   - Lo que **no** encontré en ningún competidor es el bloqueo de dominios en dosis crecientes con placebos. Ese sigue siendo el diferenciador.
2. **La fragilidad puede salir baja en las marcas líderes.**
   - Según Profound, tras un cambio de ChatGPT 9 de cada 10 marcas líderes conservaron su lugar, aunque cambiaron sus fuentes ([2026-08-19](https://www.tryprofound.com/reports-guides/profound-index-report-summer-2026)).
   - Según Graphite, que muchas páginas citadas mencionen a una marca no la rescata si el modelo casi no la nombra sin búsqueda ([SEJ, 2026-10-26](https://searchenginejournal.com/chatgpt-brand-mentions-cited-pages-graphite/594379)). Eso sugiere que pesa más lo que el modelo ya sabe.
   - Riesgo: muchos resultados de "quitas 16 dominios y no pasa nada". Habría que presentar ese resultado como hallazgo ("tu liderazgo es robusto") o venderle sobre todo a marcas retadoras.
3. **"La API no es lo que ve el usuario."**
   - Profound lo usa para vender ([consultado 2026-12-03](https://tryprofound.com/aeo-report)).
   - Un preprint encontró que la API de OpenAI coincide con solo el 22–23% de las páginas que cita ChatGPT, y con cerca del 50% de los sitios si se combina con Google ([SEJ, 2026-10-18](https://searchenginejournal.com/openais-api-only-partly-matched-chatgpts-citations-paper-finds/593304/)).
   - SparkToro dejó abierta la pregunta de si la API coincide con lo que obtiene una persona que escribe el prompt a mano ([SEJ, 2026-01-30](https://www.searchenginejournal.com/ai-recommendations-change-nearly-every-query-sparktoro/566242)).
   - Además, usamos solo Claude, mientras que los competidores rastrean de 3 a 26 motores ([Peec, consultado 2026-12-03](https://peec.ai/pricing)).
4. **Los precios bajaron y ya hay opciones gratis.** Hay un grader gratis sin cuenta y AEO por 50 USD al mes en HubSpot ([consultado 2026-12-03](https://www.hubspot.com/aeo-grader)), Evertune por 60 USD, Otterly por 29 USD y la app en Semrush por 27 USD. Nuestra auditoría rápida de 39 USD compite contra herramientas gratis de marcas grandes.
5. **La auditoría es un gancho gratis en el mercado, no un producto.** Peec (pitch projects), Scrunch (licencias de prospección) y Profound (AEO Report, y su venta enterprise que según Sacra empieza con una auditoría) la regalan. Nuestro paquete de agencia de 1,500 USD al mes cuesta 3 veces el plan Growth de agencias de Peec (495 USD) y 7 veces su plan anual Essential (205 USD), que ya trae auditorías para prospectos.
6. **El autoservicio barato puede no sostenerse.** Profound retiró sus planes de 99 y 399 USD en septiembre de 2026 y su prueba en noviembre ([PricingSaaS](https://pricingsaas.com/companies/tryprofound)). Peec contradice esto: crece con el mismo tipo de precio. La evidencia es mixta.
7. **Saturación y escepticismo.** Hay 81 herramientas dedicadas ([Graphite, 2026-11-20](https://graphite.io/five-percent/research/aeo-tools)). Aparece contenido que dice "deja de pagar por tracking de visibilidad en IA" ([Juris Digital, act. 2026-09-25](https://jurisdigital.com/news/stop-paying-for-ai-visibility-tracking-heres-what-actually-matters/)). Las compras de Scrunch, AthenaHQ y Semrush empujan a los compradores hacia suites que ya pagan.
8. **Ya existen índices por industria.** Profound publica leaderboards diarios con más de 1,500 M de prompts ([2026-06-29](https://www.tryprofound.com/newsroom/profound-launches-the-profound-index-at-zero-click-new-york-creating-the-definitive-benchmark-for-ai-search-visibility)) y Evertune tiene un índice de CRM desde Holiday 2025. Un estudio nuestro de "quién gana en la categoría X" no aporta nada nuevo. Solo aporta si responde **qué fuentes sostienen a quién**.
9. **Los primeros clientes no llegaron por estudios ni por Show HN.** Llegaron por la red del fundador y por outbound de mucho volumen (Peec: 4% de respuesta, "send a thousand or more"). Con 3 ventas como meta, eso exige cientos o miles de contactos bien elegidos, no decenas.
10. **Ventaja de tiempo y de capital.** Todos empezaron en 2024 o a inicios de 2025 y tuvieron entre 10 y 18 meses para crecer. Nosotros entramos en diciembre de 2026, con el mercado maduro y consolidándose, y tenemos 6 semanas.

**Evidencia a favor**, para equilibrar:
- Profound y Peec empezaron con empresas de software (punto 3 del resumen).
- Las agencias compraron temprano: el primer cliente de Profound fue una agencia.
- La métrica de frecuencia en muchas corridas es la que defiende SparkToro.
- Peec llegó a 4 M USD de ARR con fundadores sin experiencia en marketing, así que se puede.
- Bloomreach compró AthenaHQ por su modelo que predice qué contenido será citado. Hay compradores estratégicos para la capa de "qué causa la recomendación".

---

## Qué aplica a nosotros, qué no podemos copiar y qué sí

### Qué aplica
- **El cliente:** el software B2B fue la primera demanda en los dos casos mejor documentados. Las agencias compran temprano y son una parte grande de la base de clientes.
- **La métrica:** "tasa de recomendación en N corridas" coincide con lo que SparkToro llama defendible. Conviene decirlo así en el mensaje.
- **La objeción principal** que vamos a oír es "API ≠ interfaz" y "¿y ChatGPT?". Los competidores la usan contra quien mide por API.
- **La auditoría como puerta de entrada** sí funciona en el mercado, pero como herramienta de venta, y casi siempre gratis o incluida.
- **De dónde viene la tracción:** red del fundador, outbound de alto volumen y boca a boca (30% del ingreso de Peec). La búsqueda con IA ya genera el 20% de las conversiones de Peec, así que nuestro propio sitio debería estar optimizado para eso.

### Qué no podemos copiar
- Un dataset gigante (680 M de citas, 1,900 M de conversaciones). No podemos ganar con "el estudio más grande".
- Conferencias propias de más de 1,000 personas, espectaculares, agencias de PR, equipo de ventas enterprise y logos Fortune 500.
- Relaciones previas con holdings de publicidad, como las de Evertune vía The Trade Desk o las de Profound con WPP y Omnicom.
- Captura de la interfaz de consumo a escala, que tiene costo y riesgo de términos de servicio (lo revisa el frente 5).
- 12 a 18 meses de margen y seats gratis para cientos de agencias.

### Qué sí podemos copiar (barato y en 6 semanas)
1. **La validación de Peec.** Hacer una lista de personas que ya publican sobre AEO y GEO en LinkedIn y X (fundadores de SaaS, responsables de SEO en agencias) y mandarles un artefacto personalizado: un mini resultado de fragilidad de su marca. Pedir un pago pronto, no cartas de intención. Calcular volumen pensando en ~4% de respuesta.
2. **La pieza de contenido con forma que circula.** Un hallazgo que nombre marcas conocidas de una categoría saturada y quepa en un titular, del tipo "el líder de X depende de 2 dominios; el n.º 3 no depende de ninguno". Ofrecerlo **en exclusiva a un medio o newsletter**, como hizo Graphite con Axios, y publicar el método completo, como SparkToro. El ángulo debe ser causal ("qué fuentes sostienen a quién"), no otro leaderboard.
3. **Darles a las agencias una herramienta de pitch.** Copiar la idea de pitch projects y licencias de prospección: la agencia usa nuestra auditoría para cerrar a su cliente. Hay que revisar en la síntesis si 1,500 USD al mes se sostiene frente a los 205–495 USD de Peec. Un precio por auditoría para agencias, o una comisión como el 20% de Scrunch, podría encajar mejor.
4. **Un lanzamiento estilo Otterly.** Otterly fue n.º 2 del día en Product Hunt en 2024 y consiguió "hundreds of signups". Le sumó PR dirigido y una integración en un marketplace. El frente 3 evalúa si conviene hacerlo a finales de diciembre.
5. **Adelantarnos a las objeciones** en el reporte: decir que medimos Claude por API y por qué. Si el presupuesto alcanza, mostrar la coincidencia a nivel de sitio con otros motores, o declarar explícitamente ese límite.
6. **Usar los nulos como producto.** "Tu recomendación es robusta: quitamos 16 dominios y no se movió" también vende, sobre todo a un CMO que quiere tranquilidad.

---

## Verificación

### Confirmado en fuente primaria (página de la empresa, comunicado o entrevista del fundador)
- Precios actuales leídos hoy (2026-12-03) en las páginas oficiales de Peec (marcas y agencias), Profound (solo Enterprise y la FAQ sobre el retiro de Starter y Growth), Evertune (60, 800 USD y a medida), AthenaHQ (gratis, 295 USD y a medida), Scrunch (Core 250 USD) y HubSpot (grader gratis y AEO a 50 USD).
- Términos de los programas de agencias de Peec (0% de comisión, ~20 partners) y de Profound (directorio, sin comisión publicada). Programa de creadores de Peec.
- Peec: ARR de 4 M → 10 M → 20 M USD y conteos de clientes. Son comunicados o datos de la empresa; el de 10 M lo verificó TechCrunch viendo el dashboard.
- Peec: proceso de validación, ~4% de respuesta, 30% del ingreso por boca a boca y 20% de conversiones por búsqueda con IA (transcripción de la entrevista a Meiners en SaaS Club; la página no tiene fecha exacta).
- Profound: Lite a 499 USD (2025-06), Starter desde 99 USD (blog 2025-10-21), Zero Click 2025 y 2026 (blog propio), lanzamiento del Index (newsroom 2026-06-29), hallazgo de que las fuentes cambian más que las marcas (reporte 2026-08-19), cita de "software companies" (podcast de Sequoia 2026-12-02) y la frase "not API outputs" (landing).
- Scrunch: Serie A, 500 marcas y +50% mensual (blog 2025-07-22). Evertune: Serie A y clientes (blog 2025-08-12). Bloomreach y AthenaHQ (comunicado 2026-11-16). Graphite: "does not sell AEO tools", 81 herramientas e inversión en Peec (2026-11-20); caso Webflow (2026-01).
- Lanzamientos de Otterly en Product Hunt (página de Product Hunt).

### De segunda mano (prensa, estimadores o resúmenes)
- Rondas y valuaciones reportadas por Fortune, TechCrunch, TNW, tech.eu, Adweek (citando a Bloomberg) y FounderLodge. Son medios confiables pero no comunicados primarios, salvo cuando coinciden con el blog de la empresa.
- Estimaciones de Sacra: ~50% de agencias en Peec, ARR por cliente, EE. UU. >50% del ingreso, auditoría al inicio del ciclo de venta de Profound. Las páginas de Sacra parecen generadas en parte de forma automática.
- Historial de precios de PricingSaaS (Profound y Otterly) y de IndustryLens (Evertune).
- Ingreso estimado de Otterly por Latka (770 mil USD), precios antiguos de Otterly en TrustRadius y los 300 USD de Scrunch en sitios de terceros.
- Comisión de 20% de Scrunch y fecha de su programa de agencias: las vi en el buscador, en páginas de Scrunch, pero no las abrí.
- Exclusiva de Axios para Graphite (la página dio error 403; la confirman eWeek y el buscador). Nota de SE Roundtable sobre el estudio de Profound (la carga se cortó; la vi en el buscador).
- Podcast de Otterly en saas.group: es un resumen del anfitrión, sin citas textuales.

### Contradicciones o datos no verificados
- **"Peec, de fundador solo a 10 M"** (Enterprise DNA): **falso**. Peec tiene tres cofundadores según su propio blog. Ese sitio no es confiable.
- **Evertune "desde 3,000 USD al mes"**: no aparece en la página actual. No verificado.
- **La FAQ de precios de Profound** dice que Starter y Growth costaban 399 y 499 USD, cuando el blog y PricingSaaS dicen 99 y 399. La FAQ parece tener un error.
- **Fecha del Profound Index**: el comunicado dice que se lanzó "at Zero Click New York" el 2026-06-29, pero el resumen del evento lo fecha el 2026-06-11 y no menciona el Index.
- **Estudio de citas de Profound**: SE Roundtable habla de "30 M de citas" y Profound de 680 M.
- **Otterly**: su reporte se contradice sobre el 52.5% (marcas o comunidad).
- **AthenaHQ**: "300+ brand customers" y ángeles de DeepMind solo aparecen en perfiles de terceros.
- **Profound "Zero Click World Tour"** con ~2,000 asistentes: solo lo vi mencionado en un resumen de su newsroom y no pude confirmarlo.
- **Peec en Product Hunt**: la página dio error 404 y no pude confirmar si se lanzó ahí.

### Límites de esta investigación
- No pude leer LinkedIn directamente, así que las publicaciones de los fundadores sobre su tracción temprana vienen de podcasts y prensa, no de sus posts.
- No hay métricas de cuántas veces se compartió cada pieza. La "difusión" se infirió de qué medios la retomaron.
- Fortune (Serie C), Forbes, GlobeNewswire y Search Engine Land bloquearon algunas lecturas, así que usé versiones sindicadas o resúmenes.
- La búsqueda web es de EE. UU. Puede faltar cobertura europea de Peec y Otterly.
- No se contactó a nadie, no se usaron herramientas pagadas y no se envió ningún dato del usuario a servicios externos.
