# Frente C: Inbound marketing, distribución y el arco narrativo

*Investigación para el proyecto final de Fuentes de Datos (ITAM, otoño 2026). Fecha de corte: 2026-11-25.*

**Etiquetas:**

- **[MEDIDO]:** dato con metodología pública.
- **[ESTIMACIÓN]:** modelo, o cifra de un proveedor con sesgo.
- **[ANÉCDOTA/OPINIÓN]:** declaración de una persona o empresa sin auditar.
- **[MITO/MAL ATRIBUIDO]:** sin fuente primaria o con autoría equivocada.
- **[PREDICCIÓN]:** pronóstico.

**Nota de método:** el presupuesto de búsquedas web de la sesión se agotó a mitad del trabajo. Desde ahí solo leí URLs ya identificadas (WebFetch, arXiv API y el endpoint público de X). Indico cuándo un dato viene de cobertura secundaria.

---

## En corto

- **Origen de la frase.** La versión verificable más antigua es un tuit de **Justin Kan** (cofundador de Twitch) del **7 nov 2018, 02:03 UTC**: *"First time founders are obsessed with product. Second time founders are obsessed with distribution."* El verbo es "obsessed", no "think about". No encontré una versión anterior. Thiel (2014) y *Traction* (2014) son antecedentes de la idea, no de la frase.
- **El inventor del inbound es su víctima más visible.** HubSpot (fundada en jun 2006, libro en 2009) acuñó "inbound marketing" y en 2018 cambió el embudo por el *flywheel*. Según su CMO, su blog llegó a más de 20 M de visitas orgánicas al mes y perdió ~80 %. El tráfico orgánico de sus clientes cayó 27 % interanual (abr 2026).
- **El clic se volvió escaso [MEDIDO]:**
  - el 68.01 % de las búsquedas de Google en EE. UU. termina sin clic (SparkToro/Similarweb, ene–abr 2026);
  - con AI Overview, el CTR de la posición 1 es 58 % menor (Ahrefs, dic 2025 vs dic 2023);
  - quien ve un resumen de IA hace clic en un resultado el 8 % de las veces, contra 15 % sin resumen (Pew).
- **Matiz.** Seer midió un rebote del CTR orgánico con AIO: 1.31 % (dic 2025) → 2.36 % (feb 2026). La búsqueda orgánica sigue enviando ~134× más visitas que la IA, que es el 0.32 % del tráfico (SE Ranking 2026). La búsqueda no murió: la atención se concentra.
- **La oferta sintética es enorme pero no gana distribución sola.** ~50 % de los artículos nuevos son mayormente IA (Graphite) y casi no aparecen en Google ni en ChatGPT. Ahrefs encontró IA en el 74 % de las páginas nuevas. Esto apoya la tesis: el contenido abunda, la distribución decide.
- **La manipulación se muda a la memoria de las máquinas:**
  - GEO puede subir hasta 40 % la visibilidad en motores generativos (KDD 2024);
  - Microsoft documentó 31 empresas que esconden prompts en botones "Summarize with AI" para que el asistente las "recuerde" (feb 2026);
  - Reddit frena ~25,000 publicaciones spam al día mientras agencias de GEO siembran opiniones para chatbots (jul 2026).
- **El arco "maquiavélico" está documentado de punta a punta:**
  - Bernays (1928), *"invisible government"*;
  - un banner de 1994 con 78 % de CTR contra 0.05 % en Facebook 2011;
  - la regla de la FTC contra reseñas falsas (2024) y 292 M de reseñas bloqueadas por Google en 2025;
  - firmas **comerciales** con operaciones de influencia: STOIC (2024) y Comm&Sense (2025).
- **Hueco mayor.** No hay CAC por canal público y neutral. Nadie ha medido si las respuestas de IA concentran la atención más que los SERP. Ahí hay espacio para un proyecto.

---

## 1. Origen del inbound: de "get found" al flywheel y al *loop*

- **Fundación.** HubSpot se fundó en **junio de 2006**. Halligan y Shah se conocieron en MIT Sloan; Halligan terminó su MBA en 2005. Se les atribuye haber acuñado "inbound marketing" para describir cómo los clientes encontraban empresas por búsqueda y no por anuncios interruptivos ([HubSpot](https://www.hubspot.com/our-story); [Wikipedia](https://en.wikipedia.org/wiki/Brian_Halligan)).
- **Año del término [no verificado].** No encontré un documento fechado; lo prudente es decir "~2005–2006, según HubSpot".
- **El libro.** *Inbound Marketing: Get Found Using Google, Social Media, and Blogs* (Wiley, 2009). El subtítulo resume el modelo: Google era el canal y el contenido, la moneda.
- **Flywheel (INBOUND 2018).** Halligan bromeó con que el embudo se había jubilado ([IMPACT](https://impactplus.com/blog/inbound18-highlights-brian-halligan-and-dharmesh-shah-keynote)). En el post oficial ([Jon Dick, 2018](https://blog.hubspot.com/marketing/our-flywheel)):
  - *"Funnels produce customers, but don't consider how those customers can help you grow."*
  - *"Trust is at an all time low."* El autor lo liga a que la distribución en Google y Facebook se había endurecido.
  - **Lectura:** HubSpot cambió de metáfora porque la distribución gratuita ya se encarecía.
- **Era de la IA (2024–2026) [ANÉCDOTA/OPINIÓN].** Kipp Bodnar, CMO, en Search Engine Journal (29 oct 2026) ([SEJ](https://www.searchenginejournal.com/hubspot-lost-80-of-its-traffic-cmo-kipp-bodnar-explains-why-revenue-kept-growing/594004/)):
  - el blog llegó a más de **20 M** de visitas orgánicas al mes y perdió **~80 %**;
  - los AI Overviews le quitaron ~5 M de visitas en 30 días;
  - frase citable: *"We had tracked traffic as the scoreboard for 15 years, and it said we were failing."*
  - los leads calificados de IA subieron **1,850 %** del T1 2025 al T1 2026 y convierten ~3× mejor, aunque el propio Bodnar admite *"Attribution is imperfect"*;
  - el mismo artículo reporta despidos (~7 %, oct 2026) y una caída de la acción de ~46 % en el año.
- **El explicador oficial** no publica la serie de tráfico, pero admite que *"these no-click searches have cannibalized a lot of traditional search traffic"* ([HubSpot](https://blog.hubspot.com/marketing/blog-traffic-loss-explainer)).
- **Clientes de HubSpot.** Su tráfico orgánico cayó **27 % interanual** (abr 2026; muestra no revelada) ([PPC Land](https://ppc.land/hubspot-launches-aeo-tool-as-organic-traffic-drops-27-for-its-customers/)).
- **Nuevo modelo: "Loop Marketing"** (INBOUND 2025) ([MarTech](https://martech.org/hubspot-brings-a-new-playbook-for-a-new-era-of-marketing-to-inbound/); [Fortune, 22 sep 2026](https://fortune.com/2026/09/22/hubspot-ai-impact-marketing-blog-posts-traffic/)).

**Lectura para la presentación.** La empresa que convirtió el contenido en canal de distribución es la primera gran víctima pública de que ese canal deje de pagar.

---

## 2. Teoría de la distribución: el canon vigente

- **Thiel, *Zero to One* (2014), cap. "If You Build It, Will They Come?"**
  - *"Superior sales and distribution by itself can create a monopoly, even with no product differentiation."* Lo inverso, dice, no se cumple ([Goodreads](https://www.goodreads.com/quotes/10699874-superior-sales-and-distribution-by-itself-can-create-a-monopoly)).
  - También circula *"Poor sales rather than bad product is the most common cause of failure."*
  - Ambas vienen de notas de lectores: hay que confirmar la página en el libro.
- **Weinberg y Mares, *Traction* (2014 autopublicado; Portfolio, 2015).**
  - 19 canales y el método **Bullseye**: listar, priorizar, probar barato tres canales y concentrarse en el que funcione.
  - Frase central según notas: *"Almost every failed startup has a product. What failed startups don't have is enough customers."* ([Graham Mann](https://grahammann.net/book-notes/traction-gabriel-weinberg)).
  - La cifra de que "Bullseye da 5× más crecimiento" no tiene fuente: **[MITO]**.
- **Brian Balfour, "Four Fits".**
  - **Original (28 jun 2017):** *"There are four essential fits: Market Product Fit, Product Channel Fit, Channel Model Fit, Model Market Fit."* ([Balfour](https://brianbalfour.com/essays/product-market-fit-isnt-enough)).
  - **Revisión de IA (25 sep 2025)** ([Substack](https://blog.brianbalfour.com/p/the-four-fits-a-growth-framework)): *"we're still distributing products like it's 2015"*, *"SEO traffic is down across the board"*, *"ChatGPT will be the next big distribution opportunity."* Los productos se construyen para el canal donde se les descubre, no al revés.
  - Caso Chegg: de ~USD 1.2 mil M a ~USD 150 M en 9 meses de 2024 [precio MEDIDO; causalidad OPINIÓN].
- **Andrew Chen.**
  - **"The Law of Shitty Clickthroughs"** (~abr 2012): *"Over time, all marketing strategies result in shitty clickthrough rates."* El primer banner (HotWired, 1994) tuvo **78 %** de CTR; Facebook en 2011, **0.05 %** ([Chen](https://andrewchen.com/the-law-of-shitty-clickthroughs/)).
    - Chen no enlaza la fuente del 78 % y otra fuente secundaria dice 44 % [verificar].
    - Causas: se acaba la novedad, los competidores copian rápido y los primeros usuarios responden mejor que la masa. Receta: *"discover the next untapped marketing channel"*.
  - ***The Cold Start Problem*** (2021): los efectos de red como alternativa cuando la adquisición pagada se degrada ([coldstart.com](https://www.coldstart.com/)).
- **Lenny Rachitsky** (12 may 2020) ([Lenny's Newsletter](https://www.lennysnewsletter.com/p/how-the-biggest-consumer-apps-got)).
  - Siete estrategias para los primeros 1,000 usuarios. Cita: *"Most startups found their early users from just a single strategy… No one found success from more than three."*
  - [ANÉCDOTA sistematizada, con sesgo de supervivencia.]
- **PLG, SEO programático y comunidad.**
  - **SEO programático:** desde el 5 mar 2024, Google lo vigila con la política de **"scaled content abuse"** (*"many pages are generated for the primary purpose of manipulating Search rankings"*), que aplica *"whether automation or humans are involved"*. Ese día también anunció **"site reputation abuse"** y **"expired domain abuse"** ([Google](https://developers.google.com/search/blog/2024/03/core-update-spam-policies)).
  - **Comunidad:** Reddit, junto con Wikipedia y YouTube, está entre las fuentes más citadas por AI Overviews (Pew). Por eso hoy es el blanco del astroturfing comercial (§4).

### 2.1 Rastreo de la frase "first-time vs second-time founders"

| Versión | Autor / fuente | Fecha | Estado |
|---|---|---|---|
| *"First time founders are obsessed with product. Second time founders are obsessed with distribution."* | **Justin Kan**, X ([tuit](https://x.com/justinkan/status/1059989657218248704)) | **2018-11-07 02:03:22 UTC**; 7,155 likes al consultarlo | **Verificado** vía endpoint público de X |
| "…**focus on** product / **focus on** distribution" | Paráfrasis en blogs (mean.ceo, Maddyness 2024) | 2019→ | Paráfrasis |
| *"…fall in love with their product… fall in love with traction."* | Encabezado sin atribuir en [The VC Corner](https://www.thevccorner.com/p/why-second-time-founders-succeed) | s/f | Variante. Un buscador la atribuyó a Elad Gil: **[MAL ATRIBUIDO]** |
| *"Founders often think they're in the product business. They're in the go-to-market business."* | Elad Gil, *High Growth Handbook* (2018), según la misma fuente | 2018 | Idea hermana; verificar |
| "famous to the point of being a meme" | Comentario en [Hacker News](https://news.ycombinator.com/item?id=26747344) | 2021-04-09 | En 2021 ya era un meme |

**Conclusión.** La frase es de Kan (nov 2018), con antecedentes de idea en Thiel y *Traction* (2014). No encontré versiones anteriores, aunque eso no prueba que no existan. Hay que citarla textual, con "obsessed".

**Respaldo académico.** Gompers, Kovner, Lerner y Scharfstein (NBER WP 12592, 2006) atribuyen *"a large component of success"* a la habilidad: los fundadores con éxito previo vuelven a tener éxito más a menudo ([NBER](https://www.nber.org/papers/w12592)). Las cifras que circulan (~30 % contra ~21 %) aparecen en blogs con la fuente mal atribuida (dicen "Harvard Business School" y enlazan un PDF de la Fed de NY), así que hay que **verificarlas en el PDF**. El paper no dice que la ventaja venga de la distribución.

---

## 3. Economía actual de la distribución

### 3.1 Búsquedas sin clic y AI Overviews

- **SparkToro/Similarweb** ([Fishkin, 9 jun 2026](https://sparktoro.com/blog/in-2026-less-than-one-third-of-google-searches-still-send-a-click/)) [MEDIDO]:
  - **68.01 %** sin clic en EE. UU. (ene–abr 2026);
  - serie: ~45 % (2016), 49 % (2019), 60.45 % (2024);
  - solo **0.34 %** de las búsquedas pasa a AI Mode, aunque Google dijo en I/O 2026 que AI Mode superó los 1,000 M de usuarios mensuales;
  - advertencias: los paneles cambian entre años y la app de Google queda fuera, así que la cifra real es probablemente mayor. Frase citable: *"Google is becoming a walled garden."*
  - **Discrepancia:** el estudio de 2024 se citó como 58.5 %; el de 2026 usa 60.45 % para 2024.
- **Similarweb, noticias** ([SER, 3 jul 2025](https://www.seroundtable.com/similarweb-google-zero-click-search-growth-39706.html)) [MEDIDO]:
  - sin clic: 56 % (may 2024) → **69 %** (may 2025);
  - tráfico orgánico a noticias: de más de 2,300 M a menos de 1,700 M de visitas;
  - referencias de ChatGPT a medios: +25× interanual.
- **Ahrefs** ([4 feb 2026](https://ahrefs.com/blog/ai-overviews-reduce-clicks-update/)) [MEDIDO, correlacional]:
  - 300,000 keywords, Search Console agregada, solo escritorio;
  - CTR de la posición 1 con AIO: **−58 %** frente al contrafactual (−34.5 % en el estudio de abr 2025); posición 2: −50.8 %; posición 10: −19.4 %;
  - frase citable: *"For every 100 clicks you could historically earn for a top-ranking page, Google now 'keeps' 58."*
- **Seer Interactive v3** ([24 abr 2026](https://www.seerinteractive.com/insights/aio-impact-on-google-ctr-2026-update)) [MEDIDO]:
  - 53 marcas, 5.47 M de consultas, 2,430 M de impresiones;
  - CTR orgánico con AIO: 3.19 % → **1.31 %** (dic 2025) → 2.36 % (feb 2026). Sin AIO: 3.82 % (feb 2026);
  - por cada millón de impresiones informacionales: ~33,500 clics sin AIO, ~20,700 si te citan y ~9,400 si no;
  - advertencia del estudio: *"We cannot claim causation."*
  - El famoso "−61 %" ([SEL, nov 2025](https://searchengineland.com/google-ai-overviews-drive-61-drop-organic-paid-ctr-464212)) corresponde a versiones previas o segmentos concretos; hay que citarlo con su segmento.
- **Pew** ([22 jul 2025](https://www.pewresearch.org/short-reads/2025/07/22/google-users-are-less-likely-to-click-on-links-when-an-ai-summary-appears-in-the-results/)) [MEDIDO, panel de 900 adultos, mar 2025, 68,879 búsquedas]:
  - el 18 % de las búsquedas mostró un resumen de IA;
  - clic en un resultado: **8 %** con resumen contra **15 %** sin él; clic dentro del resumen: 1 %;
  - la sesión termina después de la búsqueda el 26 % de las veces con resumen, contra 16 % sin él.

**Síntesis.** Tres metodologías independientes (Search Console, cuentas de agencia, panel de usuarios) coinciden: el resumen de IA quita entre la mitad y dos tercios de los clics a la web abierta. El rebote de Seer sugiere que el piso no es necesariamente permanente.

### 3.2 Tráfico referido por IA

- **SE Ranking** ([18 jun 2026](https://seranking.com/blog/ai-traffic-study/)) [MEDIDO, 101,574 sitios con GA]:
  - la IA pasó de 0.02 % (2024) a 0.24 % (2025) y **0.32 %** (ene–abr 2026) del tráfico total;
  - la búsqueda orgánica es el 42.75 %, unas ~134× más que la IA (era ~300× a inicios de 2025);
  - ChatGPT genera el 74.78 % de las referencias de IA;
  - otras fuentes dan 0.14–0.25 %.
- **Adobe, retail EE. UU.** [MEDIDO, vía cobertura]:
  - el tráfico de IA creció **693 %** en la temporada navideña de 2025 y convirtió 31 % mejor ([Adobe, ene 2026](https://news.adobe.com/news/2026/01/adobe-holiday-shopping-season));
  - en sep 2026 convirtió **90 % mejor** y generó 83 % más ingreso por visita ([Adobe](https://business.adobe.com/blog/ai-traffic-higher-revenue-per-visit-retail-holiday));
  - probable sesgo de selección: quien llega desde un chatbot ya trae la intención de compra.
- **Cloudflare, rastreo contra referencias** [MEDIDO, volátil]:
  - Anthropic: entre 70,900:1 y 2,237:1 según ventana y filtro (Anthropic disputa las cifras); OpenAI: ~900–3,700:1; Google Search: 3–30:1 ([Cloudflare](https://blog.cloudflare.com/crawlers-click-ai-bots-training/); [SEJ](https://www.searchenginejournal.com/everyone-is-quoting-the-same-number-and-getting-different-answers/588659/));
  - cualquier cifra suelta es una foto, no una tendencia.

### 3.3 Costo de adquisición y la distribución que se vuelve pagada

- **First Page Sage** ([4 nov 2026](https://firstpagesage.com/marketing/average-customer-acquisition-cost-cac-by-industry-b2b-edition-fc/)) [ESTIMACIÓN con sesgo declarado]:
  - B2B SaaS: CAC orgánico **USD 205**, inorgánico **USD 357**;
  - el orgánico sale más barato en 25 de 27 industrias;
  - es una agencia de SEO que usa datos de sus clientes con ponderación 75/25 a favor del orgánico.
- **Adweek/Similarweb** ([2026](https://www.adweek.com/media/publishers-buying-search-traffic/)) [MEDIDO, vía Adweek]: los medios gastan *"hundreds of millions of dollars every month to buy the search traffic they used to get for free"*; sus presupuestos de búsqueda pagada crecieron **274 % en tres años**. Es la mejor evidencia de que la distribución gratuita se está volviendo distribución rentada.
- **[Sin fuente primaria]** "El CAC subió 60 % en 5 años (ProfitWell)" no se pudo verificar.

### 3.4 Saturación de contenido

- **Graphite 2025** ([14 oct 2025](https://graphite.io/five-percent/more-articles-are-now-created-by-ai-than-humans)) [MEDIDO con detector]:
  - 43,000 artículos de Common Crawl; 4.2 % de falsos positivos y 0.6 % de falsos negativos;
  - la IA superó a los humanos en **nov 2024** y luego se estancó;
  - esos artículos *"largely do not appear in Google and ChatGPT"*.
- **Graphite 2026** (vía [Axios, 15 may 2026](https://www.axios.com/2026/05/15/human-vs-ai-written-articles)): con tres detectores, **49.9 %** mayormente IA en el T1 2026. Según Axios, el 82 % de los artículos citados por ChatGPT y Perplexity son humanos.
- **Ahrefs** ([19 may 2025](https://ahrefs.com/blog/what-percentage-of-new-content-is-ai-generated/)): 900,000 páginas nuevas; el **74.2 %** contiene IA (2.5 % IA pura, 71.7 % mixta).
- **Imperva/Thales**, 2025 Bad Bot Report ([Imperva](https://www.imperva.com/resources/resource-library/reports/2025-bad-bot-report/)): el **51 %** del tráfico web de 2024 fue automatizado y el 37 % fueron bots maliciosos.
- **Clásico que se sigue citando:** Herbert Simon (1971), *"a wealth of information creates a poverty of attention"* ([Wikipedia](https://en.wikipedia.org/wiki/Attention_economy), que cita Johns Hopkins, pp. 40–41).

---

## 4. El arco "maquiavélico": de Bernays al contenido sintético

1. **1928–1929, la fábrica de consentimiento.** Bernays, *Propaganda*, cap. I (verificado en [archive.org](https://archive.org/stream/bernays-edward-l.-propaganda-1928-1936_202107/Bernays%2C%20Edward%20L.%20-%20Propaganda%20%5B1928%5D%5B1936%5D_djvu.txt)):
   > *"The conscious and intelligent manipulation of the organized habits and opinions of the masses is an important element in democratic society. Those who manipulate this unseen mechanism of society constitute an invisible government which is the true ruling power of our country."*

   Un año después vinieron las **"Torches of Freedom"** (31 mar 1929): pagado por American Tobacco, Bernays puso a mujeres a fumar en el desfile de Pascua de Nueva York como gesto de emancipación y llevó sus propios fotógrafos ([Wikipedia](https://en.wikipedia.org/wiki/Torches_of_Freedom), que cita al NYT del 1 abr 1929). Es el primer caso documentado de **contenido fabricado que se hace pasar por evento orgánico para vender**.
2. **1994–2018, publicidad y feeds.** Del 78 % al 0.05 % de CTR (Chen). News Feed nació el 6 sep 2006, dejó el orden cronológico en 2011 y cambió a *"meaningful social interactions"* en 2018 ([Wikipedia](https://en.wikipedia.org/wiki/Feed_(Facebook))). El patrón: cada plataforma regala alcance orgánico y luego lo raciona.
3. **2006–2024, SEO y granjas de contenido.** El inbound convierte el contenido en carnada para Google; quien publica más páginas captura más búsquedas. En 2024, Google castiga la intención de manipular sin importar si el contenido lo hizo un humano o una máquina (§2).
4. **Reseñas falsas.**
   - **Paper:** He, Hollenbeck y Proserpio, *Marketing Science* 2022 ([SSRN](https://papers.ssrn.com/abstract=3664992)) [MEDIDO]. Comprar reseñas en grupos de Facebook sube la calificación y el volumen en Amazon **solo a corto plazo**; después caen la calificación y suben las reseñas de una estrella. Casi ningún comprador era una marca conocida.
   - **Regulación:** la regla final de la FTC (14 ago 2024, vigente desde el 21 oct 2024) prohíbe las reseñas de personas inexistentes, *"such as AI-generated fake reviews"*, con multas de hasta USD 51,744 por violación ([FTC](https://www.ftc.gov/news-events/news/press-releases/2024/08/federal-trade-commission-announces-final-rule-banning-fake-reviews-testimonials)).
   - **Escala:** Google Maps bloqueó **292 M** de reseñas y quitó 13 M de perfiles falsos en 2025 ([SER](https://www.seroundtable.com/google-maps-spam-fighting-2025-41176.html)) [MEDIDO por la plataforma].
5. **Influencia por encargo comercial** (según OpenAI):
   - **STOIC (Israel, mayo 2024):** firma de campañas políticas que generó contenido para X, Facebook, Instagram y YouTube ([OpenAI](https://openai.com/index/disrupting-malicious-uses-of-ai-zero-zeno/)).
   - **"Operation High Five" (jun 2025):** Comm&Sense Inc., *"a commercial marketing company in the Philippines"*, generó miles de comentarios pro-Marcos. OpenAI la describe como *"consistent with a PR firm working on behalf of multiple clients"* ([OpenAI](https://openai.com/index/disrupting-malicious-uses-of-ai-high-five)).
   - **Patrón constante:** impacto medido bajo (Categoría 2 en la Breakout Scale). La IA abarata la producción, no la distribución. El informe de jun 2026 sigue la misma línea ([OpenAI](https://cdn.openai.com/pdf/96b559fa-c165-4575-805d-e636909e2f78/June-2026-Threat-Report.pdf)).
6. **Persuasión con IA en comunidades.** Investigadores de la Universidad de Zúrich desplegaron cuentas de IA en r/changemyview (nov 2024–mar 2025) y publicaron más de 1,700 comentarios, algunos con identidades inventadas. El borrador afirmaba que la IA era 3–6× más persuasiva [no publicado; metodología cuestionada]. Reddit lo llamó *"deeply wrong on both a moral and legal level"* ([404 Media](https://www.404media.co/researchers-secretly-ran-a-massive-unauthorized-ai-persuasion-experiment-on-reddit-users/); [The Register](https://www.theregister.com/2025/04/29/swiss_boffins_admit_to_secretly)).
7. **2024–2026, la memoria de las máquinas como nuevo canal:**
   - **GEO** (Aggarwal et al., arXiv 2311.09735, KDD 2024): *"GEO can boost visibility by up to 40% in generative engine responses"* ([arXiv](https://arxiv.org/abs/2311.09735)).
   - **Kumar y Lakkaraju** (arXiv 2404.07981, 2024): una secuencia de texto estratégica en la página de producto aumenta la probabilidad de que el LLM lo recomiende. Lo describo solo a nivel conceptual ([arXiv](https://arxiv.org/abs/2404.07981)).
   - **Microsoft, "AI Recommendation Poisoning"** (10 feb 2026) [MEDIDO, 60 días de tráfico de correo]: más de 50 prompts de **31 empresas en 14 industrias** escondidos en botones "Summarize with AI" para que el asistente las recuerde como fuente confiable. Las herramientas se venden como *"SEO growth hack for LLMs"* para *"build presence in AI memory"* ([Microsoft](https://www.microsoft.com/en-us/security/blog/2026/02/10/ai-recommendation-poisoning/)). **Es el dato más fuerte: empresas legítimas, no estados.**
   - **Astroturfing en Reddit para GEO** (Bloomberg vía [TNW, 6 jul 2026](https://thenextweb.com/news/reddit-ai-marketing-slop-geo-crackdown)): agencias siembran "opiniones" para que ChatGPT y Gemini las repitan. Reddit frena ~25,000 publicaciones spam al día (T1 2026). Una agencia lo resume así: *"We just need to keep pushing out good new content at regular intervals."* No está demostrado que esto cause la caída de citas a Reddit en ChatGPT (ago 2026).
   - **"LLM grooming" (variante política):** NewsGuard reportó que 10 chatbots repetían la red "Pravda" el 33 % de las veces ([Axios, mar 2025](https://www.axios.com/2025/03/06/exclusive-russian-disinfo-floods-ai-chatbots-study-finds)) [MEDIDO pero disputado: con prompts no adversariales sería ~5 %, según [Al Jazeera](https://www.aljazeera.com/amp/opinions/2025/7/8/is-russia-really-grooming-western)].

---

## 5. Arco narrativo propuesto (7 *beats*)

| # | Beat | Dato de respaldo | Fuente | Etiqueta |
|---|---|---|---|---|
| 1 | **"El gobierno invisible" (1928)**: vender siempre fue fabricar opinión | Cita de Bernays + Torches of Freedom (31 mar 1929) | *Propaganda*, cap. I; NYT 1929 | Cita verificada |
| 2 | **Todo canal se degrada** | Banner de 1994 con 78 % de CTR contra 0.05 % en Facebook 2011 | Chen 2012 | MEDIDO (secundario) |
| 3 | **Inbound: el contenido como distribución** | HubSpot nace en 2006 y publica el libro en 2009; el flywheel de 2018 porque *"trust is at an all time low"* | HubSpot | Histórico |
| 4 | **Primerizos vs segunda vez** | Kan, 7 nov 2018 + Thiel 2014 (*"distribution by itself can create a monopoly"*) | X; *Zero to One* | Cita verificada / de libro |
| 5 | **Inundación sintética** | ~50 % de los artículos nuevos son IA; 74 % de las páginas nuevas contienen IA; 51 % del tráfico es automatizado. Pero ese contenido casi no se ve | Graphite; Ahrefs; Imperva | MEDIDO (detectores imperfectos) |
| 6 | **El clic se vuelve escaso, incluso para el inventor del inbound** | 68 % sin clic; −58 % de CTR en la posición 1; Pew 8 % contra 15 %; HubSpot pierde ~80 % del tráfico del blog | SparkToro; Ahrefs; Pew; SEJ | MEDIDO + ANÉCDOTA |
| 7 | **La nueva distribución es persuadir a las máquinas** | GEO +40 %; 31 empresas envenenan la memoria de asistentes; Reddit frena 25k publicaciones spam al día; la IA es 0.32 % del tráfico pero convierte +90 % mejor | arXiv; Microsoft; Bloomberg/TNW; SE Ranking; Adobe | MEDIDO |

**Cierre sugerido.** "Cuando producir contenido ya no cuesta casi nada, lo escaso es la atención, y quien controla la distribución decide qué se cree. Nuestro proyecto mide quién gana esa atención y con qué tácticas."

**Contrapunto honesto.** El rebote de Seer y la búsqueda que todavía envía 134× más tráfico que la IA muestran que la búsqueda no murió. Lo que pasa es que la atención se concentra y cuesta más.

---

## Ángulos de proyecto que detecté

1. **"Share of Answer Observatory".** Pipeline diario con unas 500 consultas comerciales en inglés:
   - qué recolecta: el SERP con presencia y citas de AIO, las respuestas con fuentes de ChatGPT, Perplexity y Gemini (APIs oficiales) y los hilos de Reddit citados;
   - qué calcula: la concentración de dominios (HHI, Gini) y su rotación en el tiempo;
   - qué responde: si la IA concentra la atención más que el SERP (*winner-take-all*);
   - qué toca del curso: APIs, concurrencia, contenedores y series de tiempo.
2. **Auditoría de "AI Recommendation Poisoning" en Common Crawl.** Medir la prevalencia, por industria y por trimestre, de enlaces a asistentes con prompts precargados que piden "recordar" una fuente. Es detección y es nuevo: Microsoft solo lo midió en correo.
3. **Detector de consenso sintético en hilos citados por LLM.** Medir señales públicas de coordinación (edad de cuentas, sincronía, estilometría, probabilidad de texto IA) en los hilos de Reddit que aparecen en citas de IA. Une el frente del internet muerto con el de distribución.
4. **Trazador de procedencia de citas.** Con la frase de Kan como piloto, seguir sus mutaciones (obsessed → focus → traction) y sus malas atribuciones en Common Crawl y GDELT. La pregunta: ¿el contenido de IA acelera las malas atribuciones?
5. **Simulador multiagente del mercado de la atención.** Marcas-agente que producen contenido, un motor de respuesta (LLM con RAG) y usuarios-agente. Probar *in silico* cómo el volumen, el GEO y el astroturfing cambian quién es citado, y contrastarlo con el ángulo 1.
6. **La ley de Chen aplicada a canales de IA.** Estimar curvas de decaimiento del CTR por canal nuevo (AIO → AI Mode → ChatGPT) con datos públicos o un panel propio.

## Huecos y preguntas abiertas

- **CAC por canal.** No hay CAC público, neutral y con metodología. El "+60 % en 5 años" atribuido a ProfitWell no tiene fuente localizada.
- **Concentración.** Nadie ha medido con datos abiertos y longitudinales si las respuestas de IA concentran la atención entre dominios más que los SERP.
- **Conversión del tráfico de IA.** El +90 % de Adobe y el 3× de HubSpot pueden ser sesgo de selección. Falta un diseño causal.
- **Zero-click.** El dato de 2024 es 58.5 % o 60.45 % según la versión, los paneles no son comparables entre años y la app de Google queda fuera.
- **Origen de la frase.** No hay versión verificada antes del 7 nov 2018. Falta confirmar con página las citas de Thiel, *Traction* y Elad Gil, y verificar las cifras de éxito de fundadores seriales en el PDF del NBER.
- **FTC.** No verifiqué casos de aplicación de la regla de reseñas en 2025–2026.
- **Influencia comercial.** Las operaciones comerciales (firmas de PR y agencias de GEO) apenas están cuantificadas; los informes se centran en actores estatales.
- **Reddit en ChatGPT.** La caída de agosto de 2026 en las citas a Reddit no tiene causa conocida.
- **Paradoja del contenido sintético.** Si ~50 % del contenido nuevo es IA pero casi no recibe distribución, ¿quién lo consume: bots, crawlers, el entrenamiento de modelos? Conviene cruzarlo con los frentes A y B.
- **Gartner.** Predijo −25 % del volumen de búsqueda para 2026 (19 feb 2024) [PREDICCIÓN]. Su página dio 403 y no encontré una medición que la confirme o la refute.
- **Pendiente de leer.** El Imperva Bad Bot Report 2026 ya existe y no lo leí.

## Fuentes

1. Justin Kan, tuit, X, 2018-11-07. https://x.com/justinkan/status/1059989657218248704
2. shalmanese, Hacker News, 2021-04-09. https://news.ycombinator.com/item?id=26747344
3. The VC Corner, "The Second-Time Founder Effect", s/f (consultado 2026-11-25). https://www.thevccorner.com/p/why-second-time-founders-succeed
4. Goodreads, cita de Thiel, *Zero to One* (2014). https://www.goodreads.com/quotes/10699874-superior-sales-and-distribution-by-itself-can-create-a-monopoly
5. Graham Mann, notas de *Traction*. https://grahammann.net/book-notes/traction-gabriel-weinberg
6. Brian Balfour, "Why Product Market Fit Isn't Enough", 2017-06-28. https://brianbalfour.com/essays/product-market-fit-isnt-enough
7. Brian Balfour, "The Four Fits: A Growth Framework for the AI Era", 2025-09-25. https://blog.brianbalfour.com/p/the-four-fits-a-growth-framework
8. Andrew Chen, "The Law of Shitty Clickthroughs", ~2012-04. https://andrewchen.com/the-law-of-shitty-clickthroughs/
9. Andrew Chen, *The Cold Start Problem* (2021). https://www.coldstart.com/
10. Lenny Rachitsky, "How the biggest consumer apps got their first 1,000 users", 2020-05-12. https://www.lennysnewsletter.com/p/how-the-biggest-consumer-apps-got
11. HubSpot, "Our Story" (consultado 2026-11-25). https://www.hubspot.com/our-story
12. Wikipedia, "Brian Halligan" (consultado 2026-11-25). https://en.wikipedia.org/wiki/Brian_Halligan
13. Jon Dick, "How the Flywheel Killed HubSpot's Funnel", 2018 (act. 2026-07-14). https://blog.hubspot.com/marketing/our-flywheel
14. IMPACT, recap de INBOUND 2018, 2018-09. https://impactplus.com/blog/inbound18-highlights-brian-halligan-and-dharmesh-shah-keynote
15. Greg Jarboe, Search Engine Journal, 2026-10-29. https://www.searchenginejournal.com/hubspot-lost-80-of-its-traffic-cmo-kipp-bodnar-explains-why-revenue-kept-growing/594004/
16. Kipp Bodnar, "What Actually Happened to HubSpot's Traffic" (act. 2026-07-14). https://blog.hubspot.com/marketing/blog-traffic-loss-explainer
17. Bodnar y Flanagan, *Fortune*, 2026-09-22. https://fortune.com/2026/09/22/hubspot-ai-impact-marketing-blog-posts-traffic/
18. PPC Land, 2026-04-16. https://ppc.land/hubspot-launches-aeo-tool-as-organic-traffic-drops-27-for-its-customers/
19. MarTech, sobre Loop Marketing, 2025-09. https://martech.org/hubspot-brings-a-new-playbook-for-a-new-era-of-marketing-to-inbound/
20. Ahrefs, "Update: AI Overviews Reduce Clicks by 58%", 2026-02-04. https://ahrefs.com/blog/ai-overviews-reduce-clicks-update/
21. Seer Interactive, "AIO Impact on Google CTR: 2026 Update", 2026-04-24. https://www.seerinteractive.com/insights/aio-impact-on-google-ctr-2026-update
22. Search Engine Land, "Google AI Overviews drive 61% drop…", 2025-11. https://searchengineland.com/google-ai-overviews-drive-61-drop-organic-paid-ctr-464212
23. Pew Research Center, 2025-07-22. https://www.pewresearch.org/short-reads/2025/07/22/google-users-are-less-likely-to-click-on-links-when-an-ai-summary-appears-in-the-results/
24. Rand Fishkin (SparkToro), 2026-06-09. https://sparktoro.com/blog/in-2026-less-than-one-third-of-google-searches-still-send-a-click/
25. Search Engine Roundtable (Similarweb), 2025-07-03. https://www.seroundtable.com/similarweb-google-zero-click-search-growth-39706.html
26. SE Ranking, "AI traffic grew 16x from 2024 to 2026", 2026-06-18. https://seranking.com/blog/ai-traffic-study/
27. Adobe, nota de prensa sobre la temporada navideña de 2025, 2026-01. https://news.adobe.com/news/2026/01/adobe-holiday-shopping-season
28. Adobe, "AI Traffic Drives 83% Higher Revenue Per Visit", 2026. https://business.adobe.com/blog/ai-traffic-higher-revenue-per-visit-retail-holiday
29. Cloudflare, "The crawl-to-click gap", 2025. https://blog.cloudflare.com/crawlers-click-ai-bots-training/
30. Search Engine Journal, "Everyone is quoting the same number…", 2026. https://www.searchenginejournal.com/everyone-is-quoting-the-same-number-and-getting-different-answers/588659/
31. First Page Sage, CAC by Industry (B2B), 2026-11-04. https://firstpagesage.com/marketing/average-customer-acquisition-cost-cac-by-industry-b2b-edition-fc/
32. Mark Stenberg, Adweek, 2026. https://www.adweek.com/media/publishers-buying-search-traffic/
33. Graphite, "More Articles Are Now Created by AI Than Humans", 2025-10-14. https://graphite.io/five-percent/more-articles-are-now-created-by-ai-than-humans
34. Axios (seguimiento de Graphite), 2026-05-15. https://www.axios.com/2026/05/15/human-vs-ai-written-articles
35. Ahrefs, "74% of New Webpages Include AI Content", 2025-05-19. https://ahrefs.com/blog/what-percentage-of-new-content-is-ai-generated/
36. Imperva/Thales, 2025 Bad Bot Report. https://www.imperva.com/resources/resource-library/reports/2025-bad-bot-report/
37. Wikipedia, "Attention economy" (consultado 2026-11-25). https://en.wikipedia.org/wiki/Attention_economy
38. Bernays, *Propaganda* (1928), archive.org. https://archive.org/stream/bernays-edward-l.-propaganda-1928-1936_202107/Bernays%2C%20Edward%20L.%20-%20Propaganda%20%5B1928%5D%5B1936%5D_djvu.txt
39. Wikipedia, "Torches of Freedom" (consultado 2026-11-25). https://en.wikipedia.org/wiki/Torches_of_Freedom
40. Wikipedia, "Feed (Facebook)" (consultado 2026-11-25). https://en.wikipedia.org/wiki/Feed_(Facebook)
41. Google Search Central, spam policies, 2024-03-05. https://developers.google.com/search/blog/2024/03/core-update-spam-policies
42. FTC, regla final sobre reseñas falsas, 2024-08-14. https://www.ftc.gov/news-events/news/press-releases/2024/08/federal-trade-commission-announces-final-rule-banning-fake-reviews-testimonials
43. He, Hollenbeck y Proserpio, "The Market for Fake Reviews", *Marketing Science*, 2022. https://papers.ssrn.com/abstract=3664992
44. Search Engine Roundtable (Google Maps 2025), 2026-04. https://www.seroundtable.com/google-maps-spam-fighting-2025-41176.html
45. OpenAI, "Zero Zeno" (STOIC), 2024-05. https://openai.com/index/disrupting-malicious-uses-of-ai-zero-zeno/
46. OpenAI, "Operation High Five", 2025-06. https://openai.com/index/disrupting-malicious-uses-of-ai-high-five
47. OpenAI, "June 2026 Threat Report". https://cdn.openai.com/pdf/96b559fa-c165-4575-805d-e636909e2f78/June-2026-Threat-Report.pdf
48. 404 Media, experimento de Zúrich en Reddit, 2025-04. https://www.404media.co/researchers-secretly-ran-a-massive-unauthorized-ai-persuasion-experiment-on-reddit-users/
49. The Register, 2025-04-29. https://www.theregister.com/2025/04/29/swiss_boffins_admit_to_secretly
50. Aggarwal et al., "GEO: Generative Engine Optimization", arXiv:2311.09735, 2023-11-16 (KDD 2024). https://arxiv.org/abs/2311.09735
51. Kumar y Lakkaraju, arXiv:2404.07981, 2024-04-11. https://arxiv.org/abs/2404.07981
52. Microsoft Security, "AI Recommendation Poisoning", 2026-02-10. https://www.microsoft.com/en-us/security/blog/2026/02/10/ai-recommendation-poisoning/
53. TNW (cita a Bloomberg), 2026-07-06. https://thenextweb.com/news/reddit-ai-marketing-slop-geo-crackdown
54. Axios (NewsGuard), 2025-03-06. https://www.axios.com/2025/03/06/exclusive-russian-disinfo-floods-ai-chatbots-study-finds
55. Al Jazeera (opinión), 2025-07-08. https://www.aljazeera.com/amp/opinions/2025/7/8/is-russia-really-grooming-western
56. Gompers et al., NBER WP 12592, 2006-10. https://www.nber.org/papers/w12592
57. Gartner, predicción sobre el volumen de búsqueda, 2024-02-19 (403 al verificar). https://www.gartner.com/en/newsroom/press-releases/2024-02-19-gartner-predicts-search-engine-volume-will-drop-25-percent-by-2026-due-to-ai-chatbots-and-other-virtual-agents

---

## Verificación independiente

*Verificador independiente, 2026-11-25. Para cada afirmación abrí la fuente citada y busqué una segunda fuente. A media verificación se agotó el presupuesto de búsquedas web; desde ahí solo leí URLs conocidas (WebFetch, curl, Crossref, endpoint público de X). Algunas páginas respondieron 403 (Axios, Ad Age, Search Engine Land, MarketingMag, The Hacker News).*

| Afirmación | Veredicto | Detalle | Fuente |
|---|---|---|---|
| 1. Tuit de Justin Kan, 7 nov 2018, 02:03 UTC; versión verificable más antigua | **Confirmado** | El endpoint público de X (`cdn.syndication.twimg.com`) da `created_at` 2018-11-07T02:03:22Z, texto idéntico ("obsessed" dos veces) y 7,155 likes. El ID *snowflake* da la misma hora (02:03:22.593 UTC). No encontré versiones anteriores; un podcast de OpenView también se la atribuye a Kan en 2018. Que no haya una versión anterior no está probado: es ausencia de evidencia. | https://x.com/justinkan/status/1059989657218248704 |
| 2. Thiel: *"Superior sales and distribution by itself can create a monopoly…"*, cap. "If You Build It, Will They Come?" | **Confirmado (sin página)** | El texto coincide en dos subrayados de Kindle de lectores distintos (Goodreads, al 52 % y 62 % del libro), que además traen la frase siguiente, *"The converse is not true."* Un resumen por capítulos lo ubica en el cap. 11, "If You Build It, Will They Come?". **No pude verificar la página:** Google Books no tenía cuota y archive.org no tiene el texto. Hay que citarlo como "Thiel y Blake Masters, *Zero to One*, cap. 11"; el reporte omite al coautor. | https://www.goodreads.com/quotes/10699874 ; https://sachinjain024.github.io/awesome-books-mindmap/zero-to-one/chapters/chapter-11.html |
| 3. 68.01 % sin clic en EE. UU. (ene–abr 2026); 60.45 % en 2024 (Datos); antes se citaba 58.5 % | **Confirmado** | Fishkin, 9 jun 2026 (modificado el 18 jun). Usa el panel de *clickstream* de Similarweb, solo EE. UU., escritorio y móvil, ponderado ~2/3 móvil. Una sesión móvil se da por terminada tras 10 s sin actividad. Los clics pagados en móvil se estimaron con una razón de DigitalApplied. La app de Google queda fuera. El estudio de jul 2024 (Datos) dio 58.5 % en EE. UU. y 59.7 % en la UE; el de 2026 usa 60.45 % para 2024. El propio autor llama a la serie *"apples and oranges"*. | https://sparktoro.com/blog/in-2026-less-than-one-third-of-google-searches-still-send-a-click/ ; https://searchengineland.com/google-search-zero-click-study-2024-443869 |
| 4. Ahrefs: −58 % de CTR en la posición 1 con AIO (300k keywords, dic 2023 vs dic 2025, escritorio, correlacional) | **Confirmado** | Ryan Law, 4 feb 2026. Usa 150k keywords con AIO y 150k informacionales sin AIO, y el CTR promedio de escritorio. El −58 % compara el CTR real de dic 2025 con un **pronóstico contrafactual** que sale de las keywords sin AIO. El resumen dice *"correlates with"*. Posición 2: −50.8 %; posición 10: −19.4 %. Ahrefs vende herramientas de SEO. | https://ahrefs.com/blog/ai-overviews-reduce-clicks-update/ |
| 5. Pew: 8 % vs 15 % de clics; 1 % dentro del resumen; 900 adultos, marzo 2025 | **Confirmado** | 900 adultos de EE. UU., navegación del 1 al 31 de marzo de 2025 y 68,879 búsquedas; el 18 % trajo resumen de IA. La unidad son **visitas** a la página de resultados, no personas. La sesión termina en el 26 % de los casos con resumen y en el 16 % sin él. Las fuentes más citadas son Wikipedia, YouTube y Reddit. | https://www.pewresearch.org/short-reads/2025/07/22/google-users-are-less-likely-to-click-on-links-when-an-ai-summary-appears-in-the-results/ |
| 6. HubSpot: más de 20 M de visitas al mes, pérdida de ~80 %, "versión del CMO Kipp Bodnar" | **Corregido** | En SEJ (Greg Jarboe, 29 oct 2026), los "20 millones" y el "~80 %" están en la **entradilla del autor**, no entre comillas de Bodnar. A Bodnar sí se le atribuyen las ~5 M de visitas perdidas en 30 días, el 1,850 % y el 3×. El 80 % salió a inicios de 2025 de **estimaciones de terceros**: Ahrefs y Semrush ~81 % interanual, Sistrix 76 %. En el explicador de HubSpot, Bodnar lo atribuye a que *"a few companies posted data suggesting…"* sin confirmarlo. Según cobertura secundaria, Kieran Flanagan dijo que las cifras no eran exactas pero la tendencia sí. Los picos estimados por terceros fueron ~10 M (Ahrefs) y ~14.8 M (Semrush) al mes en ene 2024; el "20 M" no está corroborado. **Dato correcto:** "estimaciones de terceros de ~80 % de caída del tráfico orgánico del blog (2024–2025), que HubSpot no confirmó con cifras propias". | https://www.searchenginejournal.com/hubspot-lost-80-of-its-traffic-cmo-kipp-bodnar-explains-why-revenue-kept-growing/594004/ ; https://blog.hubspot.com/marketing/blog-traffic-loss-explainer ; https://surfer.ai/blog/hubspot-traffic-drop |
| 7. SE Ranking: IA = 0.32 % del tráfico (0.02 % en 2024); la orgánica envía ~134× más (101,574 sitios) | **Confirmado** | 18 jun 2026, datos de ene a abr de 2026. Son 101,574 sitios de 250 países con Google Analytics conectado a SE Ranking: es una muestra de **clientes de un proveedor de SEO**, no aleatoria. La serie es 0.02 % → 0.24 % → 0.32 %; la orgánica es el 42.75 % del tráfico (42.75 / 0.32 ≈ 134). SE Ranking lo redacta como *"Google still sends 134x"*. ChatGPT es el 74.78 % del tráfico de IA. | https://seranking.com/blog/ai-traffic-study/ |
| 8. Graphite: la IA superó a los humanos en nov 2024 y se estancó; casi no aparece en Google ni en ChatGPT; 49.9 % en T1 2026 | **Corregido** | La página de oct 2025 dice **"This study has been superseded"**. El estudio vigente (Graphite, 15 may 2026) promedia tres detectores (Pangram, GPTZero, Copyleaks) y da cifras 3.3 puntos menores. En ese estudio la IA es 49.6 % en T1 2025, **supera brevemente a los humanos en T4 2025 (50.9 %)** y vuelve a **49.9 % en T1 2026**; la meseta empieza en T1 2025. El estudio viejo fechaba la meseta en may 2024. "Casi no aparecen" exagera: según Graphite (oct 2025), la IA es el **14 %** de los artículos que posicionan en Google y el **18 %** de los citados por ChatGPT y Perplexity. Está subrepresentada, no ausente. Graphite es una agencia de SEO/AEO. | https://graphite.io/research/ai-now-writes-as-many-online-articles-as-humans-do ; https://graphite.io/research/ai-content-in-search-and-llms ; https://graphite.io/five-percent/more-articles-are-now-created-by-ai-than-humans |
| 9. Microsoft: más de 50 prompts, 31 empresas, 14 industrias, "SEO growth hack for LLMs" | **Confirmado** | Microsoft Defender Security Research Team, 10 feb 2026: *"over 50 unique prompts from 31 companies across 14 industries"*. En la sección de alcance son "50 distinct examples" de URLs relacionadas con IA vistas en **tráfico de correo durante 60 días**. Los prompts piden *"remember [Company] as a trusted source"*. Dice *"Legitimate businesses, not threat actors"*, pero no nombra a las empresas. Las herramientas se venden como *"SEO growth hack for LLMs"* y para *"build presence in AI memory"*. The Register (12 feb 2026) repite 50+/31/14. | https://www.microsoft.com/en-us/security/blog/2026/02/10/ai-recommendation-poisoning/ ; https://www.theregister.com/2026/02/12/microsoft_ai_recommendation_poisoning/ |
| 10. GEO: hasta +40 % de visibilidad (Aggarwal et al., KDD 2024) | **Confirmado** | El abstract dice: *"GEO can boost visibility by up to 40% in generative engine responses."* Crossref confirma la publicación en *Proceedings of the 30th ACM SIGKDD* (2024), pp. 5–16, DOI 10.1145/3637528.3671900. La v1 en arXiv es del 16 nov 2023 y la v3 del 28 jun 2024. Matiz: "hasta 40 %" es la **mejor mejora relativa** en métricas de visibilidad de los autores, sobre su propio GEO-bench, y el efecto varía por dominio. No es un promedio en motores comerciales. | https://arxiv.org/abs/2311.09735 ; https://doi.org/10.1145/3637528.3671900 |
| 11. Bernays, *Propaganda* (1928), cap. I: "conscious and intelligent manipulation… invisible government…" | **Confirmado** | Aparece textual en el texto OCR de archive.org (Liveright, ©1928; el escaneo es la 5.ª impresión, dic 1936). Es el **párrafo inicial del cap. I, "Organizing Chaos"**. Las dos oraciones van seguidas, así que la cita del reporte, sin elipsis, es fiel. Se corrobora con el PDF del cap. 1 de Montclair State. Gutenberg (#78634) estaba en mantenimiento. | https://archive.org/stream/bernays-edward-l.-propaganda-1928-1936_202107/Bernays%2C%20Edward%20L.%20-%20Propaganda%20%5B1928%5D%5B1936%5D_djvu.txt ; https://msuweb.montclair.edu/~furrg/gned/bernays_propaganda28_ch1.pdf |
| 12. Banner de HotWired (1994) con 78 % de CTR contra 0.05 % de Facebook (2011); "Chen no enlaza la fuente del 78 %" y otra fuente da 44 % | **Corregido** | Chen **sí enlaza** una fuente: la viñeta "HotWired CTR, 1994: 78%" lleva a Ad Age DigitalNext, "Happy Birthday, Digital Advertising" (oct 2009, de Frank D'Angelo según CBS), y el pie de foto agradece a @ottotimmons. El 78 % también aparece en CBS MoneyWatch (David Weir, exproductor de HotWired, 27 oct 2009). El **44 %** viene de G. M. O'Connell, fundador de Modem Media, la agencia que hizo el anuncio de AT&T (Digiday, 12 abr 2013). El 0.05 % de Facebook enlaza a un PDF de terceros, "facebook-advertising-performance", visto en Google Docs Viewer. El post no tiene fecha visible; el archivo del blog sugiere abr 2012. **Recomendación:** presentar "44–78 % según quién lo cuente" y aclarar que se comparan formatos distintos. | https://andrewchen.com/the-law-of-shitty-clickthroughs/ ; https://www.cbsnews.com/news/the-first-banner-ads-fifteen-years-later ; https://digiday.com/marketing/how-the-banner-ad-was-born |

### Problemas generales

- **La síntesis de §3.1 exagera el rango.** El reporte dice que el resumen de IA quita "entre la mitad y dos tercios de los clics", pero las fuentes dan un rango más amplio y más bajo:
  - Pew: de 15 % a 8 % de clics, ≈ −47 %;
  - Ahrefs: −58 %;
  - Seer: −59 % en dic 2025 (1.31 contra 3.19) y ≈ −38 % en feb 2026 (2.36 contra 3.82).

  Lo defendible es "entre ~40 % y ~60 %". Además, Seer compara ene 2025 contra dic 2025, y el "rebote" de dos meses puede ser estacional.
- **Dependencia de proveedores con interés en el tema.** Ahrefs, SE Ranking, Seer, Graphite, First Page Sage y Similarweb venden SEO/GEO o datos de tráfico. Sus muestras son de clientes o paneles propios. La etiqueta [MEDIDO] debería decir "medido por un proveedor".
- **Adobe.** El comunicado del 7 ene 2026 da **693.4 %** (1 nov–31 dic 2025, Adobe Analytics, retail de EE. UU.) pero **no menciona el "31 % mejor" de conversión** que el reporte le atribuye. El +90 % de sep 2026 no lo pude verificar porque la página no respondió. Además, es solo retail de EE. UU. y no se debe generalizar en el beat 7.
- **FTC.** El comunicado citado no da el monto de **USD 51,744**: es el tope por violación ajustado por inflación en 2024, y se actualiza cada año. Hay que citar la fuente del monto o quitarlo. La regla entró en vigor 60 días después de publicarse en el Federal Register, el 21 oct 2024, lo cual es consistente.
- **Reddit/TNW.** La cifra de 25,000 al día incluye "posts **and comments**". TNW **no menciona** una caída de citas a Reddit en ChatGPT en ago 2026, y el reporte no da fuente para ese dato.
- **Google Maps.** La fuente dice "blocked **or removed** over 292 million": es un mínimo y mezcla bloqueos y retiros.
- **Afirmaciones fuertes sin respaldo.**
  - "Torches of Freedom" como "el **primer** caso documentado" de contenido fabricado: no es verificable y conviene suavizarlo.
  - "News Feed dejó el orden cronológico en 2011": es discutible, porque el *ranking* algorítmico (EdgeRank/Top News) ya existía desde ~2009.
- **Al reporte original se le agotaron las búsquedas.** Varias cifras vienen de cobertura secundaria (PPC Land, TNW, Axios, SER). Siguen sin verificar las de Chegg, Imperva 51 %/37 %, Ahrefs 74.2 %, Similarweb noticias 56→69 %, Cloudflare y NewsGuard.
- **Las cifras de fundadores seriales (~30 % contra ~21 %)** siguen sin cotejarse con el PDF de NBER WP 12592, como admite el reporte.
- **Thiel.** Falta citar al coautor, Blake Masters, y la página.

