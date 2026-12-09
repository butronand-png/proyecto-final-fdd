# Ataque a Ouroboros (Eco) — lente: ingeniero

Recomendación: **construir_con_cambios**

## Veredicto

Tal como está escrita, no debe construirse: el número que le da nombre, la tasa de eco, no se puede identificar con este diseño. Lo medí en datos reales. Las páginas que una respuesta de 2025 citó, que son su fuente y no su eco, salen como 'eco significativo' en 35 a 40 % de los casos contra el placebo, y Wayback fecha como 'posterior' al 8 % de páginas que ya existían, un sesgo del mismo tamaño o mayor que la señal buscada. Lo que queda al quitar H1 (sesgo de fuente con dos motores y fuentes efectivas) es una réplica incremental de Kakimov y de Chen y Koudas, sin potencia para el efecto publicado con 150 prompts. Los puntajes califican esa versión. La idea sobrevive si cambia el objeto medido: huellas deterministas de respuesta pegada, contadas en Common Crawl y cruzadas con lo que los motores recuperan y citan. El piloto que corrí da una serie limpia, de cero en 2023 y 2024 a 6.2 páginas por 10 mil en noviembre de 2026, sin reloj, sin detector y sin respuestas históricas, y cabe en la laptop. Esa versión es más simple, más defendible ante el profesor y encaja mejor con el curso, pero su mitad más vistosa, que el motor vuelva a citar esas páginas, sigue sin comprobar y puede quedar en una cota superior. Recomiendo construirla solo si el censo piloto y el cierre del bucle piloto pasan el día 1; si el segundo da cero, conviene otra candidata.

## Puntajes

- novedad_real: 4
- complejidad_tecnica: 7
- factibilidad_en_2_semanas: 3
- ajuste_al_curso: 7
- fuerza_de_la_demo: 4
- conexion_con_la_narrativa: 7
- valor_para_un_usuario_real: 4

## Defectos fatales

### La tasa de eco (H1) no está identificada: los dos controles del diseño fallan por construcción. El placebo (respuestas a otros prompts) solo prueba que la página trata el mismo tema, y toda página recuperada para la misma consulta lo trata. El control de páginas anteriores no es un control limpio: esas páginas son las fuentes de las que salió la respuesta, así que se alinean con ella más, no menos. A esto se suma lo que ya encontró el revisor de factibilidad: las respuestas de Arena eran privadas, nadie pudo copiarlas.

- **Evidencia:** Lo medí con datos reales. Tomé 71 pares (respuesta de Perplexity de 2025 en Search Arena, URL que esa misma respuesta citó); son páginas que existían antes y no pueden ser eco. 52 se pudieron descargar. Con una medida léxica de cobertura y 60 respuestas placebo, 40 % de estas páginas anteriores sale con p <= 0.05 (se espera 5 %) y 27 % alcanza el p mínimo posible. Con el placebo más difícil (las 60 respuestas de prompt más parecido) sale 35 %. Entre las 20 páginas con alguna cobertura, 18 son significativas. El criterio de validez de la ficha ('las páginas anteriores no deben mostrar exceso de eco') falla. La medida léxica es burda y da cobertura cero en 32 de 52; con embeddings el exceso sería mayor. Tampoco hay verdad de campo para la validación manual de 100 pares: quien revisa ve similitud, igual que el algoritmo.
- **¿Se puede arreglar?** parcial
- **Arreglo:** Dejar de inferir la dirección por similitud y medir huellas que la prueban solas: páginas cuyos enlaces salientes llevan utm_source=chatgpt.com, utm_source=perplexity y similares (la etiqueta que el motor añade a los enlaces de sus respuestas), restos como oaicite o contentReference, y citas directas a dominios que son salida de un motor. Es una cota inferior, pero la dirección respuesta -> página no depende de reloj, detector ni respuesta histórica. La alineación queda solo como vista descriptiva para páginas que ya tienen huella.

### El reloj se equivoca en la dirección que favorece la hipótesis. Las tres fuentes de fecha sesgan hacia 'nació después': la primera captura de Wayback y la primera aparición en Common Crawl son cotas superiores de la fecha de nacimiento, y htmldate devuelve por defecto la fecha de modificación. Una página vieja mal fechada entra como 'posterior' y además es fuente de la respuesta, así que sale como eco.

- **Evidencia:** Consulté en Wayback CDX 90 URLs citadas por respuestas de Arena de marzo a mayo de 2025, que por tanto ya existían. De 89 respuestas válidas: 83 % con primera captura anterior, 7 % con primera captura posterior a la respuesta (retrasos de 78 a 452 días) y 10 % sin ninguna captura. Entre las fechables, 8 % queda como falso 'posterior' (IC 95 %: 3 a 15 %). Dos de los seis casos son listicles 'best X' (kbb.com y jotform.com), el nicho donde el revisor de novedad propone concentrar el panel. Comprobé htmldate 1.11.0: con published 2019-03-02 y modified 2026-10-15 devuelve 2026-10-15 salvo que se pase original_date=True. Orden de magnitud, suponiendo 70 % de páginas anteriores: unas 5.6 de cada 100 se fechan mal y unas 2 salen como eco falso, contra 0.4 a 0.9 ecos verdaderos detectables si la prevalencia real es de 2 a 5 %. El sesgo supera a la señal. Mi muestra son páginas citadas y conocidas; en la periferia el error será mayor.
- **¿Se puede arreglar?** parcial
- **Arreglo:** No hay forma barata de probar que una URL no existía antes de una fecha. La versión corregida no necesita fechar páginas: la serie de tiempo sale de la fecha del crawl de Common Crawl (conocida y exacta) y la dirección sale de la huella. Si se conserva algún análisis por cohorte, usar htmldate con original_date=True, excluir las páginas citadas en 2025 y reportar la tasa de falso posterior medida en un conjunto de URLs de existencia conocida.

## Defectos serios

### El control de FDR con nulo por permutación no puede marcar ninguna página. El p mínimo es 1/(B+1) y con unas 50 respuestas placebo por vertical vale 0.02; Benjamini-Hochberg al 5 % exigiría que 40 % de todas las páginas estuvieran en ese mínimo.

- **Evidencia:** En mi corrida, con 60 placebos y 27 % de las páginas en el p mínimo, Benjamini-Hochberg con q = 0.05 rechazó 0 de 52. Para marcar páginas con una prevalencia de eco de 1 % hacen falta unos 2,000 placebos por página.
- **Arreglo:** Si se conserva la alineación como análisis exploratorio: nulo agrupado y estandarizado (puntaje z contra los placebos) o usar como placebo las 20,348 respuestas en inglés de Arena, y estimar la proporción de la mezcla a nivel de población en lugar de etiquetar páginas.

### El tamaño de muestra no alcanza para H1 ni aunque estuviera identificada, y la meta de precisión de 80 % es inalcanzable por aritmética.

- **Evidencia:** Con 150 prompts, unas 40 URLs por prompt, 74 % descargables, 25 a 40 % posteriores y 50 a 80 % fechables quedan entre 555 y 1,421 páginas candidatas. Con prevalencia de eco de 5 % y potencia de 60 % por página, el exceso sobre el placebo es de 2.7 puntos con IC de +-3.4 a +-5.4 (z entre 1.0 y 1.6), y la precisión de las marcadas es 39 %. Solo con prevalencia de 10 % y el mejor embudo se llega a z = 2.8. Los supuestos de prevalencia y de embudo son míos.
- **Arreglo:** Cambiar la unidad de análisis a la huella determinista, donde el denominador son millones de páginas de Common Crawl y decenas de miles de páginas recuperadas, no 150 prompts.

### H3, el resultado de respaldo, no tiene potencia para el efecto ya publicado y usa una corrección equivocada. Rogan-Gladen corrige prevalencias, no el coeficiente de un regresor mal medido en un logit. Las tres corridas por prompt no son independientes y OpenAI no entrega posición, así que el modelo corre solo con Claude.

- **Evidencia:** Con 150 prompts y unas 25 páginas recuperadas por prompt, la razón de momios mínima detectable es de 1.49 a 1.67 para p(IA) con prevalencia de 12 %, y de 1.8 a 3.3 para una bandera de eco con prevalencia de 2 a 5 %. El efecto de Kakimov equivale a una razón de momios cercana a 1.6. Un detector con sensibilidad de 0.6 a 0.7 y especificidad de 0.95 la atenúa a 1.2 a 1.3. Pew reporta kappa de 0.61 entre el detector abierto y Pangram, lo que a 5 a 6 % de prevalencia implica que cerca de un tercio de los positivos no coincide.
- **Arreglo:** Sin H1 los prompts ya no tienen que venir de Arena: subir a 400 o 500 prompts de listas de keywords con una corrida por motor (unas 1,000 llamadas, USD 150 a 250). Corregir el error de medición con una submuestra de validación (calibración de regresión o MC-SIMEX) y reportar la cota de atenuación. Escribir la predicción antes de correr el modelo.

### El detector que cabe en la laptop no tiene ninguna calibración publicada, y el control 2020-2021 no la resuelve.

- **Evidencia:** API de Hugging Face: pangram/editlens_roberta-large pesa 1.42 GB, tiene acceso con aprobación automática, licencia CC BY-NC-SA 4.0 y 0 descargas. Su model card no da umbral, tasa de falsos positivos ni cómo tratar documentos largos, y el modelo ve 512 tokens frente a páginas de miles de palabras. La metodología de Pew usa la variante Llama-3B con umbral 0.2, cuyo modelo base tiene aprobación manual. Pew dice que el detector abierto marca cerca de 1 % en crawls previos a ChatGPT, más que Pangram, así que el error depende de la época. Con 300 páginas por nicho, una tasa real de 2 % da IC de 0.4 a 3.6 %: no distingue 1 % de 3 %.
- **Arreglo:** Bajar el detector a covariable secundaria, con su curva de calibración propia sobre 600 páginas etiquetadas con la API de Pangram (unos USD 150). El número de portada no debe depender de él.

### La demo en vivo no puede mostrar el número que da nombre al proyecto, y no cabe en el tiempo prometido.

- **Evidencia:** Una consulta dictada por el profesor no tiene respuesta fechada de 2025, así que la bandera de eco no está definida en vivo. Arena 2025 no contiene ningún modelo de Anthropic (13 modelos: variantes de gpt-4o-search, sonar y Gemini), así que Claude nunca tiene respuesta histórica propia. Latencia: Opus con búsqueda tarda de 20 a 60 s, y RoBERTa-large en CPU de 2 a 7 s por página, o sea 1 a 4 minutos para 30 páginas nuevas; los '15 s para 20 páginas' del plan contradicen esa cifra y varios procesos de 1.4 GB no caben en 8 GB. La vista lado a lado con flecha del tiempo afirma copia de un sitio con nombre propio, y basta una pregunta ('¿cómo la copió si la respuesta nunca se publicó?') para tumbarla.
- **Arreglo:** Demo sobre señales deterministas: pegar una URL y ver sus huellas resaltadas en menos de 3 s, consulta en vivo con la tabla de recuperado contra citado y las fuentes efectivas, y la serie de tiempo precalculada. El detector solo se usa en lote y sale de caché.

### El 'docker compose up' en una máquina limpia no está resuelto y la laptop está más justa de lo que dice el contexto.

- **Evidencia:** Local: 8 GB de RAM, df muestra 17 GiB libres (no 21), la carpeta de datos de Docker Desktop ya ocupa 13 GB y el daemon no está corriendo (docker info tardó más de 30 s y devolvió error 500). Las imágenes construidas en un M2 son arm64 y la máquina del evaluador puede ser amd64, donde pip install torch baja por defecto las ruedas con CUDA, de varios GB. Los pesos de EditLens exigen cuenta y token de Hugging Face, así que el contenedor del detector no arranca en una máquina ajena. Un snapshot con embeddings por oración (unas 8 mil páginas por 150 oraciones por 384 dimensiones) pasa de 2 GB en texto, el límite por archivo de un Release de GitHub. La alineación siempre es dentro de un prompt (unos 6 mil vectores), así que pgvector no hace falta.
- **Arreglo:** Perfil 'demo' sin torch ni llaves, con tablas derivadas de decenas de MB en Parquet o un volcado pequeño. Imágenes multi-arquitectura con buildx en GitHub Actions e índice de ruedas de CPU. Probar el arranque en una máquina ajena el día 3, no el 12. Quitar pgvector o justificarlo.

### Dependencia de servicios gratuitos inestables y de etiquetas que el proveedor controla.

- **Evidencia:** index.commoncrawl.org respondió 200, 503, 200 en tres consultas CDX seguidas y después 503 en collinfo.json. En data.commoncrawl.org, el listado de CC-MAIN-2025-13 devolvió 503 y 7 de 18 descargas completas de archivos WAT volvieron vacías en menos de 1 s; con hasta tres reintentos quedaron 2 sin bajar. Wayback respondió bien a un ritmo de una petición cada 3.5 s (mediana 0.49 s, p90 2 s, máximo 8.7 s, ningún 429 en 90). Según un resumen de búsqueda de una nota de PPC Land, que no leí completa, la etiqueta utm_source=chatgpt.com desapareció cerca de una semana con el lanzamiento de GPT-6 y volvió el 15 de octubre de 2026.
- **Arreglo:** Reintentos con espera creciente y trabajo reanudable por archivo, 2 a 4 flujos en paralelo como máximo, y presentar la huella siempre como cota inferior con la ventana sin etiqueta marcada en la gráfica.

### Calendario: tres tareas toman el triple y no hay holgura si el examen cae el 7 de diciembre.

- **Evidencia:** Curación del panel: de 902 prompts distintos de Arena que pasan un regex comercial, en una muestra al azar de 25 solo 5 a 7 son consultas genéricas de comprador, y ninguna de finanzas o salud; llegar a 150 en cuatro nichos con respuesta fechada no sale en un día. Validación manual: 100 pares a 5 o 10 minutos cada uno son 8 a 16 horas, no 2 a 3. Calibración del detector: cada decisión de troceo y umbral es un experimento. Con examen el 7 de diciembre quedan 12 días, sin autorización del profesor todavía y con otros finales en la misma ventana; si las cifras no se congelan el día 9, el tablero se arma en los últimos dos días, justo lo que la rúbrica castiga.
- **Arreglo:** La versión corregida elimina la curación contra Arena, la datación y la validación manual de pares. Fijar un primer resultado publicable (la serie de tiempo del censo) para el día 4 y tratar todo lo demás como añadidos.

## Pruebas antes de comprometerse

- Fuente contra eco (2 horas, gratis): repetir mi prueba con embeddings bge-small sobre 200 páginas que las respuestas de Arena citaron. Si más de 10 % de esas páginas anteriores sale con p <= 0.05 contra el placebo, se abandona H1 por alineación como resultado. Con medida léxica ya salió 35 a 40 %.
- Reloj (1 hora, gratis): 300 URLs citadas en Arena, fechadas con Wayback y htmldate con original_date=True. Se abandonan las cohortes por fecha de nacimiento si el falso 'posterior' entre las fechables pasa de 2 % o si más de 20 % queda sin fecha. Con Wayback solo salió 8 % y 10 %.
- Censo piloto (2 horas, gratis): 50 archivos WAT por crawl en 4 crawls (2023-50, 2024-46, 2025-47, 2026-47), con reintentos, separando 'enlace saliente con etiqueta' de 'URL propia con etiqueta'. Se sigue solo si hay al menos 300 páginas con huella, 2023 queda en cero y el crecimiento de 2025 a 2026 excluye el cero con bootstrap por archivo. Si no, se abandona la reformulación.
- Cierre del bucle piloto (USD 15 a 25): 60 prompts comerciales en 2 motores, descargar recuperadas y citadas y contar huellas y dominios que son salida de motor. Si hay 0 casos en 2,000 o más páginas recuperadas, ese brazo solo puede reportar una cota superior (cerca de 0.15 %) y la frase 'el motor se cita a sí mismo' no se puede decir; en ese caso conviene elegir otra candidata.
- APIs (menos de USD 5): 5 prompts por motor. Claude con llamada directa debe devolver una lista ordenada de al menos 10 resultados por llamada y citas que se puedan mapear a esa lista; OpenAI debe devolver la lista de fuentes consultadas. Si Claude no lo da, H3 se abandona. Revisar también el límite de tokens de entrada por minuto de la cuenta, porque cada llamada con búsqueda consume de 20 a 30 mil.
- Docker y hardware (1 hora): arrancar Docker Desktop, levantar postgres, api y worker dentro de 2.5 GB, construir para amd64 y arm64 y correr 'docker compose up' en una segunda máquina o un VPS limpio. Debe mostrar datos reales en menos de 5 minutos sin llaves. Si el día 3 no lo logra, se recortan servicios hasta que lo logre.
- Profesor y fecha: mandar hoy el párrafo de autorización con la versión corregida y confirmar la fecha del examen. Sin respuesta el 27 de noviembre, o con examen el 7 de diciembre, se construye solo el censo, la serie de tiempo y la demo de URL.
- Novedad de la reformulación (1 a 2 horas): buscar un censo a escala web de estas huellas con serie de tiempo (Ahrefs, Originality, Pangram, Wikipedia AI Cleanup, arXiv). Si existe, la novedad se reduce al cruce con lo recuperado y lo citado, y hay que decirlo así.

## Comprobaciones hechas

- Leí completo sintesis/candidatas/ouroboros.md (327 líneas), el índice de la investigación, las notas de fusión y las secciones de Common Crawl, Wayback y detectores de E_fuentes_de_datos.md. No hice llamadas de pago.
- Search Arena 24k (parquet local de 400 MB que dejó el revisor anterior): 24,069 filas del 2025-03-18 al 2025-05-09; 20,348 respuestas en inglés de primer turno; 902 prompts distintos pasan un regex comercial. Citas por respuesta: OpenAI mediana 3 (18 % sin URL), Perplexity mediana 9, Google mediana 8 (20 % sin URL). Los 13 modelos son variantes de gpt-4o-search, sonar y Gemini; no hay ninguno de Anthropic.
- Prueba del reloj en Wayback CDX: 90 URLs citadas por respuestas de 2025, un host por URL, una petición cada 3.5 s. De 89 válidas: 74 con primera captura anterior, 6 posterior (78 a 452 días después) y 9 sin captura. Falso 'posterior' entre las fechables: 6 de 80, 8 % (IC de Wilson 3 a 15 %). Ningún 429; latencia mediana 0.49 s. Resultados en (tmp)/scratchpad/pm_out/wayback_res.json
- Prueba de fuente contra eco: 71 pares (respuesta de Perplexity de 2025, URL que citó); 19 no descargables (27 %), 52 evaluados. Con 60 placebos al azar, 40 % con p <= 0.05 y 27 % en el p mínimo; con los 60 placebos de prompt más parecido, 35 % y 27 %. Benjamini-Hochberg al 5 % rechazó 0 de 52. La medida es léxica, no de embeddings, y el placebo no está restringido a la misma vertical. Guion en (tmp)/scratchpad/pm_scripts/fetch_align2.py
- htmldate 1.11.0: find_date tiene original_date=False por defecto. Con una página de prueba (published 2019-03-02, modified 2026-10-15) devuelve 2026-10-15; con original_date=True devuelve 2019-03-02.
- Piloto de huellas en Common Crawl: 17 archivos WAT de 6 crawls, 437,140 páginas HTML, leídos por streaming sin usar disco (9 a 44 s por archivo). Páginas con huella por cada 10 mil: 0 en CC-MAIN-2023-50 (0 de 74,786), 0 en 2024-46 (0 de 89,669), 1.0 en 2025-26 (7 de 70,547), 3.0 en 2025-47 (21 de 69,317), 3.2 en 2026-17 (14 de 44,196) y 6.2 en 2026-47 (55 de 88,625). Casi todo es utm_source=chatgpt.com. Son 2 a 4 archivos por crawl, con mucha variación entre archivos (8 a 23 en el mismo crawl), así que es un piloto, no una estimación. Algunos casos son la URL propia con la etiqueta y no un enlace saliente. Resultados en (tmp)/scratchpad/pm_out/wat_series.txt y wat_series2.txt en la misma carpeta; guion en (tmp)/scratchpad/pm_scripts/watscan.py
- Common Crawl: index.commoncrawl.org dio 200, 503, 200 en tres consultas CDX y luego 503 en collinfo.json. data.commoncrawl.org dio 503 en un listado de rutas y 7 de 18 descargas WAT vacías en el primer intento; no registré el código HTTP de esas siete, y al reintentar respondieron con 206.
- Hugging Face API: editlens_roberta-large (1,421.5 MB, aprobación automática, CC BY-NC-SA 4.0, 0 descargas, model card sin umbral ni tasa de error); editlens_Llama-3.2-3B (adaptador de 48.8 MB, 10,030 descargas) sobre meta-llama/Llama-3.2-3B con aprobación manual; desklib/ai-text-detector-v1.01 (1,736 MB, MIT, 113 mil descargas); bge-small-en-v1.5 (133.5 MB, MIT).
- Laptop: 8 GB de RAM, 8 núcleos, 17 GiB libres según df (no 21). La carpeta de Docker Desktop ocupa 13 GB y el daemon no responde (error 500, inicio automático desactivado).
- Metodología de Pew (https://www.pewresearch.org/data-labs/2026/08/20/methodology-ai-content/): usa editlens_Llama-3.2-3B con umbral 0.2; acuerdo de 96 % y kappa de 0.61 con Pangram 3.3 en 62,370 páginas; el detector abierto marca cerca de 1 % en crawls previos a ChatGPT; no aplica corrección estadística; 10 a 15 % de las páginas trae campo de fecha de publicación.
- arXiv API: existen 2608.22118 (RAG Collapse), 2610.15033 (Chen y Koudas), 2605.23684 (Allaham y Diakopoulos) y 2602.16136 (Yu et al.) con los títulos que cita la prueba de novedad. La página del abstract de 2608.22118 no enlaza datos ni código; el Drive de Graphite sigue sin verificar. GitHub: existen rag-collapse/RAG-Collapse (218 MB, licencia marcada como 'Other') y dongchankim-io/retrieval-collapse.
- Dos búsquedas web sobre un censo de páginas con utm_source=chatgpt.com u oaicite no encontraron ninguno; es una comprobación débil. Una nota de PPC Land (https://ppc.land/chatgpt-links-to-websites-in-nearly-half-of-chats-up-from-10-peec-ai-finds/) reporta que la etiqueta faltó cerca de una semana en octubre de 2026; solo vi el resumen de búsqueda.
- Sin verificar: términos de uso de Pangram (la URL que probé dio 404), límites de tasa de las cuentas de Anthropic y OpenAI, los campos reales de las dos APIs de búsqueda y qué fracción de lo que los motores recuperan hoy lleva huella (requiere llamadas de pago).
- Cálculos de potencia, de resolución de Benjamini-Hochberg y de atenuación por error del detector: (tmp)/scratchpad/pm_scripts/power.py. Los supuestos de prevalencia de eco (2 a 10 %), de mezcla anterior y posterior, y de efecto de diseño son míos.

## Mejor versión

Eco forense: misma pregunta (respuesta de IA -> página -> cita), pero medida con huellas que prueban la dirección en lugar de inferirla por similitud. 'Ouroboros' queda como apodo de la presentación.

Alcance, tres módulos:
1. Censo en Common Crawl. Un pipeline de bash, regex y multiprocessing lee por streaming de 100 a 150 archivos WAT por crawl en 6 a 8 crawls de 2023 a 2026 (unos 100 GB transferidos por cada 600 archivos, sin tocar disco) y cuenta las páginas cuyos enlaces salientes llevan la etiqueta de un motor (utm_source=chatgpt.com, perplexity, gemini, copilot) o restos de respuesta pegada. Salida: tasa por 10 mil páginas con bootstrap por archivo, por TLD y por decil de centralidad del host.
2. Cierre del bucle. De 400 a 500 prompts comerciales de listas de keywords, 2 motores, una corrida; se guarda lo recuperado y lo citado. Para cada página: huella, dominio que es salida de motor y, como covariable secundaria, probabilidad de IA. Resultado: tasa de huella en lo recuperado y en lo citado contra la tasa base del censo, y logit condicional con posición para Claude.
3. Fuentes efectivas independientes (número de Hill) por respuesta, que se conserva tal cual.

Se elimina: respuestas históricas de Arena, los tres relojes, la alineación con permutación como inferencia, la calibración masiva con Pangram, pgvector y el lazo cerrado.

Resultado principal: 'en noviembre de 2026, X de cada 10 mil páginas llevan pegada salida de un motor de IA, contra cero en 2023 y 2024; son Y % de lo que los motores recuperan y Z % de lo que citan'. El piloto de esta revisión ya muestra la primera mitad: 0, 0, 1.0, 3.0, 3.2 y 6.2 por 10 mil. La segunda mitad puede quedar en cota superior.

Demo: (a) 'docker compose up' sin llaves lee un archivo WAT real y las páginas con huella aparecen en unos 15 s; (b) la serie de tiempo; (c) consulta en vivo con la tabla de recuperado contra citado, las banderas y las fuentes efectivas; (d) pegar una URL y ver sus huellas resaltadas en menos de 3 s.

Costo: USD 150 a 300. Cabe en la laptop. Riesgos que quedan: la huella es una cota inferior, porque mucha gente quita los enlaces y la etiqueta faltó una semana en octubre de 2026; el cruce con lo recuperado puede dar cero; y la novedad del censo solo está comprobada con dos búsquedas.
