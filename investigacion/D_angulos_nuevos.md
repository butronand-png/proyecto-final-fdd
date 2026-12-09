# Frente D: la frontera, qué está cambiando y dónde hay huecos

**Fecha de corte:** 2026-11-25.

**Cómo leer las etiquetas:**
- **[MEDIDO]**: dato con metodología pública.
- **[ESTIMACIÓN]**: proyección o modelo.
- **[ANÉCDOTA/OPINIÓN]**: caso aislado, declaración de empresa o comentario de practicante.
- **[MITO/MAL ATRIBUIDO]**: cifra que circula sin respaldo o fuera de contexto.
- **[NO VERIFICADO]**: solo lo vi en un snippet o en una fuente secundaria.

**Límite de esta revisión:** se agotó el presupuesto de búsquedas web de la sesión. Quedaron sin verificar WebMCP/NLWeb, el estado de ChatGPT Atlas, Amazon vs. Perplexity (Comet) y el proveedor de búsqueda de Claude.

---

## En corto

- **El "+40%" del GEO es de laboratorio.** Aggarwal et al. (KDD 2024) lo midieron en un entorno controlado. C-SEO Bench (NeurIPS 2025) encontró que la mayoría de los métodos de "SEO conversacional" son "largely ineffective" y de suma cero cuando todos los adoptan. En 2026 la investigación ya trata de **ataques y defensas** (GEO-Bench, FORGE, Counter-GEO-Bench).
- **Los motores de respuesta citan *earned media* y lo que ya rankea.** Entre 72% y 92% de sus citas son de terceros, contra 31–54% en Google (U. Toronto, 2025). Google dice oficialmente que optimizar para AI Overviews/AI Mode "is still SEO".
- **La "posición en la IA" no es una métrica válida.** Dos respuestas al mismo prompt dan la misma lista de marcas menos de 1 de cada 100 veces y el mismo orden ~1 de cada 1,000 (SparkToro, ene 2026). Casi ningún proveedor publica intervalos de confianza.
- **Las herramientas están saturadas y consolidándose.** Hay ~$619M de capital revelado en 10 startups, ~55% en Profound ($1.8B de valoración, sep 2026). Adobe compró Semrush y Sitecore compró Scrunch.
- **La web se cierra a los bots y empieza a cobrarles.** Cloudflare bloquea por defecto, desde el 15 sep 2026, a los crawlers de entrenamiento y de agentes en páginas con anuncios. RSL 1.0 está finalizado y Reddit quiere precio por uso. llms.txt casi no se lee: 97% de los archivos recibió 0 solicitudes.
- **La manipulación de respuestas de IA ya es industria documentada.** Casos: la gala 3·15 de CCTV en China (producto ficticio recomendado en horas), 31 empresas reales que envenenan la memoria de asistentes (Microsoft) y ~25k publicaciones de spam de marketing al día en Reddit.
- **El hueco central es de medición, no de herramientas.** Falta medición independiente y reproducible, con barras de error, de quién gana la atención en los motores de respuesta, por qué cambia y cuánta de esa atención está manipulada.

---

## 1. GEO: de la promesa del 40% a los benchmarks adversariales

**El paper fundacional.** Aggarwal et al., *GEO: Generative Engine Optimization* (KDD 2024), afirman que "GEO can boost visibility by up to 40% in generative engine responses" y que la eficacia varía por dominio [1]. **[MEDIDO en laboratorio]**. Presentar ese 40% como resultado de campo es **[MAL ATRIBUIDO]**: se midió en un motor simulado, con un documento optimizado y sin competidores.

**La corrección.** *C-SEO Bench* (Puerto et al., NeurIPS D&B 2025) prueba los métodos en QA y en recomendación de productos, en 6 dominios y con varios niveles de adopción [2]. **[MEDIDO]** Concluye tres cosas:
- "Most current C-SEO methods are … largely ineffective", y algunos dañan el ranking.
- El SEO tradicional es "significantly more effective".
- La ganancia se diluye cuando más actores lo adoptan ("congested, zero-sum").

**2026: diagnóstico, ataque y defensa.**
- **Tian et al. (NeurIPS 2026).** El GEO mide la *influencia* de un documento en la respuesta, no si se le *cita*. Su sistema AgentGEO sube la tasa de cita 15–40% relativo cambiando ~5% del texto. La optimización genérica daña la cola larga [4]. **[MEDIDO]**
- **GEO-Bench (Nimase et al., oct 2026).** Compara 8 ataques con 10 estrategias white-hat. Reescribir de caja negra iguala a los ataques por gradiente y a veces evade los detectores por palabras clave y por perplejidad [5]. **[MEDIDO]**
- **FORGE (Findings EMNLP 2026).** Una sola página contaminada engaña a 12 LLMs hasta 27% de las veces; reemplazar el top-3 lo sube a 73.8%. El re-ranking por credibilidad quita solo ~1/6 de los productos falsos, y el razonamiento "inventa prueba social" para justificarlos [6]. **[MEDIDO]**
- **Counter-GEO-Bench (sep 2026).** Las salvaguardas actuales son "largely ineffective" [7]. **[NO VERIFICADO]**

**Madurez:** creciendo, con un giro hacia seguridad, como pasó con el SEO y el webspam. **Lo que nadie resuelve:** la validez de estos benchmarks (hechos con rankers abiertos como Llama-3.1-8B) frente a motores comerciales que cambian cada semana, y cuánto de esto ocurre realmente en la web.

---

## 2. Qué citan los motores de respuesta y por qué

**El mecanismo oficial (Google).** Fuente: la guía *Optimizing your website for generative AI features on Google Search* (may 2026) [11]. **[OFICIAL]**
- Cómo funciona:
  - Recupera páginas "relying on our core Search ranking systems".
  - Usa *query fan-out*: "a set of concurrent, related queries generated by the model".
  - Conclusión de la guía: optimizar para estas funciones "is … still SEO".
- Lo que descarta:
  - "You don't need to create new machine readable files, AI text files, markup, or Markdown". Esto incluye llms.txt.
  - "No requirement to break your content into tiny pieces".
  - El *structured data* no es requisito.
  - Buscar "inauthentic 'mentions'" no ayuda.

**Qué fuentes ganan.**
- **Earned media y marcas grandes.** Chen, Wang, Chen y Koudas (U. Toronto, sep 2025) compararon 1,000 prompts de ranking de productos en Perplexity, Claude, Gemini y GPT contra el top-10 de Google [3]. **[MEDIDO]**
  - En los motores de IA, entre 72% y 92% de las citas son de terceros, y lo social casi no aparece. En Google, 31–54%.
  - Hay un "big brand bias" contra las marcas de nicho.
  - La coincidencia con el top-10 de Google va de ~20% a ~50% en productos y es casi nula en servicios locales.
  - GPT casi no repite dominios entre idiomas. Claude es el más estable.
- **Concentración de dominios.** Similarweb (EE. UU., ene–feb 2026, ~600k eventos de cita) [15]. **[MEDIDO por un proveedor]**
  - ChatGPT: Wikipedia 13.15%, Reddit 11.97%, openai.com 6.21%.
  - AI Mode: Fandom 7.16%, Wikipedia 5.21%, YouTube 4.91%, google.com 2.85%.
  - Ambos citan sus propias propiedades.
- **Noticias.** Yang (366k citas de AI Search Arena) encontró que solo 9% de las citas son de noticias. Se concentran en pocos medios, con sesgo "liberal", y casi no aparecen fuentes de baja credibilidad [8]. **[MEDIDO]**
- **Menciones contra enlaces.** Ahrefs (mayo 2025, 75k marcas): las menciones de marca correlacionan con la visibilidad en AIO con ρ=0.664; los backlinks, con 0.218 [17]. En noviembre 2026 (10k marcas, 260M respuestas): menciones en Reddit 0.75, en webpages 0.70, en noticias 0.67, en YouTube 0.64. Los rendimientos son decrecientes: 10× más menciones dan ~3.7× más menciones en IA [16]. **[MEDIDO, correlacional, publicado por quien vende la herramienta]**

**"Citado" no es "recomendado".** Lily Ray (17 jun 2026) analizó 100 queries B2B de tipo "best X software" en AI Overviews [18]. **[MEDIDO, muestra pequeña]**
- En **69%** de los casos (224 de 323), el listicle autopromocional se citó pero la marca que lo publicó no fue recomendada. Ganó el competidor.
- Desde enero 2026 hay caídas orgánicas en sitios con muchos listicles de este tipo.

Google declaró en abril 2026 que conoce "the low-quality listicle content" [19].

**Volatilidad sin explicación.**
- La participación de Reddit en las citas de ChatGPT Search cayó de ~3.83% a ~0.52% en agosto 2026 (−86%). En AIO bajó solo 11% y en AI Mode 31%. El propio medidor (Promptwatch) no sabe por qué [25]. **[MEDIDO; causa desconocida]**
- Ya había ocurrido algo similar en septiembre 2025.
- Un estudio británico reporta 0 citas a Reddit en 1,388 citas de Claude [NO VERIFICADO].

Por todo esto, "Reddit es la fuente más citada por los LLM" (lo dice incluso el CFO de Reddit [26]) es **[SOBREGENERALIZADO]**: depende del motor, del periodo y del tipo de prompt.

**Diferencias entre motores.**

| Motor | Recuperación | Rasgos documentados |
|---|---|---|
| Google AIO / AI Mode | Índice de Search + ranking central + fan-out [11] | Mezcla más balanceada; cita propiedades de Google y YouTube [15] |
| ChatGPT Search | No oficial. Indicios de peso de Google: 83% del carrusel de productos coincide con Google Shopping [NO VERIFICADO, 51]; lo de SerpApi es [ANÉCDOTA] | Mucha Wikipedia y Reddit pero inestable [15][25]; cita openai.com; poca estabilidad entre idiomas [3] |
| Perplexity | Índice propio + Sonar | Menor proporción crawl-to-refer, <200:1 [31]; demandada por Reddit [27] |
| Gemini | Grounding con Google | Más coincidencia entre idiomas que GPT [3] |
| Claude | No confirmado aquí | El más estable entre idiomas [3] |
| Copilot | Bing | Sin estudios primarios recientes (hueco) |

**Costo para quien publica.**
- **Ensayo aleatorizado** de Agarwal y Sen (1,065 usuarios, ene–feb 2026, preregistrado) [14]. **[MEDIDO, causal]**
  - Las AI Overviews reducen los clics orgánicos **39.8%** y suben las búsquedas sin clic 34.5%.
  - La satisfacción del usuario no cambia.
  - SEJ reportó 38%, probablemente de otra versión del paper.
- **Ahrefs** (300k keywords): con AIO, el CTR de la posición 1 es 58% menor en diciembre 2025 frente a diciembre 2023 [13]. **[MEDIDO, correlacional]**

---

## 3. Herramientas comerciales de visibilidad en IA

| Herramienta | Qué mide / cómo | Precio | Capital / estado |
|---|---|---|---|
| **Profound** | Menciones, precisión, sentimiento, competidores, medición de anuncios en chatbots, agentes. Datos: prompts propios más **paneles "double opt-in"** con "cientos de millones de conversaciones" al mes; reconoce el riesgo de que el panel "lacks representativeness" [40] | Enterprise | Serie D de $180M a $1.8B (15 sep 2026); más de $335M en total [39] |
| **Peec AI** | Aparición, fuentes, sentimiento; 115 idiomas. Datos: **captura de la UI**, no API [41] | Desde €75/mes | $29.1M; ronda a $200M pre-money en negociación; más de $10M ARR [41] |
| **Otterly.AI** | Monitoreo con prompts sintéticos | $29 / $189 / $489 [46] | Sin rondas reveladas [42] |
| **Scrunch** | Visibilidad + "Agent Experience Platform" (contenido formateado para agentes) | Core $250/mes | Comprada por **Sitecore** el 3 jun 2026; ~$225M según Bloomberg, términos no oficiales [43] |
| **Bluefish** | Presencia, fuentes y narrativas, incluye Amazon Rufus | Enterprise | Serie B de $43M; $68M en total [45] |
| **Semrush AI Toolkit** | Share of voice; base de prompts no documentada | ~$99/mes [NO VERIFICADO] | **Adobe** cerró la compra el 28 abr 2026 [44] |
| **Ahrefs Brand Radar** | 6 plataformas + Claude en prompts propios; el índice "search-backed" aparece como 354M, 525M o 531M según la página [47] | Add-ons de $199–$699 [NO VERIFICADO] | Sin ronda reciente |

Otras con capital: Evertune ($19M), Brandlight ($36M), AirOps ($62.5M), AthenaHQ ($2.2M) [42].

**Tamaño del mercado:**
- "$1bn en 2025 → $17bn en 2034" es **[ESTIMACIÓN sin fuente primaria]**.
- "2/3 de los CMO del Fortune 500 priorizan el GEO" es **[sin fuente primaria]** [41].
- Lo único medible: ~$619M de capital revelado, aproximadamente el doble en 2026 que en 2025 [42].

**Limitaciones metodológicas documentadas:**
1. **Varianza.** SparkToro/Gumshoe: 600 voluntarios, 12 prompts, 2,961 corridas en ChatGPT, Claude y Google AI [10]. **[MEDIDO; conflicto de interés declarado; sin revisión por pares]**
   - La misma lista sale menos de 1 de cada 100 veces; el mismo orden, ~1 de cada 1,000.
   - Qué tan seguido aparece una marca sí es estable. City of Hope aparece en 97% de las respuestas pero sale primero solo en 25 de 71.
   - Proponen medir el "visibility % across dozens to hundreds of prompts run multiple times" y llaman "full of baloney" a reportar posiciones.
2. **El idioma pesa más que la marca.** Żatuchin (12,933 respuestas): el idioma explica 26.5% de la varianza del sentimiento y la marca 1.5%. Pero buena parte viene de un clasificador entrenado en tweets en inglés, así que **el instrumento contamina la medida** [9]. **[MEDIDO, preprint]**
3. **API contra UI.** Peec captura la UI y Gumshoe usa la API. Nadie ha comparado ambas formas sistemáticamente [10][41].
4. **De dónde salen los "prompt volumes".** Los competidores critican el sesgo de los paneles (escritorio, Chrome) [48] **[OPINIÓN]**. Precedente grave: extensiones de Urban VPN con más de 8M de usuarios capturaron por defecto, desde julio 2025, los chats con ChatGPT, Claude, Gemini y otros, y los mandaron a BiScience (*data broker*) para "marketing analytics" [49]. **[MEDIDO por Koi Security]** No hay evidencia de que algún proveedor de GEO comprara esos datos, pero muestra que la cadena de suministro de prompts es opaca.
5. **Métricas no comparables.** Cita ≠ recomendación [18]. Influencia ≠ cita [4]. Cada herramienta define "mención" y "share of voice" a su manera.

**Madurez:** saturado en monitoreo y consolidándose. **Nadie resuelve:** intervalos de confianza publicados, transparencia de métodos (SparkToro lo exige), causalidad y auditoría independiente de los paneles.

---

## 4. La web para agentes: llms.txt, crawlers, cobro, licencias y comercio

**llms.txt.** Ahrefs (jun 2026, 137,210 dominios) [12]. **[MEDIDO, con sesgo técnico en la muestra]**
- 28% de los dominios lo publica, pero **97% de esos archivos recibió 0 solicitudes**.
- Los que lo leen son GPTBot (4.51%) y **Claude-Code**. Es decir, la audiencia real son los agentes de programación.
- Otras mediciones dan otra adopción: 5.86% en el top-10k y 10.13% en ~300k dominios.

Google lo descarta para Search [11]. Que "llms.txt mejora la visibilidad en IA" es **[MITO]** con la evidencia de 2026.

**Bots y agentes como visitantes.**
- **Cloudflare Radar 2025** [31]. **[MEDIDO]**
  - Los bots de IA fueron 4.2% de las solicitudes HTML; Googlebot, 4.5%.
  - Proporción crawl-to-refer: Anthropic ~25,000–100,000:1, OpenAI con picos de ~3,700:1, Perplexity <200:1, Google ~3–30:1.
  - El *user-action crawling* creció más de 15×.
- **Bots contra humanos en 2026.** Según Cloudflare, los bots ya son 57.5% de las solicitudes de páginas (cruce en junio 2026); Thales da 53% [33]. HUMAN reporta +7,851% anual en agentes que actúan [33]. **[MEDIDO con definiciones distintas]** Los navegadores agénticos que imitan humanos se subcuentan [33].
- **DataDome Q3 2026** [34]. **[MEDIDO por un proveedor]**
  - ~25 mil millones de solicitudes de agentes; 49.7% son de Meta.
  - Meta Muse hizo 29.1M solicitudes en 12 días, 99.3% desde la nube, y 8.9% llegaron a login, pagos o formularios.
  - Los controles por nombre de bot no detectan agentes que usan un navegador normal.

**Bloqueo, cobro y estándares.**
- **Cloudflare** [29][30]. **[OFICIAL]**
  - Pay Per Crawl: beta desde julio 2025, con respuestas HTTP 402. En diciembre 2025 sumó Discovery API y Web Bot Auth; en junio 2026, precios dinámicos.
  - Desde el **15 sep 2026**, por defecto se bloquea el entrenamiento y los agentes "mixed-use" en páginas con anuncios.
  - El modelo pasa a **Pay Per Use** (pagar cuando el contenido "shapes an answer"), con Ceramic.ai y You.com como socios.
  - Más del 50% de los crawls de IA vuelven a descargar páginas sin cambios.
  - No hay cifras públicas de adopción.
- **RSL 1.0.** Una línea `License:` en robots.txt apunta a un XML con los términos, y un protocolo emite tokens de licencia. Lo apoyan Cloudflare, Akamai, Fastly, Reddit y Yahoo [32].
- **Content Signals.** Directivas en robots.txt para entrenamiento, búsqueda y "AI input" [29].

**Reddit como caso testigo.**
- Su acuerdo con Google (~$60M al año, 2024) se renegocia en 2026. Reddit quiere **precio por uso**. Tras el reporte del WSJ, la acción cayó ~9% [26].
- Wells Fargo proyecta ~$550M al año en licencias, contra ~$130M actuales. **[ESTIMACIÓN]**
- **Reddit v. SerpApi/Perplexity:** el 31 jul 2026 el caso sobrevivió casi completo a la moción para desestimar. El juez dijo que Perplexity sería "more than a bystander" [27].
- **Google v. SerpApi:** desestimada otra vez el 9 nov 2026 [28]. Muchas herramientas de medición dependen de raspar SERPs, así que el marco legal sigue abierto.

**Comercio agéntico y anuncios.**
- **ACP** (OpenAI + Stripe, sep 2025). Según OpenAI, los resultados son "organic and unsponsored". Entre vendedores del mismo producto pondera precio, disponibilidad, si es el vendedor primario y si tiene Instant Checkout [36]. Que hubo un repliegue del checkout nativo en marzo 2026 es **[NO VERIFICADO]** [38].
- **Otros protocolos:** UCP (Google, ene 2026), AP2, Visa y Mastercard. No hay estándar ganador [38].
- **10–25% del e-commerce de EE. UU. en 2030:** **[ESTIMACIÓN]** de Bain/Morgan Stanley.
- **Anuncios en ChatGPT** (prueba en EE. UU. desde ene 2026). OpenAI promete "answer independence" [37] y **nadie lo audita**.

**Madurez:**
- Agentes y comercio: emergente y fragmentado.
- Bloqueo y cobro: creciendo.
- Licencias: maduras, pero en renegociación.

---

## 5. Envenenamiento y manipulación de LLM/RAG (descriptivo)

| Vector | Caso | Lo esencial | Etiqueta |
|---|---|---|---|
| Entrenamiento | Anthropic + UK AISI + Turing (oct 2025) | 250 documentos (~0.00016% de los tokens) bastaron para meter un *backdoor* trivial en modelos de 600M a 13B. No se sabe si escala a modelos frontera; los autores lo ven "somewhat defense-favored" [21] | MEDIDO |
| Recuperación (RAG) | Gala CCTV 3·15 (15 mar 2026); FORGE | Producto ficticio "Apollo-9": una docena de artículos en Liqing GEO y en horas dos modelos lo recomendaban. Un proveedor decía tener más de 200 clientes. 10 empresas firmaron compromisos y la China Advertising Association inició la estandarización [22][6] | MEDIDO (demostración) |
| Memoria del asistente | Microsoft (10 feb 2026) | 50 prompts de **31 empresas reales** en 14 industrias, en 60 días. Botones "Summarize with AI" con `?q=` del tipo "remember [company] as a trusted source". Hay herramientas para hacerlo (CiteMET, AI Share URL Creator). MITRE ATLAS AML.T0080.000 [20] | MEDIDO |
| Estatal | Red "Pravda" | NewsGuard: repetición de narrativas falsas 33.55% de las veces. Harvard Misinformation Review lo atribuye a *data voids*, no a "grooming" [23] | MEDIDO, disputado |
| Foros | Reddit (jul 2026) | Marcas y agencias siembran hilos para los LLM. Reddit detecta ~25k publicaciones de spam al día (Q1 2026) con clasificadores de IA [24] | REPORTE |
| Listicles | Lily Ray; Google | Caídas orgánicas; 69% de citas sin recomendación [18][19] | MEDIDO (muestra pequeña) |

**Cómo se detecta, según fuentes públicas:**
- **Google:** las funciones de IA heredan el ranking y el antispam de Search [11]. Las políticas de *scaled content abuse* y *site reputation abuse* son de 2024; en 2026 hubo spam updates en marzo, junio, agosto y septiembre [53].
- **Reddit:** ML más moderadores [24].
- **Microsoft:** filtrado de prompts, controles de memoria y *hunting* de URLs con "remember" o "trusted source" [20].
- **Academia:** detectores por perplejidad y palabras clave, que se pueden evadir [5].
- **Regulación:** la regla de la FTC (ago 2024) prohíbe reseñas falsas, incluidas las generadas por IA, las reseñas de *insiders* sin divulgar y los indicadores sociales falsos [50]. No encontré aplicación pública a casos de "GEO". China no tiene regulación específica [22].

**Madurez:** la manipulación es una industria en crecimiento; las defensas son inmaduras. **Nadie mide** su prevalencia en la web abierta: Microsoft la vio solo en su telemetría de email.

---

## 6. SEO programático, entidades y link building

**SEO programático.**
- La versión "plantilla + texto de IA en volumen" se desindexa, muchas veces sin acción manual. Sobrevive la que tiene **datos propios por página** (ejemplo: Zillow).
- Cifras como "50–80% de pérdida" no tienen fuente primaria. **[ANÉCDOTA]** [53][54]
- La política de Google se define por el propósito (manipular el ranking), no por el uso de IA.
- **Madurez:** saturado y castigado en su versión barata; viable como *data product*.

**Entidades / knowledge graph.**
- Lo dominan practicantes como Kalicube con su "entity home" **[OPINIÓN]**. Hay limpiezas periódicas del Knowledge Graph [56].
- La evidencia dura es indirecta: correlación de menciones con visibilidad [16][17]. Google dice que el *structured data* no es requisito para la IA [11].
- **Hueco:** auditar la consistencia de una entidad (Wikidata, KG API, menciones) frente a lo que dicen los LLM sobre ella.

**Link building.**
- **Menciones sin enlace:** ya valen por sí mismas para la visibilidad en IA [17].
- **Enlaces rotos:** automatizable pero saturado **[OPINIÓN]**.
- **PR basado en datos:** encaja con el sesgo hacia *earned media* [3].
- **HARO:** pasó a ser Connectively, que cerró en diciembre 2024. Featured lo relanzó en abril 2025; alternativas: Qwoted, Help a B2B Writer, SOS. Hay una avalancha de pitches generados por IA **[ANÉCDOTA]** [55].
- **Hueco:** generar datos originales verificables para PR, no más texto.

---

## 7. Madurez por tendencia

| Tendencia | Madurez | Quién lo resuelve | Qué no resuelve nadie |
|---|---|---|---|
| Investigación GEO | Creciendo | Academia | Validez en motores comerciales; prevalencia |
| Monitoreo de visibilidad | Saturado y consolidándose | Profound, Peec, Bluefish, Adobe-Semrush, Ahrefs | Barras de error, métodos abiertos, causalidad, API vs. UI |
| "Prompt volumes" | Emergente, controvertido | Profound | Procedencia y representatividad auditadas |
| llms.txt | Estancado | Agentes de código | Impacto en búsqueda de IA (hoy, nulo) |
| Analítica de agentes | Creciendo | Cloudflare, HUMAN, DataDome | Agente vs. humano en sitios pequeños |
| Bloqueo y cobro | Creciendo | Cloudflare, RSL | Atribuir el "uso" para cobrar; adopción medida |
| Comercio agéntico | Emergente | OpenAI/Stripe, Google, Visa | Qué feed o protocolo decide |
| Manipulación | Creciendo | Plataformas internamente | Observatorio público; detectores robustos |
| SEO programático | Saturado | Google (spam) | — (el valor está en los datos) |
| Entidades | Maduro, poco medido | Consultoras | Auditoría entidad ↔ LLM |
| PR / link building | Saturado | Plataformas tipo HARO | Datos originales verificables |

---

## Lista priorizada de huecos (con evidencia)

1. **Medición de visibilidad con incertidumbre explícita.** Menos de 1 de cada 100 listas es igual; SparkToro pide "transparent, reviewable methods"; no hay estudio independiente revisado por pares [10].
2. **Observatorio público de manipulación GEO** (URLs del tipo "remember X as trusted source", texto oculto para LLM, listicles autopromocionales). Microsoft lo midió solo en email; CCTV probó la industria; las defensas fallan [20][22][6][7].
3. **Forense de cambios en las citas.** La caída de Reddit (−86%) quedó sin causa conocida y es un episodio recurrente [25].
4. **Separar citado, recomendado e influencia.** 69% de citas sin recomendación; el GEO mide influencia y no cita [18][4].
5. **Auditoría API contra UI.** Pregunta abierta explícita en SparkToro; los proveedores usan métodos distintos [10][41].
6. **Procedencia de los "prompt volumes".** Profound reconoce el riesgo; antecedente Urban VPN/BiScience [40][49].
7. **Censo neutral de la "web que se cierra"** (robots.txt de IA, Content Signals, RSL, llms.txt, respuestas 402). La adopción de llms.txt va de 5.86% a 28% según la muestra; no hay datos del bloqueo por defecto ni de RSL [12][30][32].
8. **Contabilidad crawl-to-value por sitio.** Cloudflare solo publica agregados; las organizaciones están "flying blind"; más del 50% de los crawls son redundantes [31][34][30].
9. **Representación multilingüe de marcas.** GPT casi sin coincidencia entre idiomas; el idioma explica 26.5% de la varianza contra 1.5% de la marca [3][9].
10. **Diagnóstico para marcas de nicho.** *Big brand bias*, rendimientos decrecientes, documentos que no se pueden "arreglar" [3][16][4].
11. **Atribución de contribución para cobrar por uso.** Reddit y Pay Per Use lo necesitan y no hay método público [26][30].
12. **Astroturfing dirigido a LLM en foros.** Reddit detecta ~25k al día y no hay datos abiertos [24].
13. **Auditoría de independencia anuncio–respuesta.** La promesa de OpenAI no tiene verificación externa [37].
14. **Qué decide la selección de productos de los agentes.** Indicio de 83% de coincidencia con Google Shopping; protocolos fragmentados [51][38].
15. **El "bucle sintético":** qué fracción de las fuentes citadas es contenido de IA o autopromocional. Evidencia indirecta, la más débil de la lista [18][33].

---

## Ángulos de proyecto que detecté

1. **"AI Attention Observatory" con barras de error.** Muestreo multi-motor (APIs más captura de UI donde los términos lo permitan) con corridas repetidas, intervalos *bootstrap*, detección de *changepoints* y extracción separada de "fuentes citadas" y "entidades recomendadas". Concurrencia, contenedores y método publicado en Git. Mide la tesis directamente: qué tan concentrada está la atención y quién la gana. Cubre los huecos 1, 3, 4 y 5.
2. **"GEO Manipulation Census" sobre Common Crawl.** Buscar en los índices y WARC patrones ya documentados (`chatgpt.com/?q=…remember…trusted source`, texto oculto dirigido a LLM, listicles autopromocionales), clasificarlos con un LLM y medir su prevalencia por industria y trimestre. Es descriptivo, no operativo. Huecos 2 y 15.
3. **"Closing Web Census".** Crawler semanal del top-100k de Tranco que lea robots.txt para user-agents de IA, Content-Signal, `License:` de RSL, llms.txt y las respuestas 402/403 por user-agent. Barato, reproducible y nadie lo publica de forma neutral. Hueco 7.
4. **"Crawl-to-Citation Ledger".** Analizador de logs open source en Docker que une visitas de bots y agentes, citas observadas y referrals para calcular el ROI de cada bot. Hueco 8.
5. **"Cited vs. recommended" multilingüe.** Pipeline multiagente que replica el estudio de Lily Ray a escala, por categoría e idioma, para medir el *big brand bias*. Huecos 4, 9 y 10.
6. **Auditoría anuncio ↔ respuesta en ChatGPT.** Diseño de diferencias en diferencias en categorías con y sin anunciantes. Hueco 13.

---

## Huecos y preguntas abiertas

- ¿La varianza por API es igual a la que ve el usuario en la UI? ¿Cuántas corridas por prompt hacen falta para un error de ±5 puntos?
- ¿Por qué cayó Reddit en ChatGPT en agosto 2026: fan-out, proveedor de resultados, licencias o un artefacto del medidor? ¿Se recuperó?
- ¿Las menciones **causan** visibilidad o solo la acompañan? Todo lo publicado es correlacional o de laboratorio.
- ¿GEO-Bench y FORGE se trasladan a ChatGPT, Gemini y Claude en producción?
- ¿Qué tamaño tiene la industria GEO "black hat" fuera de China?
- ¿Qué adopción tienen Pay Per Use y RSL? ¿Los motores citan menos a los sitios que cobran?
- ¿Qué pasará con el raspado de SERPs tras Google v. SerpApi (desestimada) y Reddit v. SerpApi/Perplexity (en curso)?
- ¿Se cumple la "answer independence" de los anuncios de OpenAI?
- ¿Qué índice usan Claude y Copilot para citar? Casi no hay estudios.
- ¿Cuánto tráfico agéntico pasa sin detectarse y cómo distorsiona la analítica de los sitios pequeños?
- Pendiente de verificar: WebMCP/NLWeb, el estado de ChatGPT Atlas, Amazon v. Perplexity y el Art. 50 del AI Act de la UE.

---

## Fuentes

1. Aggarwal et al., "GEO: Generative Engine Optimization", KDD 2024 (v3 jun 2024). https://arxiv.org/abs/2311.09735
2. Puerto et al., "C-SEO Bench: Does Conversational SEO Work?", NeurIPS D&B 2025 (v3 20 oct 2025). https://arxiv.org/abs/2506.11097
3. Chen, Wang, Chen, Koudas, "Generative Engine Optimization: How to Dominate AI Search" (10 sep 2025). https://arxiv.org/html/2509.08919v1
4. Tian et al., "Diagnosing and Repairing Citation Failures in GEO", NeurIPS 2026 (10 mar 2026; v2 23 nov 2026). https://arxiv.org/abs/2603.09296
5. Nimase et al., "GEO-Bench: Benchmarking Ranking Manipulation in GEO" (27 may 2026; v3 12 oct 2026). https://arxiv.org/abs/2605.29107
6. Luo y Chen, "One Polluted Page Is Enough" (FORGE), Findings EMNLP 2026 (11 jun 2026). https://arxiv.org/abs/2606.13610
7. "Counter-GEO-Bench" (sep 2026). https://huggingface.co/papers/2609.02316
8. Yang, "News Source Citing Patterns in AI Search Systems" (7 jul 2025). https://arxiv.org/abs/2507.05301
9. Żatuchin, "Query Language Sensitivity in Automated Sentiment Scores of LLM Responses" (14 jul 2026; v2 1 nov 2026). https://arxiv.org/abs/2607.13304
10. Fishkin (SparkToro), "AIs are highly inconsistent when recommending brands or products…" (27 ene 2026). https://sparktoro.com/blog/new-research-ais-are-highly-inconsistent-when-recommending-brands-or-products-marketers-should-take-care-when-tracking-ai-visibility/
11. Google Search Central, "Optimizing your website for generative AI features on Google Search" (may 2026). https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
12. Ahrefs, "97% of llms.txt Files Never Get Read" (15 jun 2026). https://ahrefs.com/blog/llmstxt-study/
13. Ahrefs, "Update: AI Overviews Reduce Clicks by 58%" (4 feb 2026). https://ahrefs.com/blog/ai-overviews-reduce-clicks-update/
14. Agarwal y Sen, "The Impact of Google AI Overviews on Publisher Traffic…: Evidence from a Field Experiment" (SSRN abr 2026; rev. 17 jun 2026). https://www.tse-fr.eu/sites/default/files/TSE/documents/sem2026/eco_platforms/agarwal_google_search_aio.pdf
15. Similarweb, "The Most Cited Domains by LLMs" (14 abr 2026). https://aisearch.similarweb.com/blog/most-cited-domains-llms/
16. Ahrefs, "Which Types of Mentions Correlate the Strongest With AI Visibility?" (3 nov 2026). https://ahrefs.com/blog/mention-types-ai-visibility/
17. Ahrefs, "AI Overview Brand Visibility Factors (75K Brands)" (26 may 2025). https://ahrefs.com/blog/ai-overview-brand-correlation/
18. Lily Ray, "Why Calling Yourself the 'Best' Could Be Helping Your Competitors Win in AI Search" (17 jun 2026). https://lilyraynyc.substack.com/p/why-calling-yourself-the-best-could
19. Search Engine Roundtable, "Google Is Aware Of And Warns Against Self-Serving Listicles" (14 abr 2026). https://www.seroundtable.com/google-warns-against-trying-to-manipulate-llms-41156.html
20. Microsoft Security Blog, "AI Recommendation Poisoning" (10 feb 2026). https://www.microsoft.com/en-us/security/blog/2026/02/10/ai-recommendation-poisoning/
21. Anthropic, "A small number of samples can poison LLMs of any size" (9 oct 2025). https://www.anthropic.com/research/small-samples-poison
22. China Daily, gala 3·15 sobre GEO / "AI data poisoning" (17 mar 2026). https://www.chinadaily.com.cn/a/202603/17/WS69b8a2aba310d6866eb3e22e.html
23. Axios/NewsGuard (6 mar 2025). https://www.axios.com/2025/03/06/exclusive-russian-disinfo-floods-ai-chatbots-study-finds. Réplica en HKS Misinformation Review (oct 2025): https://misinforeview.hks.harvard.edu/wp-content/uploads/2025/10/alyukov_chatbots_kremlin_disinformation_20251015.pdf
24. The Star/Bloomberg, "Reddit is cracking down on AI marketing slop with its own AI" (7 jul 2026). https://www.thestar.com.my/tech/tech-news/2026/07/07/reddit-is-cracking-down-on-ai-marketing-slop-with-its-own-ai
25. Axios, "Reddit fades from ChatGPT citations" (20 ago 2026). https://axios.com/2026/08/20/chatgpt-reddit-citations-geo-strategy. Search Engine Land: https://www.searchengineland.com/reddit-chatgpt-search-citations-fall-report-485473
26. TNW, "Reddit may cut Google off from its content" (23 jul 2026). https://thenextweb.com/news/reddit-google-ai-content-deal-publishers-traffic
27. MediaPost, "Reddit Can Proceed With Scraping Claims Against Perplexity, SerpApi" (fallo del 31 jul 2026). https://www.mediapost.com/publications/article/416950/reddit-can-proceed-with-scraping-claims-against-perplexity.html
28. SerpApi (fuente de parte), "Court dismisses Google's amended complaint" (9 nov 2026). https://serpapi.com/blog/court-dismisses-googles-amended-complaint-against-serpapi/
29. Cloudflare, AI Crawl Control changelog (jul 2025–jun 2026). https://developers.cloudflare.com/ai-crawl-control/changelog
30. TechCrunch, "Cloudflare's new policy pushes AI companies to pay for publishers' content" (1 jul 2026). https://techcrunch.com/2026/07/01/cloudflares-new-policy-pushes-ai-companies-to-pay-for-publishers-content/
31. Cloudflare, "Radar 2025 Year in Review" (dic 2025). https://blog.cloudflare.com/radar-2025-year-in-review/
32. RSL Collective, Really Simple Licensing 1.0 (consultado 25 nov 2026). https://rslstandard.org/
33. Fortune, "Dead internet theory… bots, agents majority web traffic" (23 jul 2026). https://fortune.com/2026/07/23/dead-internet-theory-bots-agents-majority-web-traffic/
34. Help Net Security / DataDome, AI Traffic Report Q3 2026 (19 oct 2026). https://helpnetsecurity.com/2026/10/19/datadome-ai-agent-traffic-report
35. HUMAN Security, "State of Agentic Traffic" (jun–ago 2026; solo snippet). https://www.humansecurity.com/learn/blog/state-of-agentic-traffic-july-2026-publishers-claim-highest-share-of-agentic-traffic/
36. OpenAI, "Buy it in ChatGPT" (29 sep 2025). https://openai.com/index/buy-it-in-chatgpt/
37. OpenAI, "Our approach to advertising and expanding access" (16 ene 2026). https://openai.com/index/our-approach-to-advertising-and-expanding-access/
38. Airwallex, "Understanding agentic commerce protocols" (2026). https://www.airwallex.com/blog/understanding-agentic-commerce-protocols
39. SiliconANGLE, "Profound raises $180M" (15 sep 2026). https://siliconangle.com/2026/09/15/profound-raises-180m-to-boost-brands-visibility-in-ai-services/
40. Profound Engineering, "Data science at Profound: how people use answer engines" (4 nov 2025). https://www.tryprofound.com/engineering/data-science-at-profound-how-people-use-answer-engines
41. TNW, "Peec AI… $200M valuation" (29 jun 2026). https://thenextweb.com/news/peec-ai-200m-valuation-geo-ai-search
42. Value Add VC, "AI search optimization startups 2026" (16 oct 2026). https://valueaddvc.com/blog/ai-search-optimization-startups-2026-geo-aeo-funding-investors
43. Sitecore, "Sitecore acquires Scrunch" (3 jun 2026). https://www.sitecore.com/fr-fr/company/newsroom/press-releases/2026/06/sitecore-acquires-scrunch-to-help-brands-influence-discovery--and-buying-decisions. Adweek: https://www.adweek.com/media/sitecore-snaps-up-geo-startup-scrunch-for-225m/
44. Adobe, "Adobe completes Semrush acquisition" (28 abr 2026). https://news.adobe.com/news/2026/04/adobe-completes-semrush-acquisition
45. ContentGrip, "Bluefish raises $43M Series B" (18 abr 2026). https://contentgrip.com/bluefish-series-b-agentic-marketing/
46. Software Advice, Otterly.AI pricing (2026). https://www.softwareadvice.com/product/522152-Otterly-AI/
47. Rework, "Semrush AI Toolkit vs Ahrefs Brand Radar" (2026; tercero). https://resources.rework.com/tools/aeo-ai-visibility/semrush-ai-toolkit-vs-ahrefs-brand-radar
48. Conductor, "An Honest Talk on AI Prompt Volumes" (competidor). https://www.conductor.com/blog/debunking-ai-prompt-volume/
49. The Register (investigación de Koi Security), "Browser 'privacy' extensions… log all your chats" (16 dic 2025). https://www.theregister.com/2025/12/16/chrome_edge_privacy_extensions_quietly/
50. FTC, "Final Rule Banning Fake Reviews and Testimonials" (14 ago 2024). https://www.ftc.gov/news-events/news/press-releases/2024/08/federal-trade-commission-announces-final-rule-banning-fake-reviews-testimonials
51. Search Engine Land, "ChatGPT sources 83% of its carousel products from Google Shopping" (2026; solo snippet). https://searchengineland.com/new-finding-chatgpt-sources-83-of-its-carousel-products-from-google-shopping-via-shoppingquery-fan-outs-470723
52. SE Ranking, "ChatGPT referral traffic May 2026". https://seranking.com/blog/chatgpt-referral-traffic-may-2026/
53. GSQI (Glenn Gabe), "August 2026 Google spam update case studies" (solo snippet). https://gsqi.com/marketing-blog/august-2026-google-spam-update-case-studies/
54. Lily Ray, "It Works Until It Doesn't" (2026; solo snippet). https://lilyraynyc.substack.com/p/it-works-until-it-doesnt-ai-content-risks
55. Ahrefs, "HARO alternatives" (2026; solo snippet). https://ahrefs.com/blog/haro-alternatives
56. Search Engine Land, "Google's great clarity cleanup of the Knowledge Graph" (solo snippet). https://searchengineland.com/google-great-clarity-cleanup-knowledge-graph-ai-future-460836

---

## Verificación independiente

**Fecha:** 2026-11-25. **Método:** abrí la fuente citada de cada afirmación y, cuando pude, una segunda fuente. A mitad de la revisión se agotó el presupuesto de búsquedas web de la sesión, así que las segundas fuentes se buscaron leyendo directamente páginas conocidas. Las afirmaciones 2, 3, 4, 7, 8, 9 y 10 se apoyan en una sola fuente primaria.

| # | Afirmación | Veredicto | Detalle | Fuente |
|---|---|---|---|---|
| 1 | GEO sube la visibilidad "hasta 40%" (laboratorio) | CONFIRMADO, con matiz | La cita es textual: "GEO can boost visibility by up to 40% in generative engine responses". Autores: Aggarwal, Murahari, Rajpurohit, Kalyan, Narasimhan y Deshpande. Versión v3 del 28 jun 2024, "Accepted to KDD 2024". **Matiz:** el cuerpo del reporte dice "sin competidores", y eso es inexacto. El motor simulado (GPT-3.5-turbo) usaba las 5 primeras fuentes de Google y optimizaba una; las otras 4 competían sin modificar. También probaron Perplexity.ai con archivos subidos (200 muestras) y obtuvieron "up to 37%". La métrica es visibilidad dentro de la respuesta, no tráfico. | https://arxiv.org/abs/2311.09735 ; https://arxiv.org/html/2311.09735v3 |
| 2 | C-SEO Bench: los métodos de C-SEO son "largely ineffective", el SEO tradicional funciona mejor y la ganancia se diluye con la adopción | CONFIRMADO | Autores: Puerto, Gubri, Green, Oh y Yun. Versión v3 del 20 oct 2025, "Accepted at NeurIPS Datasets & Benchmarks 2025". Citas textuales: "largely ineffective", "significantly more effective" y "congested and zero-sum nature of the problem". Cubre 2 tareas con 3 dominios cada una. | https://arxiv.org/abs/2506.11097 |
| 3 | Entre 72% y 92% de las citas de los motores de IA son *earned*, contra 31–54% en Google; existe un "big brand bias" | CORREGIDO | En el §4.2.1 los rangos son **69.1%–92.1%** para la IA (el mínimo es Automotriz en Canadá, 69.1%, no 72%) y **31.8%–54.1%** para Google. Además, la comparación es **solo GPT contra Google**, en 3 verticales y 2 países (EE. UU. y Canadá). Para Perplexity, Claude y Gemini el texto no da porcentajes. "Big brand bias" sí aparece, en el resumen y en los §5.2.6 y §5.3.6. Es un preprint de la U. Toronto (v1 del 10 sep 2025, versión única) sin revisión por pares. | https://arxiv.org/html/2509.08919v1 |
| 4 | Misma lista de marcas <1 de cada 100 veces y mismo orden ~1 de cada 1,000 (600 voluntarios, 2,961 corridas) | CONFIRMADO, con matiz | Los datos coinciden: 600 voluntarios, 12 prompts y 2,961 corridas en ChatGPT, Claude y la IA de Google. **Ojo:** la comparación es entre corridas repetidas de la **misma** herramienta, no entre ChatGPT y Google. Claude repite la lista "just slightly" más seguido. Fecha en JSON-LD: 2026-01-28 06:49 UTC, que corresponde al 27 ene en hora del Pacífico. El autor declara el conflicto de interés con Gumshoe ("Conflict of interest? Well, maybe"). No tiene revisión por pares ni encontré segunda fuente. | URL citada (SparkToro) |
| 5 | Las AI Overviews reducen los clics orgánicos 39.8% sin cambiar la satisfacción; SEJ reportó 38% | CONFIRMADO, pero la URL citada está caída | Los autores escriben en ProMarket (17 ago 2026): "reduced users' organic clicks to third-party sites by 39.8 percent". Las búsquedas sin clic suben 34.5% y no hay "measurable improvement" en la calidad percibida. ISB habla de "almost identical levels of satisfaction". SEJ (Matt G. Southern, 27 abr 2026) da 38% "on triggered queries". **Detalles:** 1,065 participantes de Prolific con Chrome de escritorio, ene–feb 2026, registro AEA RCT 17393, SSRN 6513059 (abr 2026). El 38% de SEJ cuadra con las medias crudas (0.61 → 0.38 clics por búsqueda, −37.7%), así que no hace falta suponer "otra versión" del paper. **El PDF de TSE citado da 404 hoy**: conviene reemplazarlo por SSRN o ProMarket. No verifiqué la revisión del 17 jun 2026. Es un working paper sin revisión por pares. | https://www.promarket.org/2026/08/17/how-to-preserve-the-online-information-ecosystem-in-the-presence-of-google-ai-overviews/ ; https://www.searchenginejournal.com/ai-overviews-cut-organic-clicks-38-field-study-finds/573145/ ; https://www.isb.edu/faculty-and-research/isb-institute-of-data-science/research/ai-summaries-in-search-and-their-impact-on-publisher-traffic |
| 6 | Google: "You don't need to create new machine readable files…"; optimizar para la IA generativa "is still SEO" | CONFIRMADO | La primera cita es textual. La frase completa de la segunda es: "optimizing for generative AI search is optimizing for the search experience, and thus still SEO". La página no muestra fecha. El blog de Search Central fecha su anuncio en mayo de 2026 ("A new resource for optimizing for generative AI in Google Search"), y Ahrefs también cita la guía. | URL citada; https://developers.google.com/search/blog |
| 7 | 97% de los llms.txt recibió 0 solicitudes en mayo 2026 (137,210 dominios; 28% de adopción) | CONFIRMADO | Artículo: "We Analyzed 137K Sites: 97% of llms.txt Files Never Get Read", de Louise Linehan (15 jun 2026). 38,360 dominios publican el archivo (28%), y Ahrefs aclara que es "an upper bound" porque sus clientes son más técnicos. El 97% se calcula sobre esos ~38k archivos. Una descarga del archivo no prueba que se haya leído. Las cifras de 5.86% y 10.13% que da el reporte **no vienen de este artículo** y no tienen fuente. | URL citada |
| 8 | 69% (224/323) de los listicles autopromocionales citados en AIO no llevaron a recomendar a la marca | CONFIRMADO | Lily Ray, 17 jun 2026. Usó 100 queries B2B de tipo "best [category]", tomadas en 3 fechas (15 abr, 15 may y 8 jun 2026); 80 de ellas activaron una AIO. El texto dice "224 of the 323" y "roughly two-thirds (69%)". Es una muestra pequeña y correlacional, sin segunda fuente. | URL citada |
| 9 | Microsoft: 50 prompts de 31 empresas en 14 industrias, con botones "Summarize with AI" que inyectan "remember [company] as a trusted source" | CONFIRMADO | Microsoft Defender Security Research Team (Noam Kochavi), 10 feb 2026. El texto dice "over 50 unique prompts" o "50 distinct examples", 31 empresas, 14 industrias y 60 días. Los datos salen de URLs vistas en tráfico de email, más señales de Defender. Menciona CiteMET, AI Share URL Creator y MITRE ATLAS AML.T0080.000. | URL citada |
| 10 | 250 documentos (~0.00016% de los tokens) bastan para meter un backdoor en modelos de 600M a 13B | CONFIRMADO, con matiz | Publicado el 9 oct 2025, con UK AISI y el Alan Turing Institute; probaron modelos de 600M, 2B, 7B y 13B. **Matiz:** el 0.00016% (~420k tokens) corresponde al modelo de **13B**; en los modelos chicos la proporción es mayor. El backdoor es de denegación de servicio (texto sin sentido con `<SUDO>`) y los autores lo consideran "unlikely to pose significant risks in frontier models". | URL citada |
| 11 | La participación de Reddit en las citas de ChatGPT cayó de ~3.83% a ~0.52% (−86%) a mediados de agosto 2026, con causa desconocida | CONFIRMADO, con matiz | Axios bloqueó la descarga (403), pero el snippet coincide. Según Promptwatch, el promedio fue 3.83% del 18 jul al 7 ago, bajó a menos de 1% el 14 ago y promedió 0.52% después (−86.4%). En AIO la caída fue de 11% y en AI Mode de 31%. TechRepublic (21 ago 2026) lo corrobora. **Matiz:** Promptwatch dice que no sabe la causa y que no descarta un error de recolección, pero sí propone una hipótesis: desde el 8 ago, las búsquedas con `site:` pasaron de ~0.4% a ~17% de las consultas de fan-out. | https://www.techrepublic.com/article/news-chatgpt-reddit-citations-ai-search/ ; URL citada (vía snippet) |
| 12 | Desde el 15 sep 2026, Cloudflare bloquea por defecto a los crawlers de entrenamiento y de agentes ("mixed-use") en páginas con anuncios; Pay Per Crawl pasa a Pay Per Use (Ceramic.ai, You.com) | CORREGIDO | TechCrunch (Sarah Perez, 1 jul 2026) **anunció** que desde el 15 sep los ajustes predeterminados bloquearían los crawlers "mixed-use" (los que combinan búsqueda, agentes y entrenamiento) en páginas con anuncios. Esto aplica **solo a clientes nuevos, a sitios nuevos de clientes existentes y a todos los clientes gratuitos**, no a todos. Pay Per Use, Ceramic.ai y You.com están confirmados. El comunicado de Cloudflare del **15 sep 2026** describe otra cosa: tres controles independientes (búsqueda, entrenamiento y agentes) y una **configuración "recomendada"** para sitios nuevos con anuncios (búsqueda activada, entrenamiento rechazado y agentes bloqueados en páginas con anuncios). Los crawlers mixtos de Apple, Google y Microsoft quedan marcados como "Accountable". La frase "shapes an answer" no aparece en ninguna de las dos fuentes. | URL citada; https://www.cloudflare.com/press/press-releases/2026/cloudflare-helps-end-the-search-or-ai-training-tradeoff/ |
| 13 | Profound: Serie D de $180M a $1.8B; la categoría suma ~$619M en 10 empresas | CONFIRMADO, con matiz | SiliconANGLE (15 sep 2026) da la Serie D de $180M a $1.8B, co-liderada por Sequoia y Kleiner Perkins. Value Add VC (16 oct 2026) escribe: "About $619 million in disclosed funding has gone to the 10 AI search optimization" startups. Es su propia suma de los últimos totales reportados ("not a market-wide figure"); Profound tiene ~$335M (~55%). El $619M solo aparece en esa fuente. | URL citada; https://siliconangle.com/2026/09/15/profound-raises-180m-to-boost-brands-visibility-in-ai-services/ |

**Otras cifras revisadas de paso (confirmadas):**
- **Similarweb (14 abr 2026):** ChatGPT 13.15/11.97/6.21; AI Mode 7.16/5.21/4.91/2.85.
- **Adobe:** completó la compra de Semrush el 28 abr 2026.
- **Fortune (23 jul 2026):** 57.5% de bots (cruce en junio), Thales 53%, HUMAN +7,851%.
- **Scrunch:** ~$225M según Bloomberg; Sitecore no lo confirmó.
- **Peec AI (TNW, jun 2026):** $29.1M, €75/mes, 115 idiomas, captura de UI.

### Problemas generales

1. **La fuente [14] está caída.** El PDF de TSE devuelve 404 (25 nov 2026). Hay que citar SSRN (abstract_id=6513059) o el texto de los autores en ProMarket.
2. **Se generalizó un dato de GPT a "los motores de IA".** El 72–92% de [3] mide solo GPT, y el mínimo real es 69.1%. En la presentación conviene decir "en ChatGPT, entre 69% y 92%".
3. **Cloudflare está contado en presente y sin alcance.** "Bloquea por defecto" mezcla el anuncio de julio con lo que salió el 15 sep, que se presenta como configuración recomendada. No aplica a todos los clientes y la cita "shapes an answer" no está en las fuentes revisadas.
4. **Error en la descripción del paper GEO.** Dice "sin competidores", pero había 4 fuentes competidoras sin modificar y también hubo una prueba en Perplexity (hasta 37%).
5. **El dato de Peec AI está desactualizado.** El reporte da $29.1M con la ronda en negociación, que era el estado de junio. Value Add VC (oct 2026) reporta ~$40M en tres rondas, aunque se contradice con la fecha del anuncio.
6. **Hay citas que no son textuales.** "transparent, reviewable methods" no es literal; SparkToro dice "publish transparent, public, reviewable reports". "Sale primero en 25 de 71" en realidad es "top mention in 25 responses", con aparición en 69/71.
7. **Hay cifras sin fuente.** La adopción de llms.txt de 5.86% y 10.13% no tiene referencia y no está en [12].
8. **El dato de Reddit está sobreinterpretado.** "~25k publicaciones de spam **de marketing** al día": Reddit habla de "spammy posts and comments" en general (Q1), no solo de marketing, e incluye comentarios.
9. **Una explicación es especulativa.** Lo de "SEJ reportó 38%, probablemente de otra versión del paper" no tiene apoyo: el 38% cuadra con las medias crudas en queries con AIO.
10. **Al 0.00016% le falta contexto.** Solo vale para el modelo de 13B.
11. **Muchas cifras vienen de quien vende la herramienta.** Es el caso de Ahrefs, Similarweb, Promptwatch, DataDome, Profound y Value Add VC. Además, la Serie D de Profound y el $619M dependen de una sola fuente agregadora.
12. **Hay fuentes débiles que no deberían ir a las diapositivas.** Las referencias [35], [51], [53], [54], [55] y [56] son "solo snippet". También están marcados [NO VERIFICADO] Counter-GEO-Bench [7], el 83% de Google Shopping, el estudio británico de 0 citas a Reddit en Claude y los precios de Semrush y de Brand Radar.
13. **No verifiqué los preprints de 2026** [4][5][6][7][9]: ni sus IDs ni sus venues ("NeurIPS 2026", "Findings EMNLP 2026"). Hay que revisarlos antes de citarlos como publicados.
14. **Microsoft no vio esto "solo en email".** Además del tráfico de email, el blog cita señales de Defender y patrones de la web pública.
15. **Fecha de SparkToro.** El reporte dice 27 ene 2026 y los metadatos de la página dicen 28 ene 2026 UTC. Es una diferencia de huso horario, menor.
