# Quitafuentes (Knockout): atribución causal de fuentes en motores de respuesta por ablación de dominios

> Usa los filtros de dominio de las APIs oficiales de búsqueda (blocked_domains) como intervención aleatorizada: le quita fuentes a un motor en producción y mide, con intervalos, placebo y control de falsos descubrimientos, cuánto de una recomendación viene de la memoria del modelo, cuánto de cada fuente y cuántas hay que quitar para que la recomendación cambie.

Origen: huecos, distribucion

## Ficha de la idea

### Problema y usuario

Todo lo que se sabe sobre por qué un motor recomienda una marca es correlacional (Ahrefs: menciones con ρ=0.664) o de laboratorio con rankers abiertos (GEO-bench, C-SEO Bench). El frente D deja abierta la pregunta de si las menciones causan visibilidad o solo la acompañan, pide separar citado, recomendado e influyente, y señala que Reddit y el Pay Per Use de Cloudflare necesitan atribuir contribución y no hay método público.
Usuarios: (1) founder o responsable de marketing de una marca retadora (SaaS B2B o consumo) con presupuesto de PR limitado. Sabe que los motores citan sobre todo medios de terceros (en ChatGPT, 69-92 % de las citas son earned media contra 32-54 % en Google), pero las herramientas de visibilidad (Profound, Peec, Brand Radar) le dicen qué fuentes aparecen junto a una marca, no cuáles deciden la recomendación. No puede priorizar: de las ~20 fuentes citadas en su categoría, cuáles 3 mueven la aguja, qué tan frágil es la posición del líder y si su problema es de memoria del modelo o de recuperación. (2) Editores y plataformas que quieren cobrar por uso y necesitan una cifra de contribución. (3) Auditores e investigadores: una recomendación que se cae al quitar un solo listicle autopromocional es una recomendación fabricada.
El sistema entrega una decisión: lista corta de fuentes 'kingmaker' donde conseguir cobertura legítima, con el efecto esperado en puntos porcentuales y su intervalo. Sin la narrativa se defiende como herramienta de atribución causal que hoy ningún producto de visibilidad en IA ofrece.

### Pregunta o hipotesis central

Si una fuente deja de estar disponible para el motor, ¿cuánto cambia la probabilidad de que cada marca sea recomendada, y cuánto de esa probabilidad era memoria?
H1 (fragilidad): en al menos 30 % de los pares (consulta, marca) con recomendación base entre 10 % y 90 %, bloquear un solo dominio mueve esa probabilidad 10 puntos o más; en los bloqueos placebo (dominios que el motor nunca recupera) eso ocurre en 5 % o menos.
H2 (memoria contra recuperación): las marcas grandes, que el modelo ya nombra sin buscar, casi no cambian al ablar fuentes; las de nicho dependen de 1-2 dominios.
H3 (citar no es causar): la correlación entre cuántas veces se cita un dominio y su contribución causal es débil.
H4 (paradoja del listicle, versión causal del hallazgo de Lily Ray): bloquear el listicle autopromocional de una marca no baja a esa marca pero sí redistribuye la recomendación entre sus competidores; y los dominios pivote son con más frecuencia listicles del propio recomendado o contenido de usuarios que medios de terceros.
Las cuatro se aceptan o rechazan con los datos del propio pipeline.

### Fuentes de datos

- API de Claude con la herramienta de servidor web_search (tipo web_search_20260209; USD 10 por 1,000 búsquedas más tokens): parámetros blocked_domains o allowed_domains (uno u otro, nunca ambos), max_uses y user_location; devuelve la lista de resultados (url, title, page_age) y las citas con cited_text. Es a la vez la intervención y la medición. Modelo por defecto claude-opus-5-5; correr el panel en claude-sonnet-5-5 o claude-haiku-5-5 con una submuestra en Opus es decisión de costo de André.
- La misma API sin herramienta (libro cerrado): brazo de memoria, qué marcas nombra el modelo sin buscar.
- OpenAI Responses API, herramienta web_search con filters.blocked_domains o allowed_domains (hasta 100 dominios) e include=web_search_call.action.sources para ver qué fuentes sustituyen a las bloqueadas. Réplica en una submuestra; prueba de vida el día 1.
- Panel de consultas con demanda real: Serper (autocomplete y People Also Ask, USD 1 por 1,000) y DataForSEO AI Keyword Data (USD 0.01 por tarea). 2 verticales (uno B2B, por ejemplo CRM para startups; uno de consumo, por ejemplo gestores de contraseñas), 10 consultas comerciales por vertical del tipo 'best X for Y' y 'alternatives to X' (el diseño de las 100 consultas de Lily Ray), hasta 3 marcas seguidas por consulta.
- Enriquecimiento de dominios (gratis): ranks de dominio de Common Crawl (harmonic centrality y PageRank, archivo de 2.2 GiB), CrUX API (bucket de popularidad, 150 consultas por minuto) y Tranco como aproximación del tamaño de marca.
- Páginas pivote descargadas con httpx y trafilatura y clasificadas como propias, medios de terceros, contenido de usuarios o afiliación (regex sobre enlaces salientes y parámetros de afiliado, coincidencia entre dominio y marca, clasificador con un modelo pequeño), puntuadas con un detector abierto de texto IA; Pangram API (USD 0.05 por 100 palabras) opcional sobre las ~30 páginas kingmaker.
- Extensión: Perplexity con search_domain_filter y prefijo '-' como lista de exclusión (documentado para su Search API con hasta 200 entradas; falta confirmarlo en Sonar). La documentación de Gemini en AI Studio no muestra filtro de dominios, así que queda fuera de la ablación. cloro vía treg (USD 0.0024 por consulta) para comparar la distribución de citas de la interfaz de ChatGPT con la de la API, sin ablación.

### Arquitectura

Docker Compose con 5 servicios: postgres, redis, api (FastAPI con SSE), worker y web.
1) planner genera el diseño experimental (consulta x máscara de dominios bloqueados x réplica) y encola en Redis Streams con llave de idempotencia por motor, modelo, prompt, máscara y repetición.
2) runner (asyncio + httpx, semáforo de concurrencia, token bucket en Redis por proveedor, reintentos con backoff y guardia de presupuesto en USD) llama a la API y guarda la respuesta cruda en Postgres (JSONB): primero crudo, luego derivado. Cada brazo registra qué fuentes entraron en lugar de las bloqueadas, que es el contrafactual observado.
3) extractor (pool de multiprocessing) normaliza URLs a dominio registrable (regex + lista de sufijos públicos), extrae las marcas recomendadas con un modelo pequeño y salida estructurada con esquema JSON, y las canoniza contra una tabla de alias por categoría.
4) estimator ajusta los modelos y escribe la tabla effects(vertical, marca, dominio, efecto_pp, ic_inf, ic_sup, q).
5) controller lee la incertidumbre y encola el siguiente lote: lazo cerrado, el sistema decide qué medir.
6) api + web sirven el mapa de palancas, la cascada memoria / dominios / resto de la web, el botón Quitafuentes y el knockout en vivo por Server-Sent Events.
'make demo' carga un snapshot congelado de respuestas reales para correr sin llaves; con .env corre en vivo.

### Algoritmo central

Lo difícil: la respuesta es binaria y no determinista (SparkToro: la misma lista de marcas sale menos de 1 de cada 100 veces), el espacio es combinatorio (dominios x marcas x consultas), cada muestra cuesta dinero y muestrear de forma adaptativa invalida los intervalos clásicos. Solución en seis pasos.
1) Cribado por grupos: por vertical se toman los 16 dominios más recuperados y citados; cada corrida bloquea un subconjunto aleatorio (cada dominio con p=0.3). Con ~400 corridas por vertical se estiman los 16 efectos principales a la vez con una regresión logística jerárquica (intercepto por consulta, efecto por dominio con contracción entre consultas). Es la idea de KernelSHAP: regresión sobre coaliciones.
2) Confirmación: para los ~5 dominios candidatos, A/B aleatorizado 'bloqueado contra control' intercalado en el tiempo; asignación adaptativa tipo thresholding bandit (se muestrea el brazo cuyo intervalo todavía cruza el umbral) y paro con secuencias de confianza válidas en cualquier momento (Howard et al.), hasta que el intervalo excluye 0 o su semiancho baja de 5 puntos.
3) Calibración: los knockouts placebo (dominios que nunca fueron recuperados) dan el piso de ruido y miden cualquier efecto lateral del filtro; Benjamini-Hochberg controla la tasa de falsos descubrimientos (q<0.10) sobre todos los pares dominio-marca.
4) Descomposición en cascada por marca: probabilidad con búsqueda = memoria (brazo a libro cerrado) + resto de la web (todos los dominios bloqueados menos memoria) + contribuciones por dominio, estimadas con la regresión sobre coaliciones como aproximación a los valores de Shapley. Se comprueba que la suma reproduce la probabilidad observada.
5) Radio de fragilidad (botón Quitafuentes): se quitan dominios en orden de contribución hasta que la marca más recomendada cambia con probabilidad posterior de 0.9 o más (Beta-Binomial, prueba secuencial).
6) Matriz de sustitución: quién hereda las citas del dominio bloqueado y de qué tipo es la página pivote.
Se mide el papel del dominio en la distribución, no el de la información: si la misma información entra por otro dominio, eso se ve en la matriz de sustitución y se dice así.

### Que es nuevo

Apuesta de novedad alta. No aparece en ninguna lista de 'Ángulos de proyecto'. Cruza el hueco 4 (citado, recomendado, influencia) y el 11 (atribución para cobro por uso) del frente D, la pregunta abierta 6 del G (memoria contra recuperación, que propone marcas ficticias en sandbox) y un dato del frente E que nadie usó como instrumento: las APIs oficiales aceptan listas de dominios bloqueados.
Trabajos más cercanos: Ahrefs (75 mil marcas; menciones ρ=0.664, backlinks 0.218), correlacional y de un proveedor; Chen y Koudas 2026 ('What Drives AI Citations?'), descomposición observacional de varianza más experimentos controlados de nombre de marca; Tian et al. (AgentGEO), que separa influencia de cita en laboratorio; FORGE y Nestaas et al. (ICLR 2025), que muestran en sandbox o como ataque que una página cambia la recomendación (Nestaas pide como trabajo futuro defensas que atribuyan decisiones a contenidos concretos); C-SEO Bench y GEO-bench, que intervienen sobre rankers abiertos; LIVE-GEO (varianza en la web real); Lily Ray (69 % de los listicles citados no logran la recomendación); el experimento causal del ángulo E.4, que cambia un sitio propio.
Qué agrega: usa un parámetro documentado del motor como intervención aleatorizada en producción, sin publicar ni modificar nada en la web; entrega efectos causales por fuente con intervalos, placebo y FDR; separa memoria de recuperación con marcas reales; y da un índice de fragilidad.
Advertencia para la prueba de novedad: fuera de los reportes existe la línea de 'context attribution' para RAG local (por ejemplo ContextCite, 2024: ablaciones aleatorias del contexto más un modelo lineal disperso; por verificar). Lo nuevo sería llevarla a un motor comercial, a nivel dominio y con un resultado de negocio; hay que confirmar que nadie lo hizo con filtros de dominio.

### Demo en vivo

1) Precalculado: mapa de palancas del vertical 'CRM para startups' (marcas x dominios, efecto en puntos con intervalo, kingmakers resaltados, barras de memoria y recuperación por marca) y los agregados del panel (memoria por tamaño de marca, distribución del radio de fragilidad, dispersión de citado contra causal, resultado de los placebos).
2) En vivo: el público elige un dominio de la lista; el sistema lanza 20 corridas de control y 20 con ese dominio bloqueado, en paralelo. La probabilidad de recomendación de cada marca se actualiza corrida por corrida y el intervalo se cierra (60-90 s, USD 3-5). Se ve qué marca cae, cuál sube y qué dominio hereda las citas.
3) En vivo: un knockout placebo, para mostrar que sin efecto real el intervalo se queda sobre cero.
4) Botón Quitafuentes: se retira el dominio de mayor contribución, después el segundo, hasta que la marca recomendada cambia; se muestra qué fuentes entraron en su lugar y de qué tipo era la página pivote.
5) Si hay tiempo, una categoría que dicte el profesor: 12 corridas con búsqueda y 12 a libro cerrado para ver en vivo la barra de memoria.
Cierre: lista de acción para una marca retadora real (5 fuentes donde está ausente, ordenadas por efecto causal y con tipo de fuente). Respaldo si la API falla: modo repetición con respuestas reales en caché; si el límite de tasa aprieta, 10+10 corridas.

### Mvp 2 semanas

Alcance: Claude como motor principal, 2 verticales en inglés, 10 consultas por vertical, 16 dominios por vertical, ~4,400 corridas (3,800 con búsqueda); réplica en OpenAI sobre 5 consultas solo si la prueba de vida del día 1 pasa.
Semana 1: días 1-2, arnés asíncrono, cola, almacenamiento crudo y prueba de vida del parámetro (criterio de muerte: si blocked_domains no saca el dominio de los resultados, altera el plan de búsqueda o limita la lista a menos de 10, se cambia a OpenAI o Perplexity, o a un diseño con lista permitida); medir el costo real con 20 llamadas antes de lanzar. Días 3-4, extracción de marcas contra un conjunto de oro de 200 respuestas etiquetadas a mano, línea base con búsqueda y a libro cerrado, análisis de potencia. Días 5-7, cribado.
Semana 2: días 8-9, confirmación adaptativa y placebo; días 10-11, estimador, FDR, cascada, radio de fragilidad y sustitución; días 12-13, API, web, Compose y snapshot; día 14, README y ensayo.
Se recorta: Perplexity y Gemini, ablación a nivel de URL, interacciones entre dominios, comparación con la interfaz de consumo, enriquecimiento con Pangram, la asignación adaptativa completa (queda una sola ronda de reasignación) y la serie temporal.

### Extensiones

Réplica completa en OpenAI y Perplexity (ChatGPT genera ~75 % del tráfico referido por IA). Diseño de suficiencia con allowed_domains (¿basta una sola fuente para que recomiende?). Ablación a nivel de URL e interacciones por pares. Corrida semanal con detección de cambios de kingmaker. Auditoría de eficacia de la manipulación: si las páginas con marcadores conocidos (listicles autopromocionales, texto oculto dirigido a LLM, enlaces con prompt precargado) o las fuentes sintéticas y periféricas resultan pivote más que el resto. Reporte de contribución tipo Shapley como método público de atribución para cobro por uso (Reddit, Pay Per Use de Cloudflare). Prueba de independencia entre anuncios y respuestas. Nota técnica o preprint.

### Metricas de exito

Validez: 10 % o menos de knockouts placebo marcados como efecto (tasa nominal); concordancia de signo de 80 % o más y correlación de 0.6 o más entre efectos estimados en dos mitades independientes de corridas; el cribado predice la confirmación (correlación de rangos de 0.5 o más); la suma de memoria, resto de la web y contribuciones reproduce la probabilidad observada con error de 5 puntos o menos.
Resultado: al menos 3 kingmakers por vertical con intervalo que excluye 0, o un nulo bien potenciado (efecto mínimo detectable de 10 puntos o menos); parte de memoria por tamaño de marca; porcentaje de recomendaciones con radio de fragilidad 1 o 2; correlación de Spearman entre citas y contribución causal.
Extracción de marcas: F1 de 0.90 o más contra el conjunto de oro.
Ingeniería: menos de 2 % de trabajos fallidos, knockout en vivo en menos de 90 s, de docker compose up a demo en menos de 5 minutos, costo por efecto certificado reportado.

### Riesgos

- El filtro puede hacer algo más que quitar la fuente (cambiar la reescritura de consultas o el número de resultados) o tener límites de tamaño de lista. Se prueba el día 1 con criterio de muerte y los placebos lo miden; si no dan cero, la interpretación causal se debilita.
- Sustitución: al bloquear un dominio, la misma información puede entrar por otro. Lo que se mide es el papel del dominio en la distribución, no el de la información, y hay que decirlo así.
- La API no es la interfaz de consumo: las conclusiones valen para la pila de búsqueda de cada motor vía API. Se mitiga comparando distribuciones de cita con la interfaz y replicando en un segundo motor.
- Efectos pequeños o muy ruidosos: puede salir 'las recomendaciones son robustas'. Es un resultado válido pero menos vistoso; el análisis de potencia del día 4 decide si el presupuesto se concentra en menos consultas.
- Costo en tokens, porque los resultados de búsqueda entran como entrada y el modelo por defecto razona siempre: tope con max_uses=2, guardia de presupuesto y decisión explícita de André sobre la gama del modelo.
- Deriva del modelo o del índice durante las dos semanas: fijar versión, intercalar control y tratamiento en el tiempo, concentrar el panel en una ventana de 72 horas y repetir la línea base al final.
- Canonicalización de marcas: los errores de alias inflan el ruido; revisar a mano las 20 marcas principales de cada categoría.
- Doble uso: un mapa de dominios pivote también le sirve a quien quiere sembrar contenido. El sistema solo mide, no genera ni publica contenido; se publican agregados y las fuentes de usuarios se marcan como 'participación con divulgación'.
- Riesgo de novedad: la técnica de ablación existe en la literatura de atribución de contexto; hay que correr la prueba de novedad antes de presentarlo como inédito.

### Conexion narrativa

Es la frase de Kan hecha instrumento: el producto no decide, decide la distribución, y en un motor de respuesta la distribución es estar en la memoria del modelo o en las dos o tres fuentes de terceros que sostienen su respuesta. Bernays hablaba de un 'gobierno invisible'; aquí se le pone nombre y tamaño: los kingmakers de cada categoría. La demo muestra la tesis en un minuto: se apaga una fuente y la IA recomienda a otro. El puente con el internet muerto es doble: cuando el motor recomienda lo mismo con o sin fuentes es una máquina repitiéndose, y si la fuente decisiva es un listicle autopromocional o una granja de contenido, una sola página sintética gobierna la decisión de compra (lo que FORGE mostró en laboratorio y la gala 3-15 de CCTV mostró en China). Eso explica por qué la presión por vender llena la web de ese tipo de páginas.

### Costo estimado

MVP: USD 250 a 450; tope sugerido USD 600 (USD 800 con la réplica en un segundo motor). Búsquedas de Claude: ~7,600 (USD ~76). Tokens de 3,800 corridas con búsqueda: unos USD 45-75 con claude-haiku-5-5, USD 150-230 con claude-sonnet-5-5 y USD 300-450 con claude-opus-5-5. Réplica en OpenAI (500 llamadas a USD 0.02-0.05): USD 10-25. Extracción de marcas con un modelo pequeño: USD 15-30. Panel de consultas (Serper, DataForSEO): menos de USD 10. Demo y ensayos: USD 30-50. Son estimaciones gruesas: conviene medir el costo real con 20 llamadas de prueba antes de lanzar el panel. Infraestructura: Docker local; VPS opcional de USD 10-20 al mes.

## Prueba de novedad (revisor independiente)

### Veredicto

nueva_con_matices

### Trabajos mas cercanos

- **nombre**: Search-Time Data Contamination (Han, Mankikar, Michael y Wang, Scale AI; arXiv ago 2025, NeurIPS 2025); **tipo**: paper; **url**: https://arxiv.org/abs/2508.13180; **que_hace**: Usa los filtros de dominio de la API de Perplexity (Sonar Pro, Sonar Reasoning Pro y Deep Research, mayo-junio 2025) como ablación en un motor en producción. Compara cinco condiciones: por defecto, sin búsqueda (lista permitida vacía), huggingface.co bloqueado, solo huggingface.co permitido y corte por fecha. Al bloquear HF, la exactitud en el subconjunto contaminado cae ~15 %.; **diferencia_con_la_nuestra**: Es el precedente directo del instrumento. Ya usa bloqueo, lista permitida (suficiencia) y brazo sin búsqueda en una API comercial, así que la frase 'un dato que nadie usó como instrumento' es falsa y hay que citarlo. Lo que no hace: bloquea un solo dominio fijado de antemano, sin aleatorizar coaliciones; mide la exactitud en benchmarks y no recomendaciones de marca; no estima efectos por dominio con intervalos, placebo ni FDR; no reporta el número de corridas por condición.
- **nombre**: ContextCite (Cohen-Wang, Shah, Georgiev y Madry, 2024) y sucesores: AttriBoT, SelfCite, ARC-JSD; **tipo**: paper; **url**: https://arxiv.org/abs/2409.00729; **que_hace**: Atribución de contexto: ablaciones aleatorias de fragmentos del contexto y un modelo lineal disperso que predice el efecto sobre la generación. Es exactamente la 'regresión sobre coaliciones' del cribado de Quitafuentes. AttriBoT (https://arxiv.org/abs/2411.15102) aproxima leave-one-out de forma eficiente. Hay código abierto (MadryLab/context-cite).; **diferencia_con_la_nuestra**: Opera sobre un contexto que el investigador controla (RAG local, a nivel de oración o pasaje) y mide la probabilidad de los tokens. No interviene en la recuperación de un motor comercial de caja negra, ni a nivel de dominio, ni sobre un resultado binario de negocio con muestreo estocástico. El estimador de Quitafuentes es ContextCite (o KernelSHAP) aplicado a otra unidad: no se debe presentar como método nuevo.
- **nombre**: MaxShapley: Towards Incentive-compatible Generative Search with Fair Context Attribution (Patel, Zhou y Fanti, dic 2025); **tipo**: paper; **url**: https://arxiv.org/abs/2512.05958; **que_hace**: Algoritmo tipo Shapley, en tiempo polinomial, para atribuir y compensar a los proveedores de contenido según su contribución a respuestas de búsqueda generativa. Pide solo acceso de caja negra y lo motiva con la atribución por terceros. Código abierto y demo en fair-search.com.; **diferencia_con_la_nuestra**: Cubre de lleno el usuario 2 (cobro por uso con contribución tipo Shapley), pero en un pipeline RAG propio con datasets de QA (HotPotQA, MuSiQue, MS MARCO) y documentos ya recuperados. No interviene en la recuperación de un motor en producción ni mide recomendaciones de marca. El 'reporte de contribución tipo Shapley para cobro por uso' de las extensiones ya tiene un antecedente académico directo.
- **nombre**: RAGE Against the Machine (Rorseth et al., 2024) y CC-GSEO-Bench (Chen et al., sep 2025); **tipo**: paper; **url**: https://arxiv.org/abs/2405.13000; **que_hace**: RAGE busca el subconjunto mínimo de fuentes recuperadas cuya eliminación cambia la respuesta, que es el concepto del 'radio de fragilidad'. CC-GSEO-Bench (https://arxiv.org/abs/2509.05607) define el 'Causal Impact' de un artículo fuente quitándolo del contexto con todo lo demás fijo y comparando las respuestas con un juez.; **diferencia_con_la_nuestra**: Los dos trabajan en un simulador offline (CC-GSEO usa gpt-oss-120b con contextos en caché) o sobre un RAG propio, con eliminación determinista de documentos. Ninguno trabaja en producción, a nivel dominio, con repetición estocástica ni sobre marcas. El botón Quitafuentes es la versión 'en producción y con prueba secuencial' de RAGE, no un concepto nuevo.
- **nombre**: Chen y Koudas, What Drives AI Citations? (oct 2026); **tipo**: paper; **url**: https://arxiv.org/abs/2610.15033; **que_hace**: 158,099 respuestas y 468,037 citas. Reproduce las preguntas en las APIs y ve que la recuperación explica 32 % de la variación de qué páginas se citan dentro de un sitio, contra 2.8 % de las propiedades de la página. También hace experimentos controlados con nombres de marca (mostrados u ocultos) sin búsqueda. Libera datos y código.; **diferencia_con_la_nuestra**: Leí el texto: no usa filtros de dominio y no bloquea fuentes. Los propios autores dicen 'The results are associations'. Explica la citación, no la recomendación causada por cada dominio. Quitafuentes respondería la pregunta causal que este paper deja abierta, sobre la misma pila de API.
- **nombre**: Graphite, Parametric Knowledge Optimization (oct 2026); Monaco, Lenti y Pierri, The Popular Get More Popular (nov 2026); Ibrahim y Zaki, AI Provider Recommendations (sep 2026); **tipo**: reporte; **url**: https://graphite.io/five-percent/research/parametric-knowledge-optimization; **que_hace**: Graphite comparó las mismas preguntas con búsqueda apagada y prendida (3,115 pares entidad-pregunta, ChatGPT, más dos réplicas, una por API). La visibilidad paramétrica predice la visibilidad con búsqueda en todos los niveles. Monaco et al. (https://arxiv.org/abs/2611.07614) miden un sesgo de popularidad de marca que 'ya está en la memoria paramétrica' y que la recuperación no corrige. Ibrahim y Zaki (https://arxiv.org/abs/2609.18341) usan brazos con y sin búsqueda.; **diferencia_con_la_nuestra**: El brazo de memoria (libro cerrado contra búsqueda) ya existe y H2 está parcialmente contestada de forma observacional. Lo que no existe es la descomposición en tres partes con un brazo de 'resto de la web' (los dominios principales bloqueados) y contribuciones por dominio. H2 debe presentarse como réplica causal, no como hallazgo nuevo.
- **nombre**: CITECHOICE: A Causal Audit of How Document Presentation Redistributes Citation Credit (Selvam y Ghosh, sep 2026) y Sielinski, Quantifying Uncertainty in AI Visibility (mar 2026); **tipo**: paper; **url**: https://arxiv.org/abs/2609.15164; **que_hace**: CITECHOICE hace una auditoría causal preregistrada: reproduce transcripciones congeladas de búsqueda agéntica, cruza orden y formato con IC y ajuste de Holm, y mide un piso de ruido (15 % de las decisiones binarias cambian al volver a decodificar). Sielinski (https://arxiv.org/abs/2603.08924) trata la visibilidad por dominio como estimador, con IC bootstrap sobre muestreo repetido en Perplexity, SearchGPT y Gemini.; **diferencia_con_la_nuestra**: Ya hay estándar de 'intervalos y piso de ruido' en auditorías de motores, así que eso no es diferenciador. CITECHOICE interviene sobre la presentación dentro de una transcripción congelada, no sobre qué fuentes recupera el motor en vivo, y su resultado es la cita, no la recomendación.
- **nombre**: Herramientas comerciales de 'influencia de fuentes': Evertune, Brandlight, Writesonic Source Intelligence, Airfleet (lift sobre 371K respuestas) y ProRata/Gist (atribución por afirmación); **tipo**: producto; **url**: https://www.airfleet.co/blog/ai-source-influence-research/; **que_hace**: Prometen mostrar qué dominios o editores 'influyen' en las respuestas. Airfleet calcula el 'lift' de mención cuando un dominio aparece citado. ProRata dice cuantificar la contribución de cada fuente por afirmación y repartir ingresos en proporción, con un algoritmo propietario. Cloudflare Pay Per Use paga por usos que reporta el comprador.; **diferencia_con_la_nuestra**: Ninguno publica un método contrafactual. Los que se pueden ver son coocurrencias (correlación). El de ProRata es propietario, no verificado y corre dentro de su propio motor (Gist), no auditando a terceros. Puede haber pruebas internas no publicadas: es el principal riesgo de que 'ya exista' sin que se vea.

### Que agrega la nuestra

Ninguna pieza suelta es nueva: la regresión sobre coaliciones es ContextCite/KernelSHAP; la atribución tipo Shapley para pagar a editores es MaxShapley; quitar fuentes para ver si cambia la respuesta es RAGE y CC-GSEO-Bench; el brazo sin búsqueda está en Graphite e Ibrahim y Zaki; y los filtros de dominio de una API comercial como ablación ya los usó Search-Time Data Contamination (Perplexity, 2025, un solo dominio y la exactitud como resultado). Lo que no encontré en ninguna vía es la combinación. Lo nuevo de verdad es:
(1) Usar los filtros de dominio como aleatorización por coaliciones, no como un bloqueo único, sobre un motor en producción de caja negra. Eso da efectos por dominio y su suma, no solo 'con o sin X'.
(2) Un resultado de negocio: la probabilidad de que cada marca sea recomendada, distinta de la cita. Ese es el hueco que señalan Chen y Koudas ('associations'), la encuesta crítica de Martinez (2607.14035: ninguna técnica muestra efecto causal estable en producción) y el position paper de Wen et al. (2606.12439), que pide 'black-box auditing of material influence'.
(3) Validar el instrumento: knockouts placebo, tasa de fuga del filtro y efecto del filtro sobre la reescritura de consultas. En el foro de OpenAI hay un reporte de 13 fugas en 213 casos con blocked_domains; nadie lo ha medido en serio.
(4) La matriz de sustitución observada (qué dominios entran en lugar de los bloqueados), que los trabajos de laboratorio no pueden ver.
(5) H3 y H4 en versión causal: cuánto difieren 'citar' y 'causar', y el efecto del listicle propio contra los competidores. Están planteadas como correlación (Lily Ray, Airfleet, Ranqo) y nadie las ha medido con intervención.
(6) El radio de fragilidad medido en producción, con prueba secuencial en lugar de búsqueda determinista.

### Como reformular para ser mas nueva

1) Cambiar la afirmación de novedad: citar Search-Time Data Contamination como precedente del instrumento y presentar Quitafuentes como 'ContextCite/MaxShapley para motores de respuesta comerciales: atribución contrafactual a nivel dominio con los filtros oficiales de la API como aleatorización'. Así gana credibilidad en lugar de perderla en la defensa.
2) Volver contribución explícita la validación del instrumento, que es barata y nadie la tiene. Día 1: tasa de fuga del filtro (por motor y por versión de la herramienta, sobre todo web_search_20260209 con filtrado dinámico), efecto del filtro sobre las sub-consultas y el número de resultados, y placebos. Es publicable aunque los efectos salgan pequeños.
3) Agregar un ángulo económico que nadie ha medido: comparar el reparto de pago 'por citas' (como Pay Per Use, Perplexity o ProRata) con el reparto 'por contribución causal' en el mismo panel. La cifra final sería qué porcentaje del pago se asigna mal si se paga por cita. Conecta los usuarios 2 y 3, usa los datos que ya se generan y es la pregunta que MaxShapley deja abierta para motores reales.
4) Presentar H2 como réplica causal de Graphite, Monaco et al. e Ibrahim y Zaki, y poner el acento en la cascada de tres partes (memoria, resto de la web y dominios clave), que sí es nueva.
5) Réplica entre motores al menos en una submuestra: Claude (blocked_domains), OpenAI (filters.blocked_domains) y Gemini vía Vertex AI, que sí tiene exclude_domains en Grounding with Google Search (eso corrige el supuesto de la idea). Si el mismo dominio resulta kingmaker en un motor y no en otro, es un hallazgo vistoso.
6) Para no volverlo inviable: en el MVP, un solo vertical con el panel completo y el segundo solo con el cribado; quitar la asignación adaptativa tipo bandit (basta un A/B de tamaño fijo con IC y BH); y validar el estimador de coaliciones contra leave-one-out exacto en 3 consultas como verificación interna.

### Confianza

media

### Limitaciones de la busqueda

Vías usadas: WebSearch (unas 20 búsquedas, varias en modo extendido), la API de arXiv (unas 20 consultas antes de recibir HTTP 429), OpenAlex (6 búsquedas y abstracts por DOI), GitHub (búsqueda de repos con límite de tasa y búsqueda de código 'blocked_domains brand' sin resultados) y la API de datasets de Hugging Face. Probé más de 12 formulaciones en inglés: domain blocking/ablation, source attribution generative search, counterfactual generative engine, context attribution web search agents, Shapley RAG/generative search, leave-one-out RAG source, memory vs retrieval brand, black-box material influence, incrementality/holdout AI visibility, allowed_domains/search_domain_filter experiments y fragility/minimal removal.
Lo que no pude cubrir:
(a) Scholar Gateway no lo intenté, porque la corrida previa dio ACCESS_DENIED, y Semantic Scholar tampoco.
(b) Search Engine Land respondió 403; el artículo de Yaseen (sep 2026) lo leí solo por fragmentos.
(c) De Search-Time Data Contamination no confirmé el nombre exacto del parámetro ni el número de corridas. De Monaco et al., Graphite y CITECHOICE leí solo el abstract o un resumen.
(d) Los métodos internos de Evertune, Brandlight, Profound, Peec y ProRata no son públicos: alguno podría correr ablaciones internas sin publicarlas.
(e) No busqué literatura ni patentes en chino ni en otros idiomas, ni preprints de los últimos días que OpenAlex o arXiv todavía no indexan.
(f) La búsqueda de GitHub con varias palabras devolvió casi nada por la forma de coincidencia de gh; puede haber repos personales sin descripción.

## Revisión de factibilidad (revisor independiente)

### Factible en 2 semanas

si_con_recortes

### Ruta critica

- Día 0 (mié 25 nov, hoy, 1-2 h). Pedir al profesor la autorización del tema con un párrafo y confirmar la fecha exacta del final. Si el final es el lunes 7 de diciembre solo quedan 11 días útiles. Crear el repo público con LICENSE MIT, .gitignore y .env.example, y poner un tope de gasto mensual en la consola de Anthropic.
- Día 1 (jue 26). Prueba de vida; si falla, no se sigue. Un script asyncio mínimo corre 2 consultas con 15 corridas de control, 15 con el dominio más citado bloqueado y 15 con un dominio placebo, en claude-haiku-5-5 con web_search_20250305 (sin filtrado dinámico), max_uses=2 y user_location=US. Se agregan 10 corridas en Sonnet 5.5 y 10 en OpenAI con filters.blocked_domains. Medir: (a) fuga, es decir, el dominio bloqueado aparece en resultados o citas (tiene que ser 0); (b) número de resultados por búsqueda; (c) texto de las consultas de búsqueda que genera el modelo en cada brazo; (d) tasa de corridas que sí buscan; (e) tokens, USD y latencia reales por corrida. Criterio de muerte: si hay fuga, si el placebo cambia las consultas o el número de resultados, o si el modelo busca menos del 80 % de las veces, se cambia a un diseño con allowed_domains o a OpenAI. Costo aproximado: USD 5.
- Día 2 (vie 27). Panel de consultas con autocomplete y People Also Ask de Serper (entra en las 2,500 gratis) más curaduría a mano: 2 verticales × 6 consultas. Esquema de Postgres: runs crudos en JSONB y tablas derivadas results, citations y brand_mentions. Runner con asyncio, semáforo, reintentos con backoff, llave de idempotencia y guardia de presupuesto; cola en Redis Streams. Línea base de 40 corridas por consulta (480 corridas, ~USD 11).
- Día 3 (sáb 28). Extractor de marcas con Haiku 5.5, salida estructurada y tabla de alias. Normalización de URL a dominio registrable con tldextract y regex. Etiquetar a mano 150-200 respuestas (3-4 h) y medir el F1. Con la línea base se eligen 16 dominios reales y 4 placebo (dominios que nunca se recuperan) por vertical.
- Día 4 (dom 29). Análisis de potencia con las probabilidades observadas. Escribir PREREGISTRO.md y hacer commit ANTES de lanzar el cribado: qué cuenta como 'recomendada', pares elegibles con p entre 0.1 y 0.9, N, la prueba, BH con q=0.10 y H1-H4 operacionalizadas. Lanzar el cribado: 200 corridas por consulta con cada uno de los 20 dominios bloqueado con p=0.3 (2,400 corridas), más 30 corridas a libro cerrado y 30 con todo bloqueado por consulta. Todo intercalado y dentro de una ventana de 48 h o menos (~USD 65).
- Día 5 (lun 30). Estimador v1: modelo lineal de probabilidad o logística por consulta con errores robustos, los placebos como distribución nula empírica y BH. pytest con fixtures de respuestas reales grabadas. Elegir 3-5 candidatos por vertical.
- Día 6 (mar 1 dic). Confirmación A/B con N fijo: ~100 contra 100 por candidato, intercalados (~2,000 corridas en Haiku, ~USD 45). Réplica de los 3-4 mejores en Sonnet 5.5 (~700 corridas, ~USD 80). En paralelo: descargar las páginas pivote con ThreadPoolExecutor y trafilatura, respetando robots.txt y sin tocar reddit.com, y clasificarlas por reglas (regex de afiliados, dominio igual a marca, UGC por dominio).
- Día 7 (mié 2). Colchón y punto de control. Si no aparecen efectos, el relato pasa a 'nulo bien potenciado y la memoria domina' y el presupuesto se concentra en menos pares. La réplica en OpenAI (2-3 consultas, ~400 llamadas) solo se hace si pasó la prueba del día 1.
- Día 8 (jue 3). Cascada por marca: memoria, resto de la web y dominios, con la comprobación de que la suma reproduce lo observado. Matriz de sustitución. Quitafuentes precalculado: se quitan de forma acumulada los dominios top-1 a top-5, con 40 corridas por paso, en 3 consultas (~600 corridas, ~USD 13).
- Día 9 (vie 4). API en FastAPI: endpoints de tablas, POST /knockout con progreso por SSE y modo replay que reproduce corridas reales grabadas con su latencia real.
- Día 10 (sáb 5). Web de una sola página: mapa de palancas (heatmap marca × dominio con IC), barras de cascada, knockout en vivo y curva Quitafuentes. Sin framework pesado: HTML con una librería de gráficas servida por la propia API.
- Día 11 (dom 6). Docker Compose final con perfiles demo y live. Snapshot de tablas derivadas de menos de 50 MB, sin encrypted_content ni texto de páginas. Probar 'make demo' en otra máquina desde un clon limpio, en menos de 5 minutos. README corto y GitHub Actions (ruff, pytest, docker build). Si el final es el lunes 7, el proyecto se congela aquí.
- Día 12 (lun 7). Repetir la línea base para medir deriva (480 corridas). Veredicto de H1-H4. Secciones de limitaciones, ética y corrección en el README. Opcional: VPS en modo replay.
- Día 13 (mar 8). Tres ensayos cronometrados. Simulacro de falla: sin red, se pasa a replay. Diagrama de arquitectura y lista de lo que fue difícil.
- Día 14 (mié 9). Colchón. Tag v1.0 y release con el snapshot.

### Recortes recomendados

- Usar 6 consultas por vertical en vez de 10, con más corridas por consulta. Con 40 corridas por consulta en el cribado el efecto mínimo detectable es de ~35 puntos por par; con 200 baja a ~22 puntos. La potencia importa más que la amplitud.
- Correr el panel en claude-haiku-5-5. Cuesta ~USD 0.02 por corrida, y casi todo es la tarifa de búsqueda (USD 10 por mil). Sonnet 5.5 queda solo para replicar los kingmakers y Opus 5.5 para un chequeo de 100-200 corridas. Es una decisión de André, y hay que decir que el 'motor' medido es la pila de búsqueda de Claude vía API con ese modelo.
- Usar web_search_20250305, la versión básica, o allowed_callers=['direct']. Con el filtrado dinámico (20260209) el modelo filtra los resultados con código antes de leerlos: lo recuperado deja de ser lo leído, y suben la varianza y la latencia.
- Quitar el thresholding bandit y las secuencias de confianza válidas en cualquier momento. Queda una confirmación A/B de N fijo calculado con potencia, con intervalos de Newcombe o Wilson y BH. Es más fácil de defender en vivo y no rompe los intervalos.
- Quitar la regresión logística jerárquica bayesiana. Queda un modelo por consulta (MPL o logística con errores robustos en statsmodels) y, si sobra tiempo, un modelo con intercepto aleatorio.
- Llamar a la 'descomposición tipo Shapley' por lo que es: descomposición aditiva por regresión sobre coaliciones, una aproximación lineal sin interacciones.
- El controller de lazo cerrado se reduce a una sola ronda de reasignación hecha con un script.
- Reformular H1. A nivel de par no se puede probar 10 puntos con este N. Se prueba en agregado: la distribución de efectos de los dominios reales comparada con la de los placebos, estimando la proporción de efectos no nulos (pi0 de Storey).
- H4 (paradoja del listicle) queda como exploratoria: no está garantizado que haya suficientes listicles entre los 16 dominios.
- El detector de IA y Pangram salen del MVP. No los necesita ninguna de H1-H3. Si sobra tiempo, desklib v1.01 (MIT, 1.74 GB, corre en CPU) sobre ~30 páginas, como señal secundaria.
- Common Crawl ranks: no descargar los 2.37 GiB. El archivo viene ordenado por harmonic centrality, así que basta con 'curl | gunzip | head -n 2000000 | grep' para los ~50 dominios. Tranco (9.7 MB) y la CrUX API bastan como tamaño de marca.
- Fuera del MVP: Perplexity, Gemini, cloro y la ablación por URL. La réplica en OpenAI se limita a 2-3 consultas.
- Pasar de 5 servicios a 4: api y worker comparten imagen y la web se sirve como estática desde la API. Redis (o Valkey) se queda porque cubre las colas y el rate limiter del curso.
- En la demo, cambiar 'el público elige cualquier dominio' por 'elige una de 4 tarjetas' (3 kingmakers validados y 1 placebo). Quitar el 'vertical que dicte el profesor': sin tabla de alias, la extracción falla.
- Lo mínimo que impresiona: el mapa de palancas precalculado, un knockout en vivo de 30+30 corridas en menos de 60 s junto a un placebo, y la curva Quitafuentes precalculada con un solo paso en vivo.

### Costo estimado usd

Central, con Haiku 5.5 como motor del panel: ~USD 330. Rango USD 250-500; tope sugerido USD 600.

Supuestos medidos en la documentación:
- Búsqueda: USD 10 por cada 1,000.
- Haiku 5.5: USD 0.10 / 0.50 por M de tokens. Sonnet 5.5: 2 / 10. Opus 5.5: 4 / 20.
- Batch: 50 % de descuento en tokens.

Supuesto por verificar el día 1: 10-40k tokens de entrada y 1-3k de salida por corrida con hasta 2 búsquedas. Con eso, una corrida cuesta ~USD 0.022 en Haiku, ~0.115 en Sonnet y ~0.22 en Opus.

Desglose:
- Prueba de vida: 5-7.
- Líneas base inicial y final (960 corridas): 22.
- Cribado (2,400): 53.
- Libro cerrado y todo bloqueado (720): 9.
- Confirmación en Haiku (2,000): 44.
- Réplica en Sonnet (700): 80.
- Chequeo en Opus (200): 44.
- Quitafuentes (600): 13.
- Réplica en OpenAI (~400 llamadas a USD 10 por mil más tokens): 15-30.
- Extracción de marcas y clasificación de páginas con Haiku: 3-5.
- Serper: 0 (tier gratis de 2,500).
- DataForSEO: menos de 1 (usa saldo existente; si no hay, la recarga mínima es de 50).
- Demo y ensayos (15 knockouts de 60 corridas en Haiku): ~20; si son en Sonnet, ~100.
- Hosting: 0 en local; VPS de USD 5-10 por un mes para el modo replay.
- Opcional, Pangram sobre 30 páginas: ~20-25.

Si todo el panel se corre en Sonnet 5.5 el total sube a ~USD 800-1,000, y en Opus 5.5 a ~1,500 o más. La estimación de la idea para Haiku (USD 45-75 en tokens) usa precios viejos: con Haiku 5.5 los tokens cuestan ~USD 15 y domina la tarifa de búsqueda. En cambio, su cifra para Sonnet (150-230) parece baja si cada corrida mete más de 25k tokens de resultados. Hay que medirlo el día 1.

### Riesgos tecnicos

- La semántica del filtro no está documentada. Ni Anthropic ni OpenAI dicen si blocked_domains filtra antes de recuperar (y rellena con otros resultados) o después (y quedan menos resultados), ni si el modelo ve la lista y cambia sus consultas. La doc de Claude solo dice que una lista larga puede dar request_too_large. Mitigación: el día 1 se miden el número de resultados y el texto de las consultas por brazo, y el placebo detecta cualquier efecto lateral del filtro. Si hay diferencias, se reporta el efecto como 'quitar el dominio y su huella en el plan de búsqueda'.
- Fugas del filtro. En el foro de OpenAI (mayo 2026) un usuario reportó dominios bloqueados en sources en 13 de 213 casos, y en otras corridas entre 5 y 65. Nadie lo reprodujo y OpenAI no lo confirmó. Mitigación: verificar el cumplimiento en cada corrida; analizar por intención de tratar y reportar la tasa de fuga por motor.
- No se puede forzar la búsqueda. En Opus 5.5 y Sonnet 5.5, tool_choice de tipo any o tool devuelve 400, así que el modelo decide si busca. Mitigación: system prompt fijo que pide buscar; registrar cuántas búsquedas hace cada corrida; analizar por intención de tratar sin condicionar a que haya buscado (eso sesgaría el resultado); reportar la tasa de búsqueda por brazo.
- Potencia. El resultado es binario y muy ruidoso. Con 200 corridas por consulta y bloqueo con p=0.3, el error estándar por dominio es ~1.09/sqrt(N): con N=200 es ~7.7 puntos y el efecto mínimo detectable ~22 puntos. En vivo, 20+20 corridas dan IC de ±30 puntos. Mitigación: menos consultas con más corridas, pares con p entre 0.1 y 0.9, prueba agregada contra placebos y aceptar un nulo bien potenciado como resultado.
- Techo de las marcas grandes. Si una marca sale en el 95 % de las respuestas no tiene margen para moverse. Eso se va a leer como 'memoria' cuando en parte es solo saturación. Hay que decirlo.
- Definir qué es 'recomendada' (mencionada, en el top 3 o la primera) y canonicalizar alias. Los errores de extracción meten ruido y pueden crear efectos falsos si el bloqueo cambia el formato de la respuesta. Mitigación: preregistro, conjunto de oro de 150-200, F1 de 0.90 o más y revisión a mano de las 20 marcas principales.
- Deriva del índice de búsqueda y del modelo. Mitigación: intercalar control y tratamiento en el mismo lote, ventana de 48-72 h, línea base al inicio y al final, y user_location fijo. En OpenAI existe external_web_access=false (solo caché), que reduce la deriva del índice.
- Sustitución. La misma información puede entrar por otro dominio, así que se mide el papel del dominio en la distribución y no el del contenido. Por eso la matriz de sustitución es descriptiva.
- La API no es la interfaz de consumo. Las conclusiones valen para la pila de búsqueda de la API con un modelo concreto (Haiku o Sonnet 5.5), no para claude.ai ni para ChatGPT.
- Aparato estadístico sobredimensionado para una persona en 14 días: bandit, secuencias de confianza, modelo jerárquico y Shapley. El riesgo es tener bugs que no se detectan y no poder explicarlo en vivo. Mitigación: los recortes ya listados y pruebas con datos simulados SOLO dentro de los tests, para validar que el estimador recupera un efecto conocido.
- Límites de tasa. La búsqueda web tiene un límite por organización (se ve en la consola, no lo verifiqué) y la Batch API la frena. Con concurrencia de 10-20 y ~15 s por corrida salen ~40-80 corridas por minuto: el panel cabe en horas. Para la demo, probar el día 9 que 60 corridas en paralelo terminan en menos de 60 s.
- Volumen y snapshot. Un JSON crudo con encrypted_content puede pesar 50-200 KB, así que 6,000 corridas suman ~1 GB en Postgres. Eso no va al repo: se exportan solo las tablas derivadas (<50 MB; GitHub limita a 100 MB por archivo).
- Dependencias de la demo en vivo: red del salón, llaves y cuota. Respaldo: replay de corridas reales grabadas, hotspot propio y un video de 60 s.

### Riesgos legales y de terminos

- Mostrar respuestas de Claude. La doc del web search exige que 'cuando se muestren salidas de la API a usuarios finales se incluyan citas a la fuente original'. Mitigación: la web siempre muestra las URL citadas junto a cada respuesta.
- Términos comerciales de Anthropic (vigentes desde el 17 jun 2025). El cliente es dueño de los Outputs y puede publicarlos, pero no puede hacer ingeniería inversa ni duplicar los Servicios. Riesgo bajo-medio de lectura ambigua. Mitigación: presentarlo como auditoría de caja negra con un parámetro documentado; no reconstruir el índice ni extraer prompts del sistema; no publicar encrypted_content (además no sirve fuera de la API).
- Copyright de terceros. Las páginas pivote descargadas con httpx y trafilatura, y los cited_text, son contenido ajeno. Mitigación: el repo guarda URL, hash, etiqueta y como máximo un fragmento corto; nunca texto completo. Respetar robots.txt, usar un User-Agent identificable y limitar la tasa.
- Reddit. Su política exige aprobación para acceso automatizado y tiene demandas contra scrapers. Mitigación: bloquear reddit.com en la API de Claude está bien porque no toca Reddit. No descargar páginas de Reddit: se clasifican como UGC solo por el dominio.
- Difamación o trade libel. Llamar a un dominio real 'granja', 'spam', 'contenido IA' o 'recomendación fabricada' es el riesgo más serio. Mitigación: solo etiquetas objetivas y reproducibles ('el dominio coincide con la marca X', 'contiene parámetros de afiliado', 'contenido de usuarios'); puntajes de detector como 'probabilidad según el detector X con FPR Y', nunca 'es IA'; 'radio de fragilidad 1' en lugar de 'fabricada'; agregar por tipo; no publicar listas nominales peyorativas de sitios pequeños; dar en el README un proceso de corrección y retiro.
- Términos de Serper y DataForSEO. Prohíben redistribuir sus datos crudos. Mitigación: solo se publica la lista final de consultas, que es texto propio, y métricas derivadas.
- Licencias de rankings. Tranco agrega fuentes con licencias mixtas (Cloudflare Radar es CC BY-NC) y Common Crawl tiene ToU con indemnización. Mitigación: no redistribuir las listas; el repo trae un script que las descarga y solo los ranks de ~50 dominios, con atribución.
- Marcas registradas. Nombrar marcas en análisis comparativo es uso nominativo. No usar logotipos.
- Doble uso. Un mapa de kingmakers también le sirve a quien quiere sembrar contenido. Mitigación: el sistema solo mide; nota ética; publicar agregados; recomendar únicamente vías legítimas (PR, reseñas reales, participación con divulgación).
- Secretos en un repo público. Mitigación: .env fuera de git, push protection y secret scanning en GitHub. El modo live de un despliegue público se protege con token y un tope de gasto del lado del servidor (si no, cualquiera quema el presupuesto); lo público queda en modo replay.
- Licencias de dependencias. Redis 8 tiene triple licencia (RSALv2, SSPL y AGPLv3; la API de GitHub da NOASSERTION). Usar la imagen no cambia la licencia del repo, pero Valkey (BSD-3) evita la discusión. trafilatura es Apache-2.0, tldextract BSD-3, httpx BSD-3 y FastAPI MIT: todo compatible con MIT.
- Autorización del profesor. Es requisito y está pendiente. Si la niega después del día 3 se pierde ~25 % de la ventana. Pedirla hoy.

### Mapeo al curso

- Pipelines de datos: crudo, luego derivado y luego estimado (runs JSONB, después results, citations y brand_mentions, al final effects). Idempotencia por llave (motor, modelo, prompt, máscara, réplica) y reprocesamiento sin volver a llamar a la API.
- Terminal y bash: Makefile (make demo, make panel), jq para inspeccionar respuestas, y streaming de los ranks de Common Crawl con 'curl | gunzip | head | grep -F -f dominios.txt' sin bajar los 2.37 GiB.
- Regex: normalizar URL a dominio registrable (con tldextract como lista de sufijos), invertir notación (com.g2 a g2.com) en los ranks de CC, detectar parámetros de afiliado ([?&](ref|aff|affid|tag|via|utm_source)=) y casar alias de marca con límites de palabra.
- Git y GitHub: repo público con PR por módulo, GitHub Actions (ruff, pytest, docker build), PREREGISTRO.md commiteado antes del cribado como evidencia del proceso, tags y release con el snapshot.
- Contenedores: Docker Compose con postgres, redis o valkey, api y worker (una imagen multi-stage) y web estática; healthchecks, volúmenes y perfiles demo/live.
- Python profesional: uv y pyproject, Pydantic para modelar respuestas de la API y la config (12-factor con .env), logging estructurado por corrida, patrón repositorio sobre Postgres, pytest con fixtures de respuestas reales grabadas.
- APIs: Anthropic Messages con la herramienta de servidor web_search (blocked_domains); OpenAI Responses con filters y sources; Serper; DataForSEO; CrUX API; la API propia en FastAPI con SSE.
- Concurrencia: asyncio con AsyncAnthropic o httpx y semáforo en el runner y en el knockout en vivo; threading (ThreadPoolExecutor) para bajar páginas pivote con trafilatura, que es síncrono; multiprocessing para bootstrap y permutaciones de placebo, que son CPU-bound, y para parsear rangos.
- Arquitectura de sistemas: cola en Redis Streams con consumer groups y reintentos; token bucket en Redis por proveedor; guardia de presupuesto como circuit breaker; caché o replay de respuestas; Postgres JSONB más tablas relacionales; backpressure en el knockout.
- Arquitectura de computadoras: decidir entre streaming y cargar en memoria (2.37 GiB comprimidos de ranks) y saber cuándo el cuello de botella es I/O (llamadas a la API) o CPU (bootstrap).

### Plan de demo en vivo

La demo dura 8-10 minutos y no muestra código.

1) Gancho (30 s). Se pregunta en vivo 'best CRM for startups' y se ve la respuesta con sus citas.

2) Precalculado (2 min):
- Mapa de palancas: heatmap marca × dominio con el efecto en puntos e IC; kingmakers resaltados y placebos en gris.
- Cascada por marca: memoria, resto de la web y dominios.
- Dispersión entre veces citado y efecto causal (H3).
- Histograma de efectos reales contra placebos (H1 agregado).

3) Knockout en vivo (60 s o menos, ~USD 1.3 en Haiku 5.5). El público elige una de 4 tarjetas: 3 kingmakers validados y 1 placebo, sin decir cuál es el placebo. Se lanzan 30 corridas de control y 30 con el dominio bloqueado en paralelo, y por SSE se actualizan las barras de cada marca con IC de Wilson. Al lado aparece la estimación del panel (n≈200) como referencia. Hay que decirlo en voz alta: lo que corre en vivo es una réplica con IC de ±25 puntos; la evidencia es el panel. Después se revela si era el placebo y se muestra qué dominio heredó las citas.

4) Quitafuentes (1 min). Curva precalculada de la probabilidad del líder al quitar los dominios top-1 a top-5. En vivo solo se corre el paso que tumba al líder y se muestra el tipo de página pivote con etiqueta objetiva.

5) Cierre (1 min). Lista de acción para una marca retadora: 5 fuentes donde no aparece, ordenadas por efecto con su IC.

6) Arquitectura y 'qué fue difícil' (2 min), con un solo diagrama: validar que el filtro hace lo que dice, la potencia estadística, el no determinismo y la canonicalización de marcas.

Respaldo: modo replay con corridas reales grabadas y etiquetadas 'repetición', video de 60 s y hotspot propio. El tope de gasto de la demo se fija en USD 10.

### Cumple rubrica

- Repo público con licencia: cumple con MIT para el código y CC BY 4.0 para las tablas derivadas. Hace falta activar push protection y secret scanning.
- Docker o Compose con README corto: cumple si 'make demo' arranca desde un clon limpio, sin llaves y con el snapshot, en menos de 5 minutos. Hay que probarlo en otra máquina el día 11. El riesgo está en los 5 servicios: conviene bajar a 4.
- Accesible desde la web o fácil de correr: cumple por la vía 'fácil de correr'. Un VPS en modo replay (USD 5-10) es opcional; el modo live nunca debe quedar abierto al público.
- Evitar datos simulados: cumple con holgura y es el punto más fuerte. Todo son respuestas reales de APIs en producción. El snapshot es una caché de datos reales, no una simulación. Los datos sintéticos solo existen en los tests del estimador, y hay que decirlo así.
- Demo en vivo sin código: cumple con el knockout, el placebo y Quitafuentes. Depende de la red; está cubierto con replay.
- No hecho con vibe coding el día antes: hay que demostrarlo con commits diarios desde el 26 de noviembre, PREREGISTRO.md con fecha anterior al cribado, issues y PRs, y un DECISIONES.md con lo difícil. Si el profesor revisa el historial de git, esto pesa.
- Autorización del tema: NO cumple todavía; es lo primero que hay que hacer.
- Complejidad técnica alta y real: cumple, porque es un diseño experimental aleatorizado sobre un sistema en producción con pipeline concurrente, colas, control de presupuesto y estimación con FDR.
- Resuelve un problema real sin la narrativa: cumple, porque da atribución causal por fuente, algo que las herramientas de visibilidad no ofrecen.

### Verificaciones hechas

- Doc de la herramienta web search de Claude (platform.claude.com/.../web-search-tool.md, HTTP 200): supportedModels incluye claude-opus-5-5, claude-sonnet-5-5 y claude-haiku-5-5. Versiones: web_search_20250305 (básica) y 20260209 (filtrado dinámico con code execution; allowed_callers=['direct'] lo desactiva). allowed_domains y blocked_domains son excluyentes (400 si van juntos). Incluyen subdominios; el comodín solo va en la ruta. El error request_too_large 'típicamente por una lista de dominios larga' no fija un número. Cuesta USD 10 por mil búsquedas y una búsqueda fallida no se cobra. cited_text llega hasta 150 caracteres. Hay que mostrar citas a usuarios finales. Batch soporta búsquedas, pero las frena por organización.
- Doc de server tools: las reglas de dominio y las restricciones a nivel de organización desde la consola. Un allowed_domains de la solicitud tiene que ser subconjunto del de la organización.
- Precios de Anthropic (pricing.md, HTTP 200): Opus 5.5 USD 4/20 por M de tokens; Sonnet 5.5 2/10; Haiku 5.5 0.10/0.50 hasta 100K de prompt y 0.50/2.50 arriba; Batch 50 %; code execution gratis junto con web search 20260209.
- Skill claude-api (caché del 2026-11-03): en Opus 5.5 y Sonnet 5.5 el tool_choice forzado (any o tool) devuelve 400, así que no se puede forzar la búsqueda. En Opus 5.5 el thinking no se puede apagar. En Managed Agents las listas de dominios van de 1 a 64.
- OpenAI (developers.openai.com/api/docs/guides/tools-web-search.md, HTTP 200): 'filters' acepta hasta 100 allowed_domains o 100 blocked_domains, solo en la Responses API con la herramienta web_search. include=web_search_call.action.sources da la lista completa de fuentes. external_web_access=false funciona como modo solo caché. tool_choice 'required' sí fuerza la búsqueda. Precio: USD 10 por mil llamadas más tokens de contenido (pricing.md).
- Foro de OpenAI, hilo 1381555 (mayo-sep 2026): un usuario reporta dominios bloqueados en sources en 13 de 213 casos (y entre 5 y 65 en otras corridas) con gpt-5.4-mini. Otro usuario no lo reprodujo y quedó sin confirmar. https://community.openai.com/t/web-search-filters-blocked-domains-appears-to-be-ignored-in-some-cases/1381555
- Perplexity (docs.perplexity.ai, HTTP 200): search_domain_filter acepta hasta 200 entradas y el prefijo '-' las excluye. Está confirmado para la Search API y para la herramienta web_search de la Agent API (USD 2.50 por mil, fast USD 1). En Sonar chat no lo revisé.
- Common Crawl (curl -sI): el archivo de ranks de dominios may-jun-jul 2026 pesa 2,349,720,599 bytes (2.19 GiB, 28 jul 2026). El de aug-sep-oct 2026 existe y pesa 2,544,184,794 bytes (2.37 GiB, 22 oct 2026). El de hosts pesa 4.82 GB. El servidor acepta Range. Leí los primeros 64 KB: columnas harmonicc_pos, harmonicc_val, pr_pos, pr_val, host_rev (com.google) y n_hosts, ordenadas por harmonic centrality, así que basta con leer la cabeza del archivo.
- Tranco top-1m.csv.zip: 9,700,588 bytes, última modificación 24 nov 2026.
- CrUX API (developer.chrome.com/docs/crux/api): 150 consultas por minuto por proyecto de GCP, sin costo.
- Serper (serper.dev): 2,500 consultas gratis; USD 50 por 50k créditos (USD 1.00 por mil).
- Modelos en Hugging Face (API /api/models). desklib/ai-text-detector-v1.01: MIT, 1.74 GB, corre en CPU. fakespot-ai/roberta-base-ai-text-detection-v1: Apache-2.0, 0.5 GB. openai-community/roberta-base-openai-detector: MIT, 0.5 GB, de la era GPT-2 y desactualizado. Binoculars requiere tiiuae/falcon-7b, de 14.4 GB por modelo en safetensors y que se usa en pareja: necesita GPU, no corre en una laptop.
- Licencias en GitHub (gh api): trafilatura Apache-2.0; tldextract BSD-3; httpx BSD-3; FastAPI MIT; instructor MIT; MadryLab/context-cite MIT (último push oct 2024); redis NOASSERTION (triple licencia); valkey BSD-3.
- Términos comerciales de Anthropic (vigentes desde el 17 jun 2025): el cliente es dueño de los Outputs; está prohibido hacer ingeniería inversa o duplicar los Servicios.
- Novedad en arXiv (API): existe ContextCite (2409.00729), que hace ablaciones aleatorias del contexto más un modelo lineal disperso; es el antecedente metodológico directo del cribado y hay que citarlo. Las búsquedas 'blocked domains' y 'domain ablation' no dan nada relevante. 2611.07614 (nov 2026, 'The Popular Get More Popular') ya mide el sesgo de marca en la memoria paramétrica que la recuperación no corrige, así que H2 no es nueva. 2606.20065 (Ranqo, más de 100K respuestas) encuentra que el listicle es ~21 % de las citas y propone protocolos causales, pero no los corre. 2607.14035 (survey) dice que no hay evidencia causal estable fuera del contexto ya recuperado.
- Web: un experimento de practicante (dev.to, jul 2026) muestra que encender o apagar la búsqueda cambia 77 % de las marcas recomendadas (GPT-4o, 50 prompts × 10 corridas). El brazo de memoria ya se conoce. https://dev.to/atom_foundry/-i-flipped-one-toggle-and-77-of-the-ais-product-recommendations-changed-m08 . Dos búsquedas web no encontraron ningún estudio que bloquee dominios para medir el cambio en la recomendación. El caso más cercano es una prueba de citas con filtros en Bedrock: https://dev.classmethod.jp/en/articles/bedrock-web-search-domain-filtering/
- GitHub: gh search repos con 'blocked_domains attribution', 'domain ablation llm search' y otras dos variantes no devuelve ningún repo.
- Calendario del curso (notas-clase/1_introduccion.md): la clase 32 es 'Cierre y proyecto final'. No aparece una fecha exacta ni la rúbrica del proyecto en las notas locales.
- Sin verificar porque requiere gasto o la consola: si el modelo ve la lista bloqueada, el límite de tasa de web search de la organización, si Haiku 5.5 acepta tool_choice forzado con web_search, los tokens reales por corrida, y los precios de Pangram y del AI Keyword Data de DataForSEO (vienen del reporte E sin revalidar).

### Veredicto general

Se puede construir en dos semanas, pero solo con recortes. El núcleo es sólido y, hasta donde pude verificar, nuevo en su forma concreta: usar blocked_domains de una API oficial como intervención aleatorizada sobre un motor en producción, con placebos y FDR, para atribuir la recomendación a dominios. No encontré ningún paper, repo ni estudio de practicante que lo haga.

La novedad hay que acotarla con honestidad:
- La matemática del cribado es la de ContextCite (2024): hay que citarlo.
- La separación entre memoria y recuperación ya la tocan 2611.07614 y experimentos que encienden o apagan la búsqueda.
- Lo nuevo es la atribución causal por dominio, en producción y con un resultado de negocio.

Tres cosas pueden tumbarlo, en este orden:
1. Que el filtro no se comporte como una intervención limpia: fugas (hay un reporte en OpenAI), cambios en las consultas o menos resultados. Se resuelve o se mata el día 1 con unos USD 5.
2. La potencia. Con el N que permiten dos semanas, el efecto mínimo detectable por par es de ~20 puntos, y el knockout en vivo de 20+20 corridas da IC de ±30. H1 debe probarse en agregado contra los placebos, y la demo debe usar kingmakers ya validados, no cualquier dominio.
3. El calendario. Si el final es el 7 de diciembre quedan 11 días, y la autorización del profesor sigue pendiente.

El plan original sobrediseña la estadística para una persona: bandit, secuencias de confianza, modelo jerárquico bayesiano y Shapley. Con preregistro, A/B de N fijo, modelos por consulta con errores robustos, placebos como nulo empírico y BH, la evidencia es igual de defendible y se puede explicar en vivo.

Recomendaciones operativas:
- Correr el panel en Haiku 5.5 con web_search_20250305: ~USD 0.02 por corrida, casi todo la tarifa de búsqueda.
- Replicar en Sonnet 5.5 solo los kingmakers.
- Presupuesto realista: ~USD 330, tope de USD 600.

Ingeniería: Compose, Redis Streams, asyncio y SSE son rutinarios con ayuda de IA. Lo difícil y valioso es la validez del experimento, y eso es justo lo que conviene contar en la presentación. Un nulo bien potenciado ('las recomendaciones no dependen de ninguna fuente; dominan la memoria y la marca') también es un resultado defendible y conecta igual con la narrativa.

