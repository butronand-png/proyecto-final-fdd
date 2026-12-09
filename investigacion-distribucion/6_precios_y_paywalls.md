# 6. Precios, muros de pago y ofertas

Investigación hecha el 2026-12-04. Solo se usaron páginas públicas, búsquedas web y el índice de archive.org. No se creó ninguna cuenta, no se escribió ningún correo ni dato personal y no se envió ningún formulario. Tampoco se usaron herramientas pagadas (treg, DataForSEO, Serper).

**Cómo leer las citas.** "Visto 2026-12-04" quiere decir que abrí la página ese día y que no trae fecha propia; es lo normal en las páginas de precios. Si la página tiene fecha, va esa fecha. Las cifras que no vienen de la página del proveedor se marcan como **segunda mano**.

**Qué no se repite aquí.** Los archivos `1_competidores_gtm.md`, `2_compradores.md`, `4_canal_agencias.md` y la sección 3 de `00_sintesis.md` ya cubren la historia de precios de Profound y Peec, las bandas de precio de las agencias, los datos de First Page Sage sobre agencias, los programas de socios y los gigs de Fiverr. Este reporte los amplía o los corrige.

**Límite importante.** El 2026-12-04 el servicio de reproducción de archive.org estaba "Temporarily Offline" en todos los intentos. El índice (CDX) sí respondió, así que sé **qué capturas existen** (por ejemplo, 19 capturas mensuales de `peec.ai/pricing` entre 2025-04 y 2026-12), pero no pude abrir ninguna. La historia de precios de 2025–2026 sale de rastreadores de precios (PricingSaaS, UsagePricing) y queda marcada como segunda mano.

---

## Resumen en 10 puntos

1. **Una auditoría única de 499 USD ya existió en este nicho y desapareció.** Metricus vendía un "Snapshot" de 499 USD, entregado en 24 horas, con reembolso si el reporte no servía y listo para marca blanca de agencias (**segunda mano**: lo muestra el índice del buscador). Hoy su sitio dice: "There is no paid plan and no card to enter, because nothing is sold on Metricus" ([metricusapp.com/llms-full.txt](https://metricusapp.com/llms-full.txt), visto 2026-12-04). Además, `/pricing/` redirige a la página de inicio. Es la evidencia más directa en contra del plan.
2. **El vendedor más parecido a nosotros arma una escalera de precios y cobra en línea.** Avante Visibility tiene una puntuación gratis, después Check (500 USD), Audit (1,500 USD) y Full GEO Audit (5,000 USD, incluye volver a medir a los 90 días). Cobra con Stripe, abona lo pagado si el cliente sube de nivel dentro de 30 días y no ofrece garantía ([avantevisibility.com/geo-audit](https://avantevisibility.com/geo-audit), visto 2026-12-04).
3. **Citant cobra 440 USD por su auditoría y no la reembolsa**, pero sí ofrece reembolso total en su piloto de 7,875 USD si no llega a una meta medible ([citant.ai/pricing](https://citant.ai/pricing/), visto 2026-12-04). Las agencias grandes (WebFX, Position Digital, Xpand) no publican el precio y piden llenar un formulario.
4. **Hoy un primer vistazo gratis es lo normal en el mercado.** Lo dan HubSpot, Ahrefs (top 5 de dominios citados, sin registro), Semrush (3 consultas al día sin cuenta), Exploding Topics ("150 live queries", sin registro), Frase, Profound (reporte por correo), Scrunch, AthenaHQ (plan gratis con 300 créditos) y Metricus. Ninguno publica sus cifras de conversión.
5. **Lo que dan gratis es justo la capa que nosotros vendemos como entrada:** qué dominios se citan. El AI Visibility Checker de Ahrefs muestra gratis los "Top 5 cited domains" y los "Top 5 cited pages" ([ahrefs.com/free-ai-visibility](https://ahrefs.com/free-ai-visibility), visto 2026-12-04). Nadie da gratis la respuesta causal, y ahí es donde tiene sentido poner nuestro muro de pago.
6. **Correcciones a lo que ya sabíamos.** Otterly me mostró sus precios en **euros** (€29/189/489). AthenaHQ cobra **245 USD** al mes en pago anual (17 % de descuento). Ahrefs Brand Radar cuesta **699 USD** al mes con todas las plataformas. HubSpot AEO deja rastrear 25 prompts gratis sin tarjeta. La FAQ de Profound habla de planes de "$399 and $499" ya retirados. Semrush reorganizó sus planes en "SEO + AI Search" a 199, 299 y 549 USD al mes.
7. **Casi ningún competidor le vende Claude barato a un comprador de autoservicio.** En Peec, Claude solo está en Enterprise. En Scrunch es un complemento de Enterprise. Otterly cobra cada respuesta de Claude a 3 créditos (el triple que las demás). HubSpot y el grader gratis no lo incluyen. Ahrefs y AthenaHQ (desde Starter) sí lo cubren. Hay dos lecturas: tenemos un hueco, o nadie pide Claude.
8. **La conversión con números (ChartMogul, 2026-02-04, n=200, autodeclarado):** una prueba gratis con tarjeta convierte 25–35 % (y 50–60 % en el cuartil alto), contra 4–6 % sin tarjeta y 3–5 % en freemium. Por cada 1,000 visitas salen 10.5 clientes con prueba con tarjeta, 5 con freemium y 3.6 con prueba sin tarjeta. Ninguna fuente mide la conversión de demos ni de auditorías únicas.
9. **Sobre garantías, anclas y señuelos no hay evidencia B2B rigurosa.** Las cifras de "+18 %" por poner un plan caro como ancla vienen de blogs de proveedores sin método publicado. En la academia, el efecto señuelo no se replicó con estímulos realistas (Frederick, Lee y Baskin, *JMR* 2014).
10. **Qué recomendamos (sección 7):** mostrar gratis la lista de dominios más recuperados para 1 consulta, y bloquear el "¿cuáles mueven tu recomendación?". Una prueba causal de 1 consulta a 149 USD que se abona a la auditoría completa. La auditoría a 499 USD como "precio de fundador" para los primeros 10, con el precio de lista de 990 visible. Una garantía de "al menos un hallazgo accionable o te devolvemos el dinero" (cuesta ~60 USD por reembolso). Para agencias: auditorías para prospectos a precio de costo, porque Peec ya se las da gratis.

---

## 1. Páginas de precios de los competidores (vistas el 2026-12-04)

### 1.1 Tabla comparativa

| Proveedor | Niveles y precio | Límites principales | Motores | Usuarios y frecuencia | Descuento anual | Prueba, freemium o demo | Fuente |
|---|---|---|---|---|---|---|---|
| **Peec AI** (marcas) | Starter 95 USD/mes · Pro 245 · Advanced 495 · Enterprise a medida (solo anual) | 50 / 150 / 350 prompts; 4,500 / 13,500 / 31,500 respuestas al mes; 1 / 3 / 3 países; 1 / 2 / 5 proyectos | "Choose 3 models" (ChatGPT, Perplexity, AI Overview, AI Mode, Gemini, Naver, ERNIE, Bing AI Mode, Meta AI). **Los modelos por API, Claude incluido, solo en Enterprise.** Modelo extra: 30 / 70 / 140 USD/mes | Usuarios ilimitados; actualización diaria | 15 % ("We offer a 15% discount for customers who choose annual billing") | "Start free trial" sin duración publicada | [peec.ai/pricing](https://peec.ai/pricing) |
| **Peec AI** (agencias) | Essential 245 (205 anual) · Growth 495 (420) · Scale 795 (675) · Comprehensive a medida | 10,000 / 25,000 / 65,000 créditos; 3 / 10 / 25 clientes; **pitch projects** 3 / 5 / 7 (25 / 50 / 75 prompts, duran 7 días) | 9 motores base; Scale suma 18 modelos por API | Asientos ilimitados para el equipo y el cliente | ~15 % | Prueba sin duración publicada | [peec.ai/pricing-agencies](https://peec.ai/pricing-agencies) |
| **Otterly.AI** | Lite **€29** · Standard €189 · Premium €489 · Enterprise a medida | 16 / 120 / 403 prompts (2,000 / 15,000 / 50,000 créditos); créditos extra €65 / €99 | "4 of 7 AI engines" en la tabla, pero "Every plan can track every engine" en otra sección (se contradice). **Claude cuesta 3 créditos por respuesta; los demás, 1** | Usuarios ilimitados; diaria (semanal solo en Premium) | 15 % ("Save €52 / €340 / €880") | "Start Free Trial" sin duración publicada | [otterly.ai/pricing](https://otterly.ai/pricing) |
| **Evertune** | Starter 60 USD/mes · Pro 800 USD/mes (pago anual) · Enterprise a medida | 5,000 / 100,000 créditos de prompt al mes | Hasta 5 modelos (Starter) y 11 (Pro) | Diaria | Pro solo anual | Prueba de 7 días solo para el agente de anuncios; Pro y Enterprise van por "Contact sales" | [evertune.ai/pricing](https://www.evertune.ai/pricing) |
| **AthenaHQ** | Essential gratis · Starter 295 USD/mes · Enterprise a medida | Essential: 300 créditos (25 USD de crédito). Starter: 3,600 créditos al mes ("1 credit = 1 AI response"), prompts ilimitados, 1 mes de arrastre de créditos | Essential: 5 motores. Starter: 11, **Claude incluido** | Usuarios ilimitados; frecuencia no publicada | 17 % ("Annual (17% off)") | **Freemium** (Essential sin tarjeta) | [athenahq.ai/plans](https://www.athenahq.ai/plans) |
| **Scrunch** | Core 250 USD/mes · Enterprise a medida | 15,000 respuestas al mes; 5 competidores; 10 citation targets | 8 motores; **sin Claude en Core**; Claude es complemento de Enterprise | 5 asientos en Core; diaria | No publicado | Prueba de 7 días en Core; Enterprise con demo | [scrunch.com/pricing](https://scrunch.com/pricing) |
| **Profound** | Solo Enterprise "Custom" | Hasta 10 motores; frecuencia diaria; asientos ilimitados | — | — | — | Solo "Get a Demo" | [tryprofound.com/pricing](https://www.tryprofound.com/pricing) |
| **HubSpot AEO** | 50 USD/mes (45 en pago anual); cada marca extra es otra instancia | 25 prompts, ampliables | ChatGPT, Gemini, Perplexity | Puntuación diaria | 10 % | "You can track 25 prompts across the three engines for free", "No credit card required"; sin plazo publicado. También viene incluido en Marketing Hub Pro y Enterprise | [hubspot.com/products/aeo](https://www.hubspot.com/products/aeo) |
| **Semrush AI Visibility Toolkit** | 99 USD/mes por usuario y por dominio | 25 prompts rastreados; +50 prompts por 60 USD; dominio extra 99 USD | ChatGPT, AI Mode y otros | Brand Performance semanal; prompts diarios | Prorrateado dentro del plan anual | "**No**, the AI Visibility Toolkit does not offer a free trial" | [semrush.com/kb/1493](https://www.semrush.com/kb/1493-ai-visibility-toolkit) |
| **Semrush "SEO + AI Search"** | SEO 139 · Starter 199 · Pro+ 299 · Advanced 549 USD/mes (117 / 165 / 248 / 456 en pago anual) | 50 / 100 / 200 prompts diarios (Starter / Pro+ / Advanced) | Google, ChatGPT, Perplexity, Gemini "& more" | — | ~17 % | Plan gratis; "Try Semrush free for seven days" | [semrush.com/pricing](https://www.semrush.com/pricing/) |
| **Ahrefs Brand Radar** | Complemento "from $199/mo" (plataformas a elegir) o **699 USD/mes con todas** | Paquetes de prompts propios: 50 / 100 / 250 USD por 2,500 / 7,000 / 25,000 "checks"; excedente de 0.010–0.020 USD por check | Google, ChatGPT, Gemini, Perplexity, **Claude** (íconos) | — | "Pay annually, save up to 17%" (no dice si aplica al complemento) | Sin prueba; requiere un plan base de Ahrefs (Lite 129 USD) | [ahrefs.com/pricing](https://ahrefs.com/pricing), [ahrefs.com/free-ai-visibility](https://ahrefs.com/free-ai-visibility) |

### 1.2 Qué queda detrás del muro de pago (patrón común)

- **El muro está en el volumen y en la integración, no en ver datos.** El plan barato ya muestra visibilidad, sentimiento y citas. Lo que se paga es más prompts, más motores, API o Looker Studio y SSO. Por ejemplo, Peec deja la API fuera de Starter y el conector de Looker Studio fuera de Pro; Otterly deja la API y el MCP fuera de Lite ([peec.ai/pricing](https://peec.ai/pricing); [otterly.ai/pricing](https://otterly.ai/pricing), vistos 2026-12-04).
- **El motor caro queda arriba.** Claude y los modelos por API van en Enterprise o como complemento (Peec, Scrunch) o cuestan el triple (Otterly). Esto es inferencia, pero sugiere que las respuestas por API cuestan más o se piden menos.
- **Las recomendaciones también se dosifican.** Otterly Lite limita las recomendaciones a "3 per week" ([otterly.ai/pricing](https://otterly.ai/pricing)). Peec reparte las "Objections" (mensual en Pro, semanal en Advanced).
- **Lo que hace la herramienta, y no solo lo que mide, va en el plan alto.** Evertune Pro incluye un "Content Agent (25 articles/mo)" y "source relevance scoring" ([evertune.ai/pricing](https://www.evertune.ai/pricing)). AthenaHQ guarda para Enterprise el "Athena Citation Engine" y la "Oracle discrepancy detection" ([athenahq.ai/plans](https://www.athenahq.ai/plans)).

### 1.3 Cambios de precio en 2025–2026

| Fecha | Cambio | Fuente |
|---|---|---|
| 2025-11 → 2026-08 | Peec: €75 / €169 en 2025-11 (ya registrado en `1_`). PricingSaaS dice que los precios Starter, Pro y Advanced se mostraron en público por primera vez la semana del 2026-07-27 (80 / 205 / 420 USD en pago anual). | [PricingSaaS, visto 2026-12-04](https://pricingsaas.com/companies/peec) (**segunda mano**) |
| 2026-06 a 2026-11 | Peec cambia los modelos sin tocar precios: quita Grok (junio), lleva **Perplexity solo a Enterprise** (semana del 2026-09-14) y duplica a 26 los modelos rastreados en Enterprise (2026-11-09). **Contradicción:** el 2026-12-04, la página de Peec sí lista Perplexity entre los modelos a elegir y como complemento. | [PricingSaaS](https://pricingsaas.com/companies/peec) (**segunda mano**) contra [peec.ai/pricing](https://peec.ai/pricing) (**primaria**) |
| 2026-10-12 | Otterly agrega marcas, competidores y países ilimitados en todos los planes y deja de rastrear anuncios de ChatGPT. Lite en pago anual: 25 USD. | [PricingSaaS](https://pricingsaas.com/companies/otterly) (**segunda mano**) |
| 2026-11-03 → 2026-11-24 | Profound quita la prueba gratis de marca ("50 prompts run daily for 7 days") y el Agency Growth de 99 USD/mes + 399 USD por cliente. Todo pasa a "Get a Demo". | [UsagePricing, 2026-11-24](https://www.usagepricing.com/blueprint/activity/profound-2026-11-24-self-serve-plans-removed) (**segunda mano**); la FAQ de [tryprofound.com/pricing](https://www.tryprofound.com/pricing) lo confirma: "The $399 and $499 prices associated with those plans are no longer available" (FAQ actualizada el 2026-11-16) |
| 2025 → 2026 | Scrunch: una FAQ fechada en 2025 listaba Starter (250 USD/mes en pago anual), Growth (417) y Enterprise. TrustRadius cita 300 / 500 / 1,000 USD sin fecha. Hoy solo hay Core a 250 USD, más un "Agency Core" a 500 USD que la página de marcas no muestra. | [FAQ de Scrunch](https://scrunch.com/faqs/what-is-the-pricing-for-scrunch-plans) y [TrustRadius](https://www.trustradius.com/products/scrunch-ai/pricing) (**segunda mano**, vistos en el buscador); [PricingSaaS](https://pricingsaas.com/companies/scrunch) |
| Fecha sin confirmar | Evertune: Toolradar cita un piso de 3,000 USD/mes y Findstack, 800 USD (actualizado el 2026-07-24). Hoy el Starter cuesta 60 USD. Mi lectura de la página dice "/ month" sin opción anual; un resumen de buscador dice "billed annually". | [Findstack](https://findstack.com/products/evertune-ai/pricing), [Toolradar](https://toolradar.com/tools/evertune-ai/pricing) (**segunda mano**) |

**Capturas en archive.org que existen y no pude abrir** (índice CDX consultado el 2026-12-04): `peec.ai/pricing` (19 capturas, 2025-04-26 a 2026-12-02), `tryprofound.com/pricing` (22 capturas, 2025-02-16 a 2026-12-03), `otterly.ai/pricing` (9 capturas, desde 2025-08-05), `scrunch.com/pricing` (desde 2025-10-07), `athenahq.ai/plans` (desde 2026-01-15), `evertune.ai/pricing` (desde 2025-11-09) y `metricusapp.com/pricing/` (una captura con estado 200 el 2026-05-21). Si alguien quiere fechar con exactitud el giro de Metricus o el Starter de Evertune, puede abrir esas capturas cuando vuelva el servicio.

**Lectura de la sección 1.** Mientras los precios de entrada bajaron (Evertune 60 USD, HubSpot 50, Otterly €29, AthenaHQ gratis), el jugador más financiado subió de nivel y se fue a Enterprise (Profound). El autoservicio barato se está convirtiendo en commodity. Un producto nuevo de 499 USD queda entre los dos extremos: es caro para quien compara contra 29–95 USD al mes y es barato para quien compra Enterprise.

---

## 2. Herramientas gratis usadas como imán de leads

| Herramienta | Qué pide | Qué muestra gratis | Dónde está el muro | Qué vende después | Fuente |
|---|---|---|---|---|---|
| **HubSpot AI Search Grader** | Nombre de la empresa, ubicación, producto o servicio e industria. **El primer formulario no pide correo.** El título de la página dice "Free One-Time AEO Brand Check, No Account Required" | Puntuación de 0 a 100 en cinco dimensiones: sentimiento (40), calidad de presencia (20), reconocimiento (20), share of voice (10) y competencia (10). Consulta "GPT-5.4 mini, Perplexity, and Gemini" | El paso 4 dice "Complete the form to access your full AI search report". **No envié el formulario**, así que no sé si ese segundo formulario pide correo ni si hay una vista previa | HubSpot AEO a 50 USD/mes, o incluido en Marketing Hub Pro | [hubspot.com/aeo-grader](https://www.hubspot.com/aeo-grader), abierta en el navegador el 2026-12-04 |
| **Ahrefs Free AI Visibility Checker** | Marca; "No signup, no credit card, no limit on how many brands you can check" | Total de menciones, menciones por plataforma (ChatGPT, Gemini, Perplexity, Copilot, AI Overviews, AI Mode), **top 5 temas, top 5 dominios citados y top 5 páginas citadas** | Una "limited preview (top 5 results per section)". El resto requiere "upgrade to Brand Radar" | Brand Radar: 199 USD/mes con plataformas a elegir, 699 USD con todas | [ahrefs.com/free-ai-visibility](https://ahrefs.com/free-ai-visibility), visto 2026-12-04 |
| **Semrush AI Search Visibility Checker** | Dominio, sin cuenta | Puntuación de visibilidad, menciones, desglose por ChatGPT, Gemini y Google, páginas más citadas, temas y prompts | "You can use the tool three times per day for free, without registering" | AI Visibility Toolkit (sin prueba) o Semrush One | [semrush.com/free-tools/ai-search-visibility-checker](https://www.semrush.com/free-tools/ai-search-visibility-checker/), visto 2026-12-04 |
| **Exploding Topics (de Semrush)** | Empresa, sitio, categoría y **un competidor**; "No signup required!" | Puntuación de 0 a 100 con "150 live queries across three AI platforms", desglose por plataforma y categoría, sentimiento y tasa de citación | Sin límite publicado | Semrush One / Exploding Topics Pro | [explodingtopics.com/tools/ai-visibility-checker](https://explodingtopics.com/tools/ai-visibility-checker), visto 2026-12-04 |
| **Frase** | Dominio | El resultado de ChatGPT sin registro | "Email unlocks the full Perplexity and Gemini report, also free". **El correo desbloquea motores** | Frase desde 39 USD/mes (anual), 7 días de prueba sin tarjeta | [frase.io/tools/ai-visibility-checker](https://frase.io/tools/ai-visibility-checker), visto 2026-12-04 |
| **Profound AEO Report** | URL del sitio; según el blog, también **correo** y región | Puntuación de visibilidad contra competidores, sentimiento, sitios citados, puntaje de contenido y sugerencias, en ChatGPT, Gemini y AI Overviews | El reporte llega por correo; "in minutes" | "Get a Demo" (solo Enterprise) | [tryprofound.com/aeo-report](https://www.tryprofound.com/aeo-report) (abierta en el navegador el 2026-12-04); [blog, 2026-01-29](https://www.tryprofound.com/blog/free-aeo-report-check-ai-visibility) |
| **Scrunch Brand Audit** | URL | Presencia en 7 plataformas (Claude incluido), comparación con competidores, acceso de crawlers y plan priorizado | Reporte único; la prueba de Core es aparte | Core a 250 USD/mes | [scrunch.com/brand-audit](https://scrunch.com/brand-audit/) (**segunda mano**: resumen del buscador) |
| **AthenaHQ Essential** | Cuenta, sin tarjeta | 300 créditos (25 USD) por única vez, 5 motores | Los créditos no se renuevan | Starter a 295 USD/mes | [athenahq.ai/plans](https://www.athenahq.ai/plans); [Rework, 2026-10-02](https://resources.rework.com/de/tools/aeo-ai-visibility/best-free-ai-visibility-tools-2026) |
| **Metricus** | Nada; correo solo para la revisión a los 7 días | Respuesta de IA a la pregunta del cliente, negocios que nombra, texto reescrito para tu sitio y la puntuación "Today 40% / With the rewritten website 80%" | No hay muro: "nothing is sold on Metricus" | Nada | [metricusapp.com](https://metricusapp.com/), abierta en el navegador el 2026-12-04 |
| **Avante Visibility** | Datos del negocio | "Live queries, a score in about a minute" | Lo siguiente ya es un producto pagado | Check de 500 USD con checkout de Stripe | [avantevisibility.com/geo-audit](https://avantevisibility.com/geo-audit), visto 2026-12-04 |

**Cifras de conversión publicadas: ninguna** para graders de visibilidad en IA. Lo más cercano es el Website Grader de HubSpot: "más de 4 millones" de sitios analizados y creado para generar "leads for HubSpot's inbound marketing software", pero sin tasa de conversión publicada ([HubSpot, 2009–2010](https://www.hubspot.com/blog/bid/5539/Website-Grader-Analyzes-Over-2-Million-Sites)). Ese dato ya aparece en `3_`. El Website Grader para socios de HubSpot sugiere que los prospectos "with overall scores under 70" son buenos candidatos para una conversación de venta ([HubSpot, centro de socios, visto en el buscador](https://www.hubspot.com/solutions-partner-resource-center/website-grader-widget)). Es un ejemplo de cómo usar la puntuación gratis para calificar leads.

**Patrones de muro que se ven:**
1. **Sin correo y con resultado parcial:** Ahrefs (top 5 por sección) y Semrush (3 por día).
2. **El correo desbloquea más alcance:** Frase (un motor gratis; con correo, tres).
3. **El correo es el canal de entrega:** Profound (el reporte llega al correo y después piden demo).
4. **Formulario en dos pasos:** HubSpot (datos de la marca primero y formulario para el reporte completo).
5. **Todo gratis, sin muro:** Metricus, que vive de otra cosa o todavía no monetiza.

No encontré ningún ejemplo de **reporte borroso** (blur) en este nicho. Fuera de él, CyberChecker muestra gratis el número de vulnerabilidades y cobra 39 USD por el reporte con ubicaciones y arreglos ([G2](https://www.g2.com/sellers/cyberchecker), **segunda mano**: resumen del buscador, la página dio 403).

---

## 3. Vendedores de auditorías únicas de visibilidad en IA o GEO

| Vendedor | Paquete y precio | Entregables | Plazo | Garantía | Ejemplo de reporte | Cómo presenta el precio | Fuente |
|---|---|---|---|---|---|---|---|
| **Citant.ai** | AI Search Audit, **440 USD**, pago único, "No minimum term" | Diagnóstico de dónde te nombran, te buscan y te citan; qué dicen mal los modelos; qué fuentes alimentan la categoría; ganancias rápidas. 6 plataformas, **Claude incluido**. "nothing gated behind the Pilot" | "Delivered within 72 hours of kickoff" | **"Non-refundable. The deliverable is yours either way."** Se abona completo al piloto si se firma en 30 días | No | Escalera: "One ladder, not a menu: start with the audit, prove it in the Pilot, scale in the Retainer." Tabla de 3 columnas con precio, plazo, reembolso y renovación. "No onboarding fee, no setup fee…" | [citant.ai/pricing](https://citant.ai/pricing/), visto 2026-12-04 |
| Citant.ai (siguiente paso) | GEO Pilot, **3 pagos de 2,625 USD** (7,875 en total), 9 semanas | 10 consultas meta acordadas por escrito con el cliente | 9 semanas | **Reembolso total** si no lo nombran en ≥3 de 10 consultas y en ≥2 de 6 plataformas; "initiated from our side within 24 hours" | — | "No single payment over $2,625" (para quedar debajo del umbral de aprobación) | ídem |
| **Avante Visibility** | AI Visibility Check, **500 USD** | Solo ChatGPT; 10 preguntas × 3 corridas; tarjeta de una página con 5 arreglos y video de 15 minutos | 3 días hábiles | Ninguna. "No agency can honestly guarantee" una recomendación | **PDF de muestra** de un despacho ficticio ("every number in it is illustrative") | Tres niveles ascendentes con checkout de Stripe, **abono total si se sube de nivel en 30 días** y "No retainer, no contract" | [avantevisibility.com/geo-audit](https://avantevisibility.com/geo-audit), visto 2026-12-04 |
| Avante | AI Visibility Audit, **1,500 USD** | 4 plataformas, 25 preguntas × 3, 3 competidores, reporte escrito y llamada de 30 minutos | 7 días hábiles | Ninguna | ídem | ídem | ídem |
| Avante | Full GEO Audit, **5,000 USD** | 6 plataformas; "50+ buying questions… with confidence ranges"; **Claude a pedido para B2B, por API**; tickets de arreglos; **volver a medir a los 90 días** | ~10 días hábiles | Ninguna | ídem | Además ofrece "Book a Call"; monitoreo solo para clientes de auditoría (mínimo 3 meses) | ídem |
| **Metricus** (antes) | "Snapshot", **499 USD** pago único, "no subscription, no tiers"; 1,996 USD al año por 4 trimestrales | PDF de 15–25 páginas con archivos listos (llms.txt, schemas, textos); 8 plataformas | 24 horas | **"Useful report or full refund"** | Página de muestra | Comparado contra suscripciones; para agencias: "white-label ready" y precio por volumen desde 5 al mes | **Segunda mano**: resúmenes del buscador sobre [metricusapp.com/pricing](https://metricusapp.com/pricing/) y [/for-agencies](https://metricusapp.com/for-agencies/), sin fecha |
| **Metricus** (hoy) | Gratis | Herramienta de preguntar → reescribir → ver la respuesta de la IA con el texto nuevo | Inmediato | — | — | "No price, no tiers, no subscription, no credit card" | [llms.txt](https://metricusapp.com/llms.txt), [llms-full.txt](https://metricusapp.com/llms-full.txt), vistos 2026-12-04 |
| **OneTimeGEO** (sitio pequeño en pages.dev, poca credibilidad) | 297 / **597 ("Most Popular")** / 997 USD, pago único | Schema, llms.txt, reestructura de contenido | — | **"30-day citation results or money back"** (597) y "60-day…" (997) | No | Ancla contra agencias: "Traditional SEO agencies charge $500-2,000/month. We charge $297-997 once." | [onetimegeo.pages.dev](https://onetimegeo.pages.dev/), visto 2026-12-04 |
| **CiteRank** (AppSumo) | De por vida: 49 / 99 / 199 USD | 50 auditorías al mes a ilimitadas, 5 dominios a ilimitados | — | 60 días de AppSumo | — | **"$49" contra "$599", "-92%"**; "59 bought" | [appsumo.com/products/citerank](https://appsumo.com/products/citerank/), visto 2026-12-04 |
| WebFX, Position Digital, Xpand Digital | **Sin precio publicado** | WebFX: 10 plataformas, roadmap ("typically takes 30 business days"). Position: 2–3 semanas. Xpand: 5 motores, video de recorrido | — | Ninguna | No | Formulario o "Send Me a Proposal"; Position pregunta "Do you have a monthly budget of $2,000+?" | [webfx.com](https://www.webfx.com/seo/services/ai-brand-visibility-audit/), [position.digital](https://www.position.digital/services/geo-audit/), [xpanddigital.io](https://xpanddigital.io/ai-visibility-audit), vistos 2026-12-04 |
| Javvo | Auditoría "from $995", un reporte por marca y sede | — | — | — | — | "Starting price… scales with complexity" | **Segunda mano** (resumen del buscador; la página pide inicio de sesión) |
| SimpleTiger | Auditoría de visibilidad en IA **gratis** como paso de venta | — | — | — | — | — | [GTM 80/20, 2026-10-28](https://www.gtm8020.com/blog/geo-audit-cost) (**segunda mano**) |

**Lo que se repite:**
- **Quien vende con precio publicado lo combina con una escalera y con abono del pago anterior** (Citant 30 días, Avante 30 días). La auditoría se presenta como el primer escalón, no como el producto final.
- **Nadie garantiza que la IA vaya a recomendar a la marca en la auditoría misma.** Citant devuelve el dinero en el piloto y por una meta medible. Metricus garantizaba "useful or refund". Los sitios pequeños prometen resultados en 30–60 días o reembolso. Avante dice abiertamente que nadie puede garantizarlo.
- **Las agencias medianas y grandes esconden el precio**, como ya se sabía (77 % según First Page Sage, en `4_`).
- **El conteo de corridas se usa como argumento de venta.** Avante vende "10 preguntas × 3 corridas" a 500 USD y "50+ preguntas con intervalos de confianza" a 5,000 USD. Nuestra auditoría de ~4,100 corridas está muy por encima en volumen. Avante es el único que publica sus corridas, y ese es un dato fácil de poner en nuestra página.

---

## 4. Muros de pago y ofertas en productos análogos (reportes o auditorías únicas)

| Patrón | Ejemplo | Precio y términos | Fuente |
|---|---|---|---|
| **Escaneo gratis limitado → plan pagado** | Pentest-Tools (seguridad) | Plan gratis con "light scans", hasta 5 activos por ciclo y exportación incluida. Pagado desde 96 USD/mes (NetScan) y 138 USD/mes (AppScan); "Save 40%" en pago anual | [pentest-tools.com/pricing](https://pentest-tools.com/pricing), visto 2026-12-04 |
| **Servicio único junto a la suscripción** | Pentest-Tools AI Pentest | **1,500 USD por aplicación** ("one-time payments with no subscription"); Hybrid Pentest 2,800 USD | ídem |
| **Garantía corta en B2B** | Pentest-Tools | "there is a **10 day money-back guarantee** since your first payment"; no reembolsa renovaciones | ídem |
| **Pago por uso más caro como ancla de la suscripción** | Wynter (pruebas de mensaje con paneles B2B) | Pago por prueba sin suscripción, pero "Tests cost 50% more without a subscription". Pro a 20,000 USD/año marcado "Most popular": "90% of our customers choose to get on the Wynter Pro plan" (dato del proveedor). Resultados en 12–48 h | [wynter.com/pricing](https://wynter.com/pricing), visto 2026-12-04 |
| **Rango + calculadora en vez de precio fijo** | Accessible.org (auditorías de accesibilidad) | "Most accessibility audits cost between $1,250 and $2,750"; de 25 a 250 USD por página; urgencia de 250–750 USD; sin garantía; "updated on October 29, 2026" | [accessible.org/pricing](https://accessible.org/pricing/), visto 2026-12-04 |
| **Resultado parcial gratis → reporte pagado** | CyberChecker | Muestra gratis el número de vulnerabilidades; ubicaciones y arreglos en un reporte de **39 USD** | [G2](https://www.g2.com/sellers/cyberchecker) (**segunda mano**) |
| **Vista previa gratis + muestra de valor sin tarjeta** | SparkToro | "run a free audience preview first. No credit card needed"; planes de 150 / 300 / 600 USD/mes; 25 % de descuento anual; **sin reembolsos** salvo por fallas de SparkToro | [sparktoro.com/pricing](https://sparktoro.com/pricing), visto 2026-12-04 |
| **Pago único con ancla tachada y descuento enorme** | AppSumo / CiteRank | 49 USD contra 599 USD; 60 días de reembolso | [appsumo.com](https://appsumo.com/products/citerank/), visto 2026-12-04 |
| **Escalera de 3 con el de en medio como "Most Popular" y garantía solo arriba** | OneTimeGEO | 297 / 597 / 997 USD; la garantía empieza en el nivel de en medio | [onetimegeo.pages.dev](https://onetimegeo.pages.dev/), visto 2026-12-04 |
| **Auditoría SEO a precio fijo** | Loganix | 500 y 750 USD, entrega en 10 días | [thestacc.com, ago-2026](https://thestacc.com/best/seo-audit-services/) (**segunda mano**) |
| **Gasto típico en una auditoría SEO** | Encuesta de WebFX | "43% of businesses pay $101 – $750" | [WebFX](https://www.webfx.com/seo/pricing/how-much-does-seo-audit-cost/) (**segunda mano**, resumen del buscador) |
| **Precio de fundador o de lanzamiento** | No encontré un ejemplo verificable en B2B con precio. Un resultado del buscador anunciaba "Founding price $197 for the first 100 audits, then $397", pero al abrir la página el contenido ya era otro | — | [contentcraftpro.pages.dev](https://contentcraftpro.pages.dev/) (el fragmento del buscador no coincidía con la página el 2026-12-04) |

**Lectura.** En seguridad y accesibilidad, que es donde más se compra la "auditoría única", la auditoría hecha por una persona cuesta **1,250–2,800 USD** y el escáner automático es gratis o barato. Nuestro producto está en medio: lo produce una máquina pero tiene método experimental. Por eso 499 USD es defendible si se presenta como "experimento" y no como "escaneo".

---

## 5. Evidencia con números sobre qué convierte en SaaS B2B (2025–2026)

| Tema | Dato | ¿Primaria o segunda mano? | Fuente |
|---|---|---|---|
| Modelo de entrada | Free trial 57 % de los productos, freemium 26 %, reverse trial 7 %, demo interactiva 7 %, prueba pagada 4 % | Primaria (reporte del autor; datos autodeclarados, n=200, enero de 2026) | [ChartMogul + Kyle Poyar + ProductLed, 2026-02-04](https://chartmogul.com/reports/saas-conversion-report/) |
| De gratis a pago (en 6 meses) | Freemium 3–5 % (bueno) y 8–12 % (excelente). Prueba sin tarjeta 4–6 % y 10–15 %. **Prueba con tarjeta 25–35 % y 50–60 %**. Reverse trial 4–6 % (no significativo). Mediana general: 8 % | Primaria (misma fuente) | ídem |
| Por cada 1,000 visitas | Freemium: 90 registros y 5 clientes. Prueba sin tarjeta: 45 y 3.6. Freemium sin barrera: 70 y 5.6. **Prueba con tarjeta: 35 y 10.5** | Primaria | ídem |
| Prueba opt-in contra opt-out | Visita → prueba: 8.5 % (opt-in) y 2.5 % (opt-out). Prueba → pago: **18.2 % y 48.8 %**. Freemium → pago: 2.6 % (orgánico). En CRM, prueba → pago: 29.0 % | Primaria (de una agencia que vende SEO; 86 empresas, 71 % B2B, del primer trimestre de 2022 al tercero de 2025) | [First Page Sage, 2025-09-05](https://firstpagesage.com/seo-blog/saas-free-trial-conversion-rate-benchmarks/) |
| Demo → cierre | 30 % en SaaS (25 % en B2B en general), medido a 90 días, 939 empresas | **Segunda mano** (resumen del buscador) | [Optif](https://optif.ai/learn/questions/demo-to-close-conversion-rate/) |
| Solicitud de demo → reunión agendada | Mediana del 62 % (78 %+ en el decil alto), más de un millón de formularios | **Segunda mano** | [RevenueHero, 2025](https://revenuehero.io/2025-inbound-benchmark) |
| Garantía de devolución | **No hay estudio B2B riguroso.** Anécdotas: conversión de 3 % a 6 % con una garantía de 30 días (producto digital de consumo); 0.04 % de clientes la usaron (Signeasy, autodeclarado) | **Segunda mano** | [Signeasy](https://signeasy.com/blog/company/100-day-money-back-guarantee); [RevenueCat](https://www.revenuecat.com/blog/growth/money-back-guarantee) (resúmenes del buscador) |
| Ancla con un plan caro | "+18 %" con el plan ancla a la derecha y "-8 %" a la izquierda, supuestamente en 4,200 pruebas **sin método publicado** | **Segunda mano**, poco confiable | [mida.so](https://mida.so/blog/anchoring-bias-pricing-pages) (resumen del buscador) |
| Señuelo (decoy) | En la investigación académica, el efecto de atracción no apareció con atributos realistas y a veces el señuelo **bajó** la participación del objetivo ("repulsion effect") | Primaria académica (no la leí completa; resumen y PDF en Wharton) | [Frederick, Lee y Baskin, *JMR* 2014](https://marketing.wharton.upenn.edu/wp-content/uploads/2016/10/The-Limits-of-Attraction.pdf) |
| Pago por uso contra suscripción | Wynter: sin suscripción la prueba cuesta 1.5 veces más; "90%" elige Pro | Primaria (dato del proveedor) | [wynter.com/pricing](https://wynter.com/pricing) |
| Fundadores ponen precios bajos | Gaffney (First Round) dice que "very rarely" ha visto a un fundador cobrar de más. Recomienda anclar contra algo grande (una persona contratada, un equipo) y "the bigger, the better" | Primaria (entrevista; 2018, actualizada el 2024-03-06; sin datos) | [First Round Review](https://review.firstround.com/pricing-lessons-from-working-with-30-seed-and-series-a-b2b-startups.md) |
| Descuento de fundador | Consejo común: 30–50 % por 12–24 meses, o mantener el precio a cambio de un caso de estudio. **Sin datos controlados** | Segunda mano (consejos) | [SaaStr](https://www.saastr.com/dear-saastr-what-incentives-are-given-to-design-partners-and-other-super-early-customers) (resumen del buscador) |
| Pago único contra suscripción | No encontré datos de conversión comparables. Lo único con números es indirecto: la auditoría única es el 8 % de los modelos de las agencias (ya en `4_`) | — | — |

**Lo que estas cifras dicen para nosotros (inferencia):**
- **Pedir tarjeta al principio filtra, pero convierte.** Para un producto de 499 USD sin prueba, lo equivalente es cobrar desde el inicio con una garantía de reembolso. Funciona como una "prueba con tarjeta": pocos entran, pero los que entran compran.
- **El freemium da más registros pero menos ingreso por visita.** Para 3 ventas en 6 semanas, el volumen no es el cuello de botella; lo es la intención.
- **La conversión de demos es alta (~30 %, segunda mano), pero cada demo cuesta tiempo.** Con una meta de 3 ventas, 10 llamadas bien calificadas bastan, y eso coincide con la meta de "10 conversaciones" de la síntesis.

---

## 6. Evidencia en contra de nuestra propuesta (499 único, sin nada gratis, precio para agencias)

1. **Un producto casi idéntico de 499 USD dejó de cobrar.** Metricus vendía un Snapshot de 499 USD con reembolso y marca blanca para agencias (segunda mano). Hoy es gratis y dice que "nothing is sold" ([metricusapp.com](https://metricusapp.com/llms-full.txt), visto 2026-12-04). No sé por qué: no hay comunicado, y archive.org estaba caído. Es consistente con poca demanda de reportes únicos de autoservicio a ese precio, aunque también puede ser un giro de estrategia (**inferencia**).
2. **La competencia ancla el precio por número de motores, y nosotros tenemos uno.** Por 440 USD, Citant cubre 6 plataformas, Claude incluido ([citant.ai](https://citant.ai/pricing/)). Por 500 USD, Avante cubre solo ChatGPT, pero ChatGPT es el motor que el comprador conoce ([avante](https://avantevisibility.com/geo-audit)). Por 499 USD, nosotros ofrecemos solo Claude, que genera el 2.66 % del tráfico de referencia (dato ya en `2_`). Comparado línea por línea, perdemos, salvo que el comprador entienda el valor del experimento.
3. **Lo gratis ya cubre la mitad observacional de nuestro reporte.** Ahrefs regala el top 5 de dominios citados ([ahrefs.com](https://ahrefs.com/free-ai-visibility)) y Exploding Topics regala 150 consultas en vivo con un competidor ([explodingtopics.com](https://explodingtopics.com/tools/ai-visibility-checker)). Si nuestra página no separa con claridad qué parte es causal, el comprador va a sentir que paga por lo que consigue gratis.
4. **"No free tier" va contra la norma del mercado.** Todos los competidores revisados tienen prueba, freemium, grader o reporte gratis, salvo Semrush Toolkit y Profound (que pasó a demo). No hay datos de que eso perjudique a un producto de pago único, pero el comprador ya espera ver algo antes de pagar (**inferencia**).
5. **Las agencias ya reciben auditorías de prospecto gratis.** Peec incluye de 3 a 10 "pitch projects" en cada plan de agencia ([peec.ai/pricing-agencies](https://peec.ai/pricing-agencies)); Scrunch y Profound daban algo parecido (ya en `4_`). Metricus le ofrecía a las agencias reportes de 499 USD en marca blanca y ya no cobra. Así que **299 USD por auditoría en marca blanca compite contra cero** en el caso de uso más común de una agencia: la auditoría para un prospecto.
6. **Algunos motores de autoservicio sí incluyen Claude.** Ahrefs (en sus paquetes de prompts propios) y AthenaHQ Starter (295 USD/mes) lo incluyen ([ahrefs.com/pricing](https://ahrefs.com/pricing); [athenahq.ai/plans](https://www.athenahq.ai/plans)). Nuestro argumento de "nadie mide Claude" no es cierto en general; lo que sí es cierto es que nadie hace un experimento sobre Claude.
7. **Una página nueva sin reseñas no puede exigir confianza.** Citant y Avante tienen perfil en Clutch y muestra de reporte (Avante). Nosotros no tendremos ni reseñas ni casos el 17 de diciembre. Un reporte de muestra y una garantía son los sustitutos baratos (**inferencia**; no hay datos B2B de cuánto pesan).
8. **Un abono a 30 días es el estándar.** Citant y Avante abonan lo pagado si el cliente sube de nivel. Nuestro plan no tiene un segundo escalón al cual abonar, y eso le quita a la auditoría el papel de "primer paso" que el mercado ya entiende.
9. **A favor del plan, para equilibrar.** Nadie en esta muestra vende un experimento causal, ni gratis ni pagado. Las auditorías hechas por una persona en mercados análogos cuestan 1,250–2,800 USD. Avante usa 30 corridas en su producto de 500 USD y nosotros más de 4,000. Además, cobrar desde el inicio equivale a la "prueba con tarjeta", que convierte 5 veces más que la prueba sin tarjeta (ChartMogul).

---

## 7. Qué recomendamos

Las tres ofertas parten del mismo principio: **dar gratis lo observacional, que ya es gratis en el mercado, y cobrar lo causal, que nadie ofrece.** El costo de servir la versión gratis tiene que ser bajo: unos pocos dólares por consulta, frente a ~60 USD de la auditoría.

### Oferta A (recomendada para el lanzamiento): "Mapa gratis, experimento pagado"

- **Gratis, sin cuenta:** el comprador escribe 1 consulta comercial y su marca. Le mostramos (a) su tasa de recomendación en ~30 corridas con búsqueda y (b) **los 10 dominios que Claude más recupera** para esa consulta. Al lado aparece un bloque cerrado: *"Which of these 10 actually move your recommendation? Run the experiment."*
  - **Por qué:** la lista de fuentes ya la regalan Ahrefs y Semrush (secciones 2 y 6.3). Darla gratis cuesta poco y enseña exactamente dónde está nuestra diferencia.
  - **Freno al costo:** un límite por dominio de correo o por IP, como hace Semrush con 3 al día. Pedir correo solo para mandar el PDF, como Frase y Profound.
- **Muro de pago:** justo en la respuesta causal. No hay que difuminar números falsos: basta un candado sobre la columna "effect when blocked".
- **Página de precios (tres columnas, de izquierda a derecha):**
  1. **Single-query experiment, 149 USD.** Una consulta con el protocolo completo de dosis y placebo, entregado en 48 h. "Credited in full toward the Full Audit within 30 days." Es el patrón de abono de Citant y Avante.
  2. **Full Audit, 499 USD con el texto "Founding price, first 10 customers"** y el precio de lista **990 USD** tachado. Diez consultas, ~4,100 corridas, volver a medir a los 90 días y una llamada de 30 minutos. Va marcado como la opción principal.
  3. **Audit + 90-day program, 1,490 USD.** Auditoría, volver a medir a los 30, 60 y 90 días y un plan de PR y contenido por dominio. Funciona como ancla y como opción real para quien quiera más. No es un señuelo inventado, porque la evidencia sobre señuelos es débil (sección 5).
- **Garantía:** *"If the audit doesn't give you at least one domain-level finding you can act on, we refund in full within 14 days."* Cuesta ~60 USD por reembolso, cubre la falta de reseñas (6.7) y es parecida a la que tenía Metricus. **No** hay que garantizar que la IA recomiende a la marca: Avante y Citant evitan esa promesa, y la Usage Policy de Anthropic la vuelve riesgosa (`5_`).
- **Al publicar:** poner a la vista el **número de corridas** y la comparación "Typical audits: 30 runs. Ours: 4,100, with placebo controls" (con Avante como referencia, sin nombrarlo) y un **reporte de muestra** con una marca pública de la categoría del estudio, como hace Avante.
- **Qué contradice del plan actual:** el "sin nada gratis" y el "sin segundo escalón". El precio de 499 se mantiene, pero como precio de fundador con el de lista visible.

### Oferta B (si la A cuesta demasiado de construir antes del 16): "Hallazgo manual + checkout"

- **Gratis:** nada en el sitio. El primer hallazgo va **a mano** en el mensaje de outbound, que es el canal 1 de la síntesis. En la página hay un reporte de muestra y un botón "Request a free finding for your brand" que abre un formulario corto (empresa, consulta y correo de trabajo).
- **Muro:** la conversación. Es el modelo de demo, con un cierre de ~30 % (segunda mano) y pocas oportunidades.
- **Página:** una sola columna con "Full Audit, 499 USD founding price (first 10), then 990", el botón de Stripe y "Book a 15-min walkthrough of a sample report".
- **Garantía:** la misma de la oferta A.
- **Por qué:** con una meta de 3 ventas, 10 conversaciones bastan. Se construye en un día. El riesgo es que no hay nada que comparta o enlace un tercero (Show HN, newsletters).

### Oferta C (canal de agencias): "Pitch audits a precio de costo"

- **El problema:** Peec les da pitch projects gratis, y una auditoría de 299 USD para un prospecto que puede no firmar compite contra cero (6.5).
- **La oferta:** **Pitch experiment** de 1 consulta con marca blanca y PDF en 48 h a **49 USD**, casi a costo. Sirve para que la agencia lo lleve a su junta de venta. Si el prospecto firma, la **auditoría completa con marca blanca cuesta 399 USD**, y se abonan los 49. El paquete de **5 auditorías a 1,490 USD** se mantiene para agencias que ya vendan GEO.
- **Por qué:** sigue la lógica de "la herramienta es primero un instrumento de venta de la agencia" (`4_`, sección 3.1) y el abono de Citant y Avante. Las agencias cobran sus auditorías GEO en 1,500–12,000 USD, así que 399 deja de 4 a 30 veces de margen.
- **Qué contradice del plan actual:** el "299 por auditoría" fijo. Lo cambia por un precio bajo para el prospecto y uno más alto para el cliente que ya firmó.

### Lo que la evidencia contradice del plan actual (resumen)

1. **"Sin nada gratis"**: va contra la norma del mercado (6.4). Lo gratis debería ser lo observacional, que ya es gratis en otros lados, y no lo causal.
2. **"499 como precio definitivo de una auditoría sin escalera"**: Metricus intentó exactamente eso y dejó de cobrar (6.1). Los que siguen vendiendo usan escalera y abono (Citant, Avante).
3. **"299 por auditoría de agencia"**: compite contra los pitch projects gratis de Peec en el uso más común de la agencia (6.5).
4. **El precio de lista 690–990 se sostiene** frente a Avante (500 por 30 corridas en un motor; 1,500 por 4 motores) y frente a las auditorías de accesibilidad y seguridad (1,250–2,800). Lo que no se sostiene es compararse **por número de motores** (6.2).
5. **La garantía no estaba en el plan.** Es barata para nosotros y no hay evidencia de que haga daño. La única evidencia contraria es anecdótica (una app de consumo vio menos pruebas pero mejores usuarios).

---

## Verificación

### Confirmado en fuente primaria (página del proveedor abierta por mí el 2026-12-04)

- Precios, límites, motores y pruebas de **Peec** (marcas y agencias), **Otterly** (en euros), **Evertune**, **AthenaHQ**, **Scrunch**, **Profound** (solo Enterprise; la FAQ menciona los precios retirados de "$399 and $499"), **HubSpot AEO** (50/45 USD, 25 prompts gratis sin tarjeta), **Semrush AI Visibility Toolkit** (99 USD, sin prueba) y **Semrush pricing** (SEO + AI Search 139/199/299/549), y **Ahrefs** (Brand Radar desde 199 USD y paquetes de prompts): [peec.ai/pricing](https://peec.ai/pricing), [peec.ai/pricing-agencies](https://peec.ai/pricing-agencies), [otterly.ai/pricing](https://otterly.ai/pricing), [evertune.ai/pricing](https://www.evertune.ai/pricing), [athenahq.ai/plans](https://www.athenahq.ai/plans), [scrunch.com/pricing](https://scrunch.com/pricing), [tryprofound.com/pricing](https://www.tryprofound.com/pricing), [hubspot.com/products/aeo](https://www.hubspot.com/products/aeo), [semrush.com/kb/1493](https://www.semrush.com/kb/1493-ai-visibility-toolkit), [semrush.com/pricing](https://www.semrush.com/pricing/), [ahrefs.com/pricing](https://ahrefs.com/pricing).
- Herramientas gratis: **HubSpot AI Search Grader** (abierto en el navegador: 4 campos, sin correo en el primer paso, título "No Account Required"; **no envié el formulario**), **Profound AEO Report** (abierto en el navegador: campo de URL y "not API outputs") y su [blog del 2026-01-29](https://www.tryprofound.com/blog/free-aeo-report-check-ai-visibility), **Ahrefs** (top 5, sin registro, 199/699 USD), **Semrush checker** (3 al día), **Exploding Topics** (150 consultas, sin registro) y **Frase** (el correo desbloquea motores).
- **Metricus** hoy: gratis, sin plan pagado; `/pricing/` redirige a la página de inicio (abierto en el navegador y en [llms-full.txt](https://metricusapp.com/llms-full.txt)).
- Vendedores de auditorías: **Citant** (440 USD sin reembolso, piloto de 7,875 con reembolso) y **Avante** (500 / 1,500 / 5,000, Stripe, abono a 30 días, muestra ficticia, sin garantía); **WebFX**, **Position Digital** y **Xpand** sin precio; **OneTimeGEO** (297/597/997) y **CiteRank** en AppSumo (49 USD contra 599).
- Productos análogos: **Pentest-Tools** (plan gratis, 96/138 USD, AI Pentest de 1,500 USD único, 10 días de garantía), **Wynter** (pago por uso 1.5 veces más caro, Pro 20,000 USD/año), **Accessible.org** (1,250–2,750, actualizado el 2026-10-29) y **SparkToro** (150/300/600, vista previa gratis, sin reembolsos).
- Datos de conversión: **ChartMogul 2026-02-04** y **First Page Sage 2025-09-05** (páginas abiertas; los datos de ambos son autodeclarados o de clientes propios).
- Entrevista de **First Round** (Gaffney), actualizada el 2024-03-06.
- **GTM 80/20** (2026-10-28, act. 2026-11-22): bandas y URLs de los vendedores de auditorías.
- **UsagePricing** (2026-11-24) y **PricingSaaS** (vistos 2026-12-04) se abrieron directamente, pero son rastreadores de terceros: sus historias de precios cuentan como segunda mano.
- Índice CDX de archive.org: las fechas de captura listadas en la sección 1.3. **No** pude ver el contenido de ninguna captura.

### Visto de segunda mano (resúmenes del buscador o de terceros, sin confirmar en el original)

- **El Snapshot de 499 USD de Metricus**, su entrega en 24 horas, "Useful report or full refund", "white-label ready" y el volumen para agencias: solo en resúmenes del buscador. Las páginas actuales ya no lo muestran.
- Historia de precios de Peec, Otterly, Scrunch y Evertune (PricingSaaS, UsagePricing, TrustRadius, Findstack, Toolradar y la FAQ vieja de Scrunch).
- Duración de la prueba de Peec (7 días según terceros; Capterra dice que pide tarjeta y otros dicen que no).
- Scrunch Brand Audit (contenido según el resumen del buscador).
- CyberChecker (conteo gratis y reporte de 39 USD), Loganix (500/750), la encuesta de WebFX ("43%…") y Javvo ("from $995").
- Demo → cierre del 30 % (Optif), 62 % de demos agendadas (RevenueHero), anécdotas de garantías (Signeasy, RevenueCat) y "+18 %" de anclas (mida.so).
- El efecto señuelo: el resumen viene del buscador y del PDF alojado en Wharton, que no leí completo.
- Website Grader de HubSpot para socios ("scores under 70").

### Contradicciones o huecos

- **Otterly:** la página me mostró euros; PricingSaaS y Capterra dicen USD. Seguramente cambia según el país del visitante. La misma página dice "4 of 7 AI engines" y también "Every plan can track every engine".
- **Peec y Perplexity:** PricingSaaS dice que pasó a Enterprise en septiembre de 2026, pero la página de hoy lo lista en los planes de autoservicio.
- **Evertune Starter:** no está claro si se cobra mensual o anual (mi lectura y la de terceros no coinciden).
- **Semrush:** la KB sigue hablando de "Semrush One (Starter, Pro+, Advanced)", mientras la página de precios muestra "SEO + AI Search" con esos mismos nombres y precios de 199 a 549 USD.
- **HubSpot Grader:** no sé qué pide el segundo formulario ni si hay vista previa, porque no envié datos.
- **No encontré cifras publicadas** de conversión de ningún grader de visibilidad en IA, ni de garantías en B2B, ni de pago único contra suscripción. Tampoco encontré un ejemplo verificable de "reporte borroso" en este nicho.
