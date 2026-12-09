# Ataque a Ouroboros (Eco) — lente: sinodal

Recomendación: **no_construir**

## Veredicto

No construir Ouroboros como medidor de eco. Lo que la distingue de las demás candidatas, la tasa de eco, no se puede medir con este diseño: el test marca como eco 98.6 % de pares de respuestas que no pudieron copiarse y cerca de 90 % de páginas anteriores, las respuestas históricas eran privadas, y 29 % de las páginas 'anteriores' ya fueron reescritas después de la respuesta. Con el nulo de la ficha el resultado sale positivo siempre y con el nulo correcto sale nulo siempre, así que no dice nada sobre la web. El hueco existe porque el problema no tiene identificación observacional, no porque nadie lo haya intentado; Graphite lo admite por escrito. El plan de respaldo, 'queda como instrumento', tampoco se sostiene tal como está: la razón de momios de H3 tiene 34 % de potencia, el número de fuentes efectivas se mueve de 0.25 a 0.83 con el umbral, y la novedad a libro cerrado está saturada en 0.93. El pipeline (recuperado contra citado, descarga, datación, detector, tablero) sí es bueno y reutilizable, y con los arreglos da un proyecto de curso correcto. Pero ese proyecto es una auditoría de procedencia de novedad incremental, no la idea que se propuso, y conviene compararlo con las candidatas que comparten ese pipeline antes de dedicarle las dos semanas. Los puntajes califican la idea como está en la ficha con los recortes previos; la versión arreglada sube en factibilidad y demo y no sube en novedad.

## Puntajes

- novedad_real: 4
- complejidad_tecnica: 8
- factibilidad_en_2_semanas: 3
- ajuste_al_curso: 6
- fuerza_de_la_demo: 5
- conexion_con_la_narrativa: 7
- valor_para_un_usuario_real: 3

## Defectos fatales

### El test de eco de la ficha detecta que una página habla del mismo tema, no que copió la respuesta. Marca como eco casi cualquier texto del tema, incluidos textos que con certeza no copiaron nada.

- **Evidencia:** Lo corrí hoy sobre Search Arena con el modelo de embeddings de la ficha (bge-small) y su nulo por placebo (otros prompts del mismo intent y familia de motor, BH-FDR al 5 %). (a) 355 pares de respuestas de dos motores al mismo prompt, generadas en paralelo y por tanto incapaces de copiarse: 98.6 % salen marcadas como eco (91.4 % si el placebo se limita al nicho de software). (b) 424 pares de respuesta contra una página que esa respuesta citó, es decir, sus fuentes, anteriores a ella: 89.6 % marcadas. (c) 424 pares con páginas del mismo tema que esa respuesta no citó: 88.2 %. La cobertura mediana no separa los casos: respuesta independiente 0.758, fuente 0.728, página no citada 0.723, placebo 0.565. El criterio de validez de la ficha (nulo calibrado, cerca de 5 % en pares placebo) se cumple (4.3 %) aunque el test no discrimina, y el otro criterio (las páginas anteriores no deben mostrar exceso de eco) falla por construcción.
- **¿Se puede arreglar?** parcial
- **Arreglo:** Cambiar el nulo a respuestas independientes al mismo prompt y exigir dos controles antes de reportar nada: negativos (pares A/B de Arena y fuentes citadas marcados menos de 5 %) y positivos (páginas eco generadas fuera de línea a partir de respuestas). Con ese nulo la similitud por embeddings ya no sirve. Queda solo la evidencia literal: frases distintivas de la respuesta, de 8 palabras o más, que no están en ninguna de sus fuentes y reaparecen palabra por palabra en una página posterior.

### El eco no se puede identificar con los datos disponibles. Las respuestas históricas nunca fueron públicas y el reloj fecha la URL, no el texto. El resultado de H1 lo decide la elección del nulo, no lo que pasa en la web.

- **Evidencia:** (a) Las respuestas de Search Arena son sesiones privadas de marzo a mayo de 2025: ninguna página pudo copiarlas, y los motores responden cosas parecidas desde 2022, así que 'nacida después de la respuesta' no delimita nada. Con el nulo de la ficha H1 sale positiva siempre (defecto anterior); con el nulo correcto sale nula siempre, porque una página escrita con un LLM se parece por igual a cualquier respuesta de LLM sobre ese tema. El eco en sentido amplio equivale a 'página de IA sobre el tema', que ya midieron Allaham, Kakimov y Graphite. (b) De 328 páginas citadas en 2025 con fecha en la página, 95 (29.0 %) declaran una fecha original posterior a su propia cita, 76 de ellas en 2026. Revisé dos a mano: TechTarget tiene datePublished 2025-12-03 y primera captura en Wayback de 2023-07-15; RTINGS tiene modificación 2026-09-11 y primera captura de 2020. El grupo de control 'anteriores, que no pudieron copiar' trae hoy texto reescrito después de la respuesta. (c) Graphite, con más datos y recursos, escribe en su página (leída hoy): 'we cannot directly identify which are self-authored'.
- **¿Se puede arreglar?** parcial
- **Arreglo:** Solo hay identificación con respuestas públicas y fechadas (el texto de un AI Overview es el mismo para todos los usuarios) y con trazadores literales, comparando en la misma URL la versión de Wayback anterior a la respuesta con la actual. Depende de que los datos crudos de Graphite traigan el texto de las respuestas de enero de 2026 y no solo las URLs. Si no lo traen, H1 se elimina. El respaldo por fecha de corte de entrenamiento no sirve: mide parecido a texto de IA, no eco.

## Defectos serios

### La señal 'compuesto', que los otros revisores propusieron como defensa de H1, también se dispara en páginas que no pueden ser eco.

- **Evidencia:** En 255 pares (respuesta con al menos 2 fuentes descargadas contra una página anterior del mismo tema que esa respuesta no citó), la señal aparece en 26.7 % con umbral de similitud 0.80 y en 5.1 % con 0.85. Si los ecos reales son de un dígito porcentual, el ruido de base es igual o mayor que la señal.
- **Arreglo:** Atribuir por coincidencia literal de frases, no por embeddings. Medir primero la tasa base en páginas anteriores y reportar solo el exceso sobre esa tasa.

### El número de 'fuentes efectivas independientes', que la revisión de factibilidad considera el momento seguro de la demo, es arbitrario.

- **Evidencia:** En 58 consultas con al menos 4 páginas citadas descargadas, la razón entre fuentes efectivas y páginas citadas va de 0.25 a 0.83 según el umbral de similitud (0.75 a 0.90) y cuántas oraciones compartidas se exigen (1 o 3). Con 0.75, el 90 % de las consultas colapsa a una sola fuente; con 0.90, el 60 % no fusiona nada. Agrupando solo por dominio da 0.91. Las páginas de un mismo tema comparten afirmaciones ciertas sin depender unas de otras. No hay verdad de referencia, y la ficha no define de dónde sale el intervalo de una sola respuesta.
- **Arreglo:** Definir dependencia con criterios que se puedan verificar a ojo: mismo dominio o dueño, casi-duplicado por shingles o MinHash, sindicación o enlace canonical, enlace explícito entre páginas. Mostrar la evidencia lado a lado, validar contra 40 pares etiquetados a mano y enseñar la banda de sensibilidad al umbral.

### La 'novedad frente a libro cerrado' está saturada: mide que la página es más larga que la respuesta.

- **Evidencia:** Frente a la respuesta que sí cita la página (una cota superior de lo que cubriría una respuesta a libro cerrado), la novedad por oración tiene mediana 0.933, y 63.7 % de las páginas pasa de 0.90. La página mediana tiene 66 oraciones útiles y la respuesta 23. Que el modelo no diga algo en 300 palabras no prueba que no lo sepa.
- **Arreglo:** Sacarla del MVP. Si se conserva, sondear afirmación por afirmación a libro cerrado, y solo en las consultas que se muestran en la demo.

### H3 no tiene potencia con el panel planeado, y un resultado nulo no permitiría afirmar nada.

- **Evidencia:** Simulación con supuestos declarados (150 consultas, 18 páginas descargables por consulta, 30 % citadas, 10 % de IA, análisis estratificado por consulta): la potencia para el efecto de Kakimov (razón de momios 1.37) es 58 % con detector perfecto, 34 % con sensibilidad 0.75 y especificidad 0.97, y 22 % con el recorte a 120 consultas y un motor. Para la bandera de eco, 11 a 20 %. Sin efecto real, las estimaciones caen entre 0.74 y 1.32, un rango que apenas excluye 1.37: 'el filtro aguanta' no se podría sostener. Kakimov usó 251,163 pares.
- **Arreglo:** Pasar a 600 consultas con 1 corrida (87 % de potencia, costo parecido a 150 con 3 corridas) y dejar 100 consultas con 3 corridas para medir estabilidad. Recalcular con los números del piloto. Esto contradice la recomendación previa de no bajar de 3 corridas: la potencia depende del número de consultas.

### Hay cuatro errores estadísticos que un sinodal detecta.

- **Evidencia:** (a) Rogan-Gladen corrige prevalencias, no el coeficiente de una regresión con una covariable mal clasificada; en la simulación la razón de momios 1.37 se atenúa a 1.25. (b) La sensibilidad del detector no está identificada: el control 2020-2021 solo da especificidad, y la API de Pangram no es verdad de referencia porque EditLens es el modelo abierto del mismo proveedor. (c) Usar la bandera de eco para explicar 'citada' es circular: el motor cita lo que coincide con lo que va a decir, y la respuesta de 2025 se parece a la de hoy. (d) No hay control positivo, así que un nulo no distingue 'no hay eco' de 'el instrumento no lo ve'.
- **Arreglo:** Usar MC-SIMEX o reportar la razón de momios como cota inferior atenuada. Armar un conjunto positivo etiquetado (RAID, que ya está descargado en la investigación, o páginas generadas solo para calibrar). Quitar la bandera de eco del modelo de cita.

### Es un estudio con tablero, no un artefacto que alguien use después.

- **Evidencia:** Según el plan de demo, /echo alinea la URL contra las respuestas del panel y toma el p-valor del nulo precalculado: para una URL fuera de los 150 temas del panel el resultado es vacío, y el tercer momento de la demo invita justo a eso. La consulta en vivo necesita llaves de dos proveedores. Para equipos de RAG no hay filtro que entregar, y Senapati mostró que ninguna mitigación frena el problema de forma confiable. El chequeo para editores ya existe en versiones comerciales.
- **Arreglo:** Que la pieza central sea la auditoría en vivo de cualquier consulta, sin depender del panel histórico.

### Lo difícil del proyecto no es materia del curso, y parte de la infraestructura es decorativa.

- **Evidencia:** Toda esta revisión (615 descargas con httpx y asyncio, 32 mil oraciones embebidas en 5.4 minutos, 180 consultas a Wayback con límite de tasa) corrió con siete scripts y sin ningún servicio. Para 8 mil URLs y 1,200 llamadas no hacen falta Redis ni tres colas; la única cola con razón de ser es la de Wayback. El mapeo al curso omite temas del temario: Pydantic, logging, configuración y pytest (sesiones 15, 18, 19 y 21). La dificultad real es estadística: logit condicional, BH-FDR, números de Hill, permutaciones. Un profesor que desconfía de lo hecho con IA va a pedir que André lo explique sin apoyo.
- **Arreglo:** Justificar cada servicio con una medición propia. Añadir modelos Pydantic para las respuestas de las APIs, logging estructurado, tests con mocks y CI. Reducir los métodos estadísticos a los que André pueda derivar en el pizarrón.

### La ficha no corrigió su afirmación de novedad, y el hueco que queda es más frágil de lo que parece.

- **Evidencia:** La sección 'Qué es nuevo' aún dice 'primera medición del sesgo de fuente en motores en producción' y 'no existe como paper, producto ni repo', pese a Kakimov, Ma y Chen y Koudas. Mis búsquedas de hoy (4 en web, 6 en arXiv, 2 en OpenAlex) no encontraron una medición de campo del eco, lo que confirma el hueco. Pero Graphite anuncia 'a forthcoming paper on AI-generated references', y un equipo de Fudan (arXiv 2610.11932, octubre de 2026, leído solo por resumen) mostró con publicación controlada que 8 de 10 plataformas citan contenido sembrado en siete días: el tramo de página a cita ya está probado de forma causal. Tampoco aparece la literatura de reuso de texto (MemeTracker, KDD 2009), donde la fuente común es el problema conocido.
- **Arreglo:** Reescribir la novedad como réplica en ChatGPT y Claude con el conjunto recuperado real, y citar esos trabajos.

### El cierre de la narrativa depende de un número que el instrumento no puede dar.

- **Evidencia:** 'De cada 100 fuentes que cita una IA, cuántas son su propia voz de regreso' es la tasa de eco. Con el diseño actual sale cerca de 90 % por artefacto, o cerca de 0 con el nulo corregido. La frase de Kan entra de forma indirecta: el proyecto mide contaminación, no distribución.
- **Arreglo:** Cerrar con cifras defendibles: el sesgo hacia texto de IA con su intervalo y cuántas citas son duplicados verificables. Contar el fallo del medidor de eco como 'lo que fue difícil'.

## Pruebas antes de comprometerse

- Control negativo del test de eco (2 horas, sin costo, ya hecho hoy): aplicar el test a pares A/B de Search Arena y a las fuentes citadas. Se abandona H1 si marca más de 10 % de esos casos. Resultado de hoy: 98.6 % y 89.6 %, así que el diseño de la ficha ya reprobó. Solo vale repetirlo si se cambia el estadístico a trazadores literales.
- Datos públicos fechados: abrir los datos crudos de Graphite y comprobar que traen el texto de las respuestas de AI Overviews o ChatGPT de enero de 2026, no solo las URLs, y con qué licencia. Si no hay texto de respuestas públicas fechadas, H1 se elimina por completo; no hay respaldo válido.
- Trazadores literales, solo si la prueba anterior pasa: en 30 respuestas públicas, extraer 5 frases distintivas de 8 palabras o más que no estén en sus fuentes citadas y buscarlas como frase exacta (Serper, menos de USD 1). Se abandona el eco si aparecen menos de 10 páginas distintas con al menos 2 frases y primera captura posterior a la respuesta.
- Control positivo: generar fuera de línea 30 páginas eco a partir de respuestas (método de Senapati) y 30 páginas de LLM independientes sobre el mismo prompt. El test debe separarlas con AUC de 0.8 o más. Si no, no se reporta ninguna cifra de eco.
- Piloto de H3 el día 2, con 20 consultas por motor: confirmar que la lista recuperada trae un orden usable en las dos APIs y medir páginas por consulta, fracción citada, fracción descargable y prevalencia de la bandera de IA. Recalcular la potencia con esos números. Si para una razón de momios de 1.37 no llega a 70 % con un panel de hasta 800 consultas, H3 queda como descripción y la idea se queda sin resultado principal: se abandona.
- Detector: tasa de falsos positivos de 3 % o menos en 200 páginas de Wayback 2020-2021 del nicho, y sensibilidad de 70 % o más en un conjunto positivo etiquetado. Si no se cumple, no se publica ninguna cifra de contenido sintético.
- Métrica de independencia: André etiqueta a mano 40 pares de páginas citadas (mismo origen o no). La métrica debe coincidir en 85 % o más y moverse menos de medio punto de fuente al variar el umbral en un rango razonable. Si no, la demo muestra solo duplicados verificables.
- Autorización del profesor con el párrafo reformulado (auditoría en vivo, no medidor de eco). Si no autoriza antes del 27 de noviembre, se cambia de candidata.

## Comprobaciones hechas

- Leí completa la ficha con sus dos revisiones, el índice de la investigación, las notas de fusión y el temario del curso en notas-clase/1_introduccion.md.
- Search Arena (el parquet de 400 MB que ya estaba en el scratchpad): 10,174 conversaciones en inglés de primer turno, 1,328 con intent Recommendation y 587 que además pasan una regex comercial. Cada fila trae dos respuestas de motores distintos al mismo prompt, lo que da un control negativo gratuito que la ficha no usa.
- Prueba 1, nulo por placebo sobre pares que no pueden ser eco: 355 pares A/B, 98.6 % marcados con BH-FDR al 5 % (91.4 % dentro del nicho de software, n=175). Calibración placebo contra placebo: 4.3 %.
- Prueba 2, sobre páginas reales: descargué 615 URLs citadas en 2025 por 130 prompts comerciales; 408 (66 %) dieron texto útil y 19 % devolvieron bloqueo (403, 402 o 429). El test marca como eco 89.6 % de las fuentes citadas y 88.2 % de las páginas del tema no citadas (n=424 en cada grupo).
- Reloj en página (htmldate): encuentra fecha en 328 de 408 páginas (80 %), mucho más que el 10-15 % que asume la ficha. El problema es la validez: 29.0 % declara una fecha original posterior a su propia cita de 2025. Verifiqué dos casos a mano contra el HTML y Wayback.
- Reloj de Wayback, con 178 URLs que existían con certeza en la fecha de su cita: 79.2 % tiene primera captura anterior, 5.1 % posterior (retrasos de 28 a 413 días) y 15.7 % ninguna captura. Funciona mejor de lo que temía la revisión de factibilidad, sin diferencia clara por popularidad del sitio. Esta muestra son páginas ya citadas en 2025, no páginas nuevas de la periferia.
- Prueba 3, señal 'compuesto' en 255 pares con páginas anteriores no citadas: 26.7 % con umbral 0.80 y 5.1 % con 0.85.
- Prueba 4, sensibilidad de las fuentes efectivas en 58 consultas: la razón va de 0.25 a 0.83 según el umbral; solo por dominio da 0.91.
- 'Novedad' por oración frente a la respuesta que cita la página: mediana 0.933.
- Simulación de potencia de H3 con 1,500 repeticiones por escenario: 34 % con el panel planeado y un detector realista, 87 % con 600 consultas. Los supuestos (18 páginas por consulta, 30 % citadas, 10 % de IA) son míos y hay que sustituirlos por los del piloto.
- Rendimiento de bge-small en CPU en esta laptop: 99 oraciones por segundo. Las 8 mil páginas saldrían en unas 2 a 3 horas; eso no es un obstáculo.
- Novedad: confirmé que existen arXiv 2608.22118 (solo simulación), el repo rag-collapse/RAG-Collapse (README leído: solo simulación, código MIT) y las páginas de Kakimov, Chen y Koudas, y Allaham. La página de Graphite no describe el contenido de sus datos crudos ni su licencia. No encontré ninguna medición de campo del eco.
- No verifiqué: el contenido del Drive de Graphite, el texto completo del paper de Fudan y el estudio de Seer Interactive (solo resúmenes de búsqueda), ni hice llamadas de pago a ninguna API. Las páginas se descargaron hoy, así que su texto puede diferir del de 2025.
- Scripts en (tmp)/scratchpad/rev_ouro_scripts y resultados en (tmp)/scratchpad/rev_ouro_out. El scratchpad se borra al reiniciar.

## Mejor versión

La versión que sobrevive es un auditor en vivo de procedencia de citas, con 'Ouroboros' solo como apodo. Deja de ser un medidor de eco.

Alcance: cualquier persona escribe una consulta. El sistema la corre en Claude y OpenAI por API y separa lo recuperado de lo citado. A cada página le pone dos relojes mostrados por separado (primera captura en Wayback y fecha en página, con aviso cuando se contradicen), probabilidad de IA con un detector validado con controles positivos y negativos, y grupo de dependencia verificable (mismo dueño, casi-duplicado, sindicación, enlace explícito). El veredicto es 'N citas, K orígenes distintos', con los textos duplicados resaltados lado a lado y un control para mover el umbral.

Resultado principal: el sesgo hacia texto de IA en el paso de recuperado a citado, medido con el conjunto recuperado real y no con el SERP como aproximación, en 600 consultas con 1 corrida más 100 con 3 corridas. Se reporta con intervalo y se contrasta con el +37 % de Kakimov en AI Overviews. Es una réplica con mejor dato en dos motores que nadie ha cubierto, no un descubrimiento.

Eco: módulo exploratorio detrás de una compuerta. Solo trazadores literales sobre respuestas públicas y fechadas, y solo si pasan los controles negativo y positivo. Si no pasan, la presentación lo cuenta como hallazgo metodológico: 'mi primer medidor marcaba 98.6 % de falsos positivos y así lo descubrí'. Es una buena respuesta a 'qué fue difícil'.

Demo: consulta dictada por el profesor, tabla que se llena en vivo, duplicados lado a lado, y la lámina del medidor fallido.

Costo de este arreglo: la novedad baja a incremental. El resultado se parece al 'observatorio de procedencia de citas' que el frente G ya listaba, y comparte pipeline con Fanout Atlas, así que hay que compararla contra esa candidata y no contra la promesa original.
