# Encargo: investigación nocturna de distribución (pedida por André el 2 de diciembre de 2026)

Solo investigar: no contactar a nadie, no publicar nada, no pagar herramientas (treg, DataForSEO, Serper) y no mandar a servicios externos datos personales del usuario. En la lista de agencias, solo datos de empresa: nada de correos ni teléfonos personales.

Se lanzan 5 agentes general-purpose en segundo plano. Cada uno escribe su reporte en esta carpeta (`<n>_<tema>.md`), en español claro, con enlace y fecha en cada afirmación y una sección final "## Verificación" que separe lo confirmado en fuente primaria de lo visto de segunda mano. Deben buscar también evidencia en contra de nuestras suposiciones. Cada uno devuelve un resumen de 10 líneas.

## Contexto común (va en inglés dentro de cada prompt)

"Quitafuentes" (internal codename since 2026-12-09; the original codename was a board-game trademark, so a new public name is pending) is a SaaS that audits how AI answer engines recommend brands for commercial queries ("best CRM for small agencies"). It asks Claude (via API with web search) the same question hundreds of times: without search, with search, and blocking the most-retrieved sources with blocked_domains at increasing doses (1, 2, 4, 8, 16), plus placebos. Output: recommendation rate per brand, fragility (how many sources must be removed before the brand stops being recommended), and which domains actually move the recommendation. Verified differentiator: it intervenes instead of observing. Peec, Profound, Evertune, Otterly, Ahrefs Brand Radar and Graphite are observational. Profound Index (June 2026) already publishes per-industry leaderboards. Proposed prices: quick audit 39 USD, full audit (10 queries) 399 USD, agency package 1,500 USD/month. Proposed customer: founders and marketing teams of B2B SaaS in crowded categories, with SEO/GEO agencies as a channel. Proposed channels: public per-industry studies, an arXiv paper, outbound with a personalized audit, a free check as lead magnet, and communities (Show HN, r/SEO). Market: English/global. Goes public on 16 December 2026; distribution starts 17 December 2026. Goal: 3 sales by 31 January 2027. It is built by one student founder.

## Frentes

1. **1_competidores_gtm.md.** How Profound, Peec AI, Evertune, Otterly.AI, AthenaHQ, Scrunch and Graphite got their first customers and grew. Cover funding, founders' posts about early traction, content strategy (studies, indexes), which content spread most and why, agency or affiliate programs, pricing with dates, and channels (LinkedIn, newsletters, podcasts, conferences, webinars, Product Hunt). Include evidence against our assumptions. End with what applies to us, what we can't copy and what we can.
2. **2_compradores.md.** Who buys AI-visibility/GEO/AEO tools (titles, company size, budget line, spend). Complaints in reviews (G2, Capterra, TrustRadius), Reddit (r/SEO, r/bigseo, r/marketing, r/SaaS) and LinkedIn. Objections ("correlational", "which engine?", "API isn't what users see", "results change daily", "what do I do with this?"). What agencies charge for GEO/AEO/SEO audits and how they package them. Willingness to pay for a causal audit, and one-off audits versus subscriptions. Include evidence against our assumptions.
3. **3_canales_y_tacticas.md.** Evidence, with numbers, for these channels:
   - (a) original-data research as B2B PR;
   - (b) outbound with a personalized mini-audit: reply rates, 2026 Gmail/Yahoo sender rules, safe volume for a new domain;
   - (c) free tools as lead magnets, with conversion and cost control;
   - (d) Show HN and Product Hunt launches of marketing/SEO/AI tools in 2025–2026, including whether late December is a bad time;
   - (e) a concrete list of SEO/GEO/AI-search newsletters, podcasts, communities and conferences from December 2026 to March 2027, with audience size and sponsorship price.

   Include evidence against each channel.
4. **4_canal_agencias.md.**
   - A table of 30 English-language agencies already selling GEO/AEO/AI-visibility services, with company-level data only: name, site, size, location, what they sell and price if published.
   - Partner, white-label and affiliate programs of Peec, Profound, Otterly, Semrush, Ahrefs and others, with terms and commissions.
   - How agencies buy and resell tools.
   - Evidence against the agency channel.
5. **5_legal_y_riesgos.md.**
   - Rules for B2B cold email: CAN-SPAM, GDPR/ePrivacy and UK PECR.
   - Defamation or trade-libel risk of publishing "brand X is fragile" studies that name third-party brands, and trademark use in studies.
   - What Anthropic's Commercial Terms, Usage Policy and service terms, and Perplexity's API terms, say about publishing outputs and benchmarks, storing and redistributing outputs and search results (URLs, titles) in a public repo, and selling a service built on their APIs.
   - Privacy requirements for a waitlist and login emails (GDPR/CCPA basics).
   - Trademark risk of the codename "Jenga".

## Síntesis (la escribe Claude cuando terminen los 5)

Archivo `00_sintesis.md`, en español claro. Debe cubrir:
- cliente prioritario;
- posicionamiento y mensaje;
- qué dicen los datos de los precios;
- canales en orden, con su costo y esfuerzo;
- plan día por día del 17 al 31 de diciembre y semana por semana de enero;
- métricas y criterios para seguir o parar;
- riesgos legales y qué hacer con cada uno;
- lo que contradice nuestro plan actual.

Después: agregar a la memoria del proyecto una línea que apunte a la síntesis y darle a André un resumen corto.

## Bitácora

- 2026-12-02 23:07: la tarea se disparó, pero los agentes no se pudieron lanzar porque el clasificador de permisos no dio veredicto (falla transitoria, 2 intentos). Se reprograma un reintento.
- 2026-12-03 00:43: reintento exitoso; los 5 agentes se lanzaron uno por mensaje.
- 2026-12-03: los 5 reportes terminaron; síntesis escrita en 00_sintesis.md.
- 2026-12-09: el nombre clave interno cambió a "Quitafuentes" en todos los documentos que se publican (el original era una marca registrada); las menciones al riesgo de marca se conservan.
