# Ataque a Memory Moat — lente: ingeniero

Recomendación: **construir_con_cambios**

## Veredicto

Tal como está escrita, la idea fracasa el día del examen por tres razones que medí con datos reales y sin gastar. Primera: el instrumento no mide memoria, porque un adivinador que nunca vio los productos acierta entre 38 % y 63 % donde el plan supone 25 %, y además fabrica una pendiente contra los puntos de HN. Segunda: la auditoría de una marca con 3 permutaciones por modelo hace que un producto imposible de conocer salga 'recordado' por varios modelos, lo que tumba la demo en vivo. Tercera: el resultado estrella depende de una tasa de reconocimiento en la cola larga que nadie ha medido y que, si ronda 5-10 %, no alcanza ni para el AUC de 0.80 ni para ver el acantilado. A eso se suman un placebo contaminado en cerca de una cuarta parte de los casos, una dosis mal medida en la parte alta y una ruta 'el público nombra un producto' que falla 24 de 30 veces. Lo rescatable es real: el pipeline de datos funciona, es gratis y cabe en la laptop; el costo total queda en USD 150-300; y los arreglos del instrumento están comprobados (los cliques rotados devuelven el piso a 25.0 %). Reformulada como 'auditor de auditorías', con estimación entre generaciones sobre los mismos reactivos, la idea tiene un resultado presentable aunque la memoria de cola larga resulte casi nula. Recomiendo construirla solo con esos cambios y solo si el piloto del día 1 muestra al menos 8 puntos de diferencia entre antes y después del corte en el modelo grande; si no, hay que abandonarla ese mismo día. Los puntajes son para la versión reparada: la novedad es parcial (Discovered Labs, Fractl e iPullRank ya cubren el 'qué'), el valor para un founder es bajo y, si el examen cae el 7 de diciembre, solo cabe la versión mínima.

## Puntajes

- novedad_real: 5
- complejidad_tecnica: 7
- factibilidad_en_2_semanas: 5
- ajuste_al_curso: 7
- fuerza_de_la_demo: 5
- conexion_con_la_narrativa: 6
- valor_para_un_usuario_real: 4

## Defectos fatales

### El instrumento de opción forzada, tal como está especificado (y como lo dejó la revisión de factibilidad), no mide memoria: un adivinador que nunca vio el producto acierta entre 38 % y 63 %, no 25 %.

- **Evidencia:** Simulé el reactivo del plan con 10,154 lanzamientos reales (Show HN de todo 2024, mar-may 2026 y sep-nov 2026; dominio propio y patrón 'Nombre – descripción'; un producto por dominio), con distractores de 3 puntos o menos del mismo periodo y similitud MiniLM de 0.5 a 0.8. (a) La regla 'elige la opción que más se parece a las otras tres', que ni siquiera lee el nombre, acierta 63.0 % (n=1,523; EE ±1.1). Con otra métrica de parecido (TF-IDF) sigue en 41.2 %, así que no es circular: es el artefacto de construir distractores por similitud con la respuesta correcta. (b) La regla 'elige la descripción más parecida al nombre', con un modelo de embeddings de 22 M de parámetros, acierta 38.3 % con el diseño del plan y 50.8 % con distractores menos cercanos. Tras aplicar la mitigación del plan (quitar los reactivos donde el nombre comparte tokens con una descripción, lo que elimina 22 % de la muestra) sigue en 32.4 % y 45.0 %. (c) El puro solape de tokens entre nombre y descripción da 35-37 %. (d) Un clasificador de estilo acierta 22.4 % cuando el objetivo tiene 3 puntos o menos y 31.8 % cuando tiene 50 o más (unas 4 EE): como los distractores siempre son de baja tracción, el instrumento fabrica una pendiente dosis-respuesta sin que exista memoria. (e) Entre 55 % y 62 % de los objetivos no tiene 3 distractores dentro de la banda 0.5-0.8. Consecuencias: el criterio de muerte del propio plan ('señuelos > 35 %') se dispara con certeza el día 5, y la métrica 'señuelos en 25 ± 5' y la H3 ('posterior al corte = 25 %') son inalcanzables. Un LLM adivina mejor que estos modelos chicos, así que son cotas inferiores; no medí el comportamiento de ningún LLM.
- **¿Se puede arreglar?** si
- **Arreglo:** Rediseñar el reactivo antes de sondear nada. (1) Cliques rotados: grupos de 4 descripciones mutuamente parecidas, del mismo trimestre y la misma banda de puntos, donde cada una es el objetivo una vez. Toda regla que ignore el nombre da 25 % por simetría; lo comprobé: 25.0 % en 1,936 reactivos. El atajo de 'ancla oculta' no sirve: la regla inversa acierta 42.9 %. (2) Piso por reactivo y no global: ensayos trampa con la descripción correcta ausente y una opción 'ninguna', más el puntaje del adivinador de embeddings como covariable. (3) Estimar la memoria como diferencia en diferencias entre generaciones sobre los mismos reactivos, no contra un 25 % teórico. (4) Parafrasear todas las opciones con un mismo modelo para borrar el estilo y el título literal de HN. Cuesta 2 o 3 días de calendario que el plan no tiene presupuestados.

### La auditoría de una marca y los dos momentos en vivo de la demo no tienen resolución estadística: con 3 permutaciones por modelo, un producto imposible de conocer sale 'recordado' por varios modelos.

- **Evidencia:** Con la regla 'acierto si sale bien en 2 de 3' y adivinación independiente a 25 %, un producto desconocido queda 'reconocido' en 15.6 % de los casos por modelo; la probabilidad de que al menos 1 de 7 modelos lo 'reconozca' es 70 %, y 87 % si el modelo adivina la misma opción las tres veces. Con el piso que medí (0.40 a 0.63 por respuesta) cada modelo lo 'reconoce' entre 35 % y 69 % de las veces: en promedio, de 2.5 a 4.8 de los 7 modelos 'recuerdan' un Show HN de la semana pasada, y la probabilidad de ver 3 o más es de 47 % a 97 %. El paso 3 de la demo ('todos quedan en el piso de azar') falla a la vista del salón, y la matriz 'quién lo recuerda' de un producto real no se distingue de la de uno imposible. Tres aciertos con el mismo reactivo solo dan una razón de verosimilitud de 4 si el modelo es consistente.
- **¿Se puede arreglar?** parcial
- **Arreglo:** Auditar cada marca con 12 o más reactivos independientes por modelo (cliques distintos) y unos 6 ensayos trampa. Con umbral de 8 de 12 el falso positivo baja a 0.3 % y la sensibilidad queda entre 72 % y 100 %. Son unas 126 llamadas en vivo con 7 modelos (centavos, pero más latencia: mostrar barras que se llenan). Presentar una estimación con intervalo, no un semáforo, y vender la auditoría como 'posición dentro de la cohorte'. Aun así los intervalos por marca serán anchos.

### El resultado principal (AUC de 0.80, acantilado de corte, umbral del 50 %) depende de una tasa de reconocimiento en la cola larga que nadie ha medido, y con tasas plausibles no se detecta.

- **Evidencia:** Ninguna de las tres revisiones hizo una sola llamada a un modelo. Con la regla de 2 de 3, el AUC máximo con un predictor PERFECTO de la memoria real es 0.5 + 0.5·π/(π+(1−π)g): si reconoce 5 % de las marcas da 0.59-0.63; con 10 %, 0.65-0.71; para llegar a 0.80 hace falta que el modelo reconozca de verdad entre 19 % y 27 % de la muestra. Acantilado: con 430 marcas por lado (12 meses) y piso de 0.25 la potencia es 0.24 si reconoce 5 % y 0.68 si reconoce 10 %; con el piso real de 0.45 baja a 0.12 y 0.37. Por mes (36 marcas) la potencia no pasa de 0.28 ni con 20 %: la gráfica 'recuerdo por mes de lanzamiento' será ruido. Indicios en contra: la mediana de posición de centralidad de estos dominios está entre 10 y 30 millones; Discovered Labs encuentra ausente a la mitad de marcas SaaS ya establecidas; y Fractl (jul 2026, visto solo por un snippet de búsqueda porque su página se movió) reporta que, quitando la familiaridad del nombre, el volumen de entrenamiento explica cerca de 3.5 % de lo que el modelo sabe (r = 0.19).
- **¿Se puede arreglar?** parcial
- **Arreglo:** Piloto de menos de USD 10 el día 1, antes de construir nada (ver pruebas). Sobremuestrear alta tracción (en 2024 solo hay unos 290 lanzamientos con 50 puntos o más, dominio propio y patrón), agregar por semestre y no por mes, incluir un modelo grande, quitar H1 y el ED50 de las promesas, y redefinir el éxito como 'instrumento calibrado más cuánto sobreestiman las auditorías ingenuas', que ya tiene resultado aunque la memoria de cola larga sea casi cero.

## Defectos serios

### El placebo está contaminado: 'lanzado después del corte' no significa 'imposible de conocer'.

- **Evidencia:** De 5,639 dominios de Show HN de sep-nov 2026, 22.2 % ya estaba en el grafo de dominios de Common Crawl de mar-may 2026 (anterior al corte de jun 2026) y 17.1 % en el de un año antes; entre los de 50 puntos o más, 25.5 % en ambos. En una muestra de 600 dominios, 17.3 % de los de 10 puntos o más ya tenía una historia en HN antes del corte y 11.3 % un Show HN previo (ejemplos: kapwing.com, vercel.com, adyen.com, sindresorhus.com). Reposts: 14.5 % de los dominios de 2024 tiene más de un Show HN en el año (1,861 de 10,145 lanzamientos). En los lanzamientos de mar-may 2026 con 50 puntos o más, 33 % de los dominios ya estaba en el grafo un año antes.
- **Arreglo:** Definir la fecha de nacimiento como el mínimo entre la primera historia del dominio en HN y la primera versión del grafo donde aparece. Usar como placebo solo dominios ausentes de todos los grafos previos al corte y sin historias previas (queda cerca de 75 %; unos 200 limpios con 10 puntos o más y patrón). Deduplicar por dominio y excluir dominios de empresas o personas con varios productos.

### El piso medido con lanzamientos de 2026 no vale para los de 2019-2025: la selección y el estilo de los títulos cambiaron.

- **Evidencia:** La fracción de Show HN con patrón 'Nombre – descripción' pasó de 35-43 % en los trimestres de 2024 a 59-66 % en 2026, y los títulos con raya de 25-33 % a 47-55 %. Con el mismo adivinador sin memoria, el piso por nombre es 53.5 % en la cohorte 2024 y 47.5 % en sep-nov 2026 (centroide: 72.8 % contra 65.9 %). Son 6 o 7 puntos de diferencia sin memoria de por medio, el mismo tamaño que el efecto buscado si el modelo reconoce 10 % de las marcas.
- **Arreglo:** No comparar cohortes distintas contra un piso común. El piso de cada reactivo sale de un modelo cuyo corte es anterior al lanzamiento (gpt-4o-mini para todo lo de 2024 en adelante, Haiku 4.5 para mar 2025 en adelante) y la memoria se estima con efecto fijo de reactivo.

### La 'dosis' (rank del dominio) está mal medida justo donde importa.

- **Evidencia:** (a) En la muestra de la revisión anterior (cc_matches_2023.tsv) la parte alta son plataformas ajenas al producto: instagram, linkedin, apple, vimeo, amazonaws, shopify, reddit, spotify, npmjs, twitch, carrd, gumroad, vercel, replit. Hay 62 en el top-10k y 108 en el top-100k, casi todos de ese tipo, así que 'las 284 en el top-1M' y la cobertura de 92 % están infladas. Con la sección privada de la Public Suffix List y una lista de plataformas, el dominio propio es 46-58 % de los Show HN y dominio propio más patrón, 22-35 %. (b) Para lanzamientos del trimestre previo al corte, la cobertura en el grafo más cercano es 81 % (marzo), 75 % (abril) y 58 % (mayo), con mediana de posición cerca de 30 millones de 119 millones: casi sin varianza donde vive el experimento natural. (c) Solo 5.5 % está en el top-1M. (d) El dominio no es el producto en sitios personales y subproductos de empresas.
- **Arreglo:** Filtrar con la PSL privada y una lista de plataformas. Sumar una dosis con fecha y gratis: menciones del dominio en comentarios de HN antes de cada corte (Algolia con filtro de fecha funciona: ollama.com pasa de 0 a 58, 159 y 308 en los cuatro cortes). Usar el rank de Common Crawl en cubetas (ausente, más de 10 M, 1-10 M, top-1M) y no prometer un umbral fino.

### Nombres ambiguos y extracción sucia.

- **Evidencia:** 68 % de los nombres es de una sola palabra; 10 % del total es una palabra de diccionario (15 % entre los de 50 puntos o más); hay 2.4 % de colisiones exactas dentro de solo 10 mil productos (atlas x4, relay x4, nexus x3, axiom x3, ember x3, weave x3); la regex devuelve 'nombres' como 'a free', 'my first app' o 'show hn'; y en 27 % de los casos el nombre no aparece en el dominio. En la prueba de la demo, 'Bolt' devolvió un lenguaje de scripting en C y no bolt.new.
- **Arreglo:** Excluir palabras de diccionario y nombres con colisión, exigir que el nombre esté contenido en el dominio, limpiar la regex con una lista de frases genéricas e incluir el dominio en el enunciado, midiendo su fuga con los ensayos trampa.

### La ruta 'el público nombra un producto' falla en 24 de 30 casos.

- **Evidencia:** Probé 30 nombres que un salón diría (Twitch, Notion, Figma, Cursor, Supabase, Stripe, Duolingo, Rappi, Kavak, entre otros): solo 6 tienen un Show HN cuyo nombre coincide (Obsidian, Zed, Excalidraw, Plausible, Ollama y 'Bolt', que es otro producto). Twitch no tiene Show HN. Los títulos además están congelados en el lanzamiento ('Ollama – Run LLMs on your Mac', 'Zed – ... Now in public beta'). La latencia de Algolia sí cumple: mediana 0.44 s, máximo 1.27 s.
- **Arreglo:** Menú con autocompletar limitado a 300-500 marcas con reactivos ya construidos y unas 20 famosas precargadas; sin texto libre. Modo 'replay' con respuestas grabadas que se activa con una bandera y usa la misma interfaz. Llevar hotspot propio.

### Validez de constructo y valor para el founder: se mide reconocer un eslogan de lanzamiento, no ser recordado ni recomendado.

- **Evidencia:** La opción correcta es el título literal de HN, que está en todos los corpus de entrenamiento, y la tarea es reconocerlo entre cuatro. Según Graphite y geoSurge (citados en la ficha), lo que predice la recomendación es el recuerdo espontáneo. Ya existen auditorías sin búsqueda, alguna gratuita (ModelRank), y Fractl ya usó gemelos inventados para controlar la familiaridad del nombre (dato de snippet).
- **Arreglo:** En una submuestra de 300 marcas correr también el recuerdo espontáneo por categoría y la pregunta abierta '¿conoces X?', y reportar la escalera reconocimiento, recuerdo y (como réplica) recomendación. Posicionar el proyecto como auditor de auditorías, no como una auditoría más.

### Docker en máquina limpia: imagen pesada, descargas en el arranque y nada útil sin llaves.

- **Evidencia:** torch 2.15.0 en PyPI pesa 484 MB (Linux aarch64) y 539 MB (x86_64), y en x86_64 declara además dependencias de NVIDIA/CUDA. Mi entorno con sentence-transformers ocupó 1.1 GB. `docker info` no devolvió datos del daemon (Docker Desktop apagado): nadie ha levantado el Compose. El modelo de embeddings se baja de Hugging Face al arrancar, y sin llaves de 3 proveedores no hay sondeo. El disco libre de la laptop bajó de 24 a 13 GiB durante esta sesión por los temporales del flujo de trabajo (7.2 GB en el scratchpad).
- **Arreglo:** Embeddings con fastembed u onnxruntime (wheels de 23-28 MB) o precalculados en el snapshot; modelo horneado en la imagen; modo replay que corre el pipeline completo con respuestas grabadas sobre un extracto; CI en GitHub Actions (amd64) que haga `docker compose up` y consulte /health en menos de 5 minutos; límite de memoria por contenedor; limpiar el scratchpad antes de empezar.

### Cuentas, límites y demasiadas rutas de integración.

- **Evidencia:** No hay ninguna llave. Anthropic: las organizaciones nuevas pueden empezar en un 'Evaluation tier' con límites menores a los publicados, y hay 'ramp limits' que devuelven 429 ante ráfagas (los lotes están exentos). En el tier Start, Opus 5.5 y Haiku 5.5 tienen 4,000 RPM y 2 M de tokens de entrada por minuto, y los modelos 4.x, 1,000 RPM; los lotes admiten 100,000 solicitudes, tardan hasta 24 h y guardan resultados 29 días. OpenAI: los tiers dependen de la compra de créditos (Build USD 5, Launch USD 100, Grow USD 500) y la guía no publica el límite de cola de lotes (solo se ve en la consola). Gemini: el Tier 1 permite 10 M de tokens encolados en Flash-Lite (caben los 4.7 M) y el Tier 2 pide USD 100 y 3 días. Siete modelos por dos rutas (síncrona y lote) son 14 rutas de código con reglas distintas: Opus 5.5 no apaga el thinking ni acepta tool_choice forzado, `effort` da error en Haiku 4.5 y `temperature` devuelve 400.
- **Arreglo:** Quitar los lotes: con 1,000-4,000 RPM, las sondas de un modelo salen en 4 a 15 minutos con asyncio y un semáforo, y el descuento que se pierde es de menos de USD 50. Bajar a 5 modelos. Crear las cuentas y comprar créditos hoy, y confirmar el tier real y los RPM en cada consola antes de planear el sondeo.

### Calendario: el bucle de validación del instrumento toma el triple y la autorización sigue pendiente.

- **Evidencia:** Si el examen cae el 7 de diciembre quedan 12 días. El plan da 2 días (4 y 5) a construir reactivos, pilotear y revisar a mano, y su propio criterio de muerte se dispara con certeza (defecto fatal 1), lo que obliga a rediseñar. El modelado estadístico tiene 2 días para un estimador que hoy no está definido.
- **Arreglo:** Compuertas con fecha: día 1, piloto de señal; día 4, piso de 30 % o menos con cliques; día 6, sondeo completo. Versión mínima acordada de antemano por si el examen es el 7: una familia (Haiku 4.5 y 5.5) más gpt-4o-mini como adivinador, 1,200 marcas, sin dosis-respuesta y demo con menú.

### Privacidad y contenido falso sobre terceros.

- **Evidencia:** Entre los 'lanzamientos' hay sitios personales (jgthms.com, sindresorhus.com, dmitrybrant.com, migdal.pl): ahí la 'marca' es una persona identificable. La demo de pregunta abierta produce descripciones inventadas de empresas reales.
- **Arreglo:** Excluir dominios personales del dataset publicado, no guardar ni publicar las respuestas abiertas, dejar la web pública solo con agregados y dar la auditoría individual a petición, con correo de baja.

### El costo se triplica con los arreglos y se concentra en el modelo grande.

- **Evidencia:** Cliques rotados más ensayos trampa llevan a unas 12 sondas por marca: 36 mil por modelo con 3,000 marcas. Sin lotes, los modelos chicos cuestan menos de USD 5 cada uno; Opus 4.6, unos USD 63 de entrada (12.6 M de tokens a USD 5); Opus 5.5, unos USD 50 de entrada más USD 108-360 de razonamiento (150 a 500 tokens por sonda a USD 20 por millón), que nadie ha medido.
- **Arreglo:** Usar el modelo grande solo en una submuestra de 600 marcas, medir tokens de razonamiento en el piloto y poner topes de gasto por proveedor. Total esperado: USD 150-300.

## Pruebas antes de comprometerse

- Hoy: pedir la autorización del profesor con la tesis reformulada ('cuánto de lo que un LLM parece recordar es adivinación'). Abandono: si el 27 de noviembre no hay respuesta, pasar a otra candidata.
- Día 0-1: abrir cuentas de pago en los 3 proveedores, comprar créditos (USD 100 en OpenAI para el tier Launch) y hacer 20 llamadas síncronas con salida estructurada por modelo, anotando tier real, RPM y tokens de razonamiento. Abandono del diseño por generaciones: si no quedan al menos 2 pares invocables de la misma familia (Haiku 4.5 ya pasó su fecha mínima de retiro).
- Día 1, piloto de señal (menos de USD 10): 400 lanzamientos de 2022-2024 con 50 puntos o más y 200 controles limpios posteriores al corte, con reactivos de cliques rotados y 4 reactivos por marca, en el modelo más grande disponible y en uno chico. Abandono: si el acierto antes del corte menos el de después es menor a 8 puntos en el modelo grande (equivale a que reconoce menos de 10-16 % de las marcas), la memoria de cola larga no es medible con este tamaño: cambiar la población (YC, top de Product Hunt) o dejar la idea.
- Día 1-2, piso sin memoria: sobre los reactivos nuevos, el adivinador de centroide debe dar 25 ± 3 % y el de nombre 35 % o menos; el modelo más viejo, sobre lanzamientos posteriores a su corte, 35 % o menos. Abandono: si tras dos rediseños (día 4) el modelo viejo sigue arriba de 45 %.
- Día 2, ensayos trampa: en 100 marcas famosas, 90 % o más de acierto con la descripción presente y 80 % o más de 'ninguna' con la descripción ausente. Si los modelos no usan 'ninguna', se descarta ese diseño y queda solo la diferencia entre generaciones.
- Día 2, demo: 20 marcas del menú pasan por /audit con 12 reactivos por modelo usando la red del celular, con percentil 95 menor a 20 s, y el modo replay da el mismo resultado sin red. Abandono del sondeo en vivo (no del proyecto): si no se cumple, la demo corre en replay y solo un caso va en vivo.
- Día 3, Docker: build limpio en GitHub Actions (amd64) en menos de 5 minutos, imagen de menos de 1.5 GB y `docker compose up` sin llaves sirve el tablero en menos de 2 minutos. Si no se logra, quitar torch de la imagen y precalcular los embeddings.

## Comprobaciones hechas

- Bajé de Algolia (gratis, sin llave) todos los Show HN de 2024 (17,616, el mismo conteo que la revisión anterior), de mar-may 2026 (11,507) y del 1 sep al 24 nov 2026 (11,641), con consultas por día y sin topar el límite de 1,000.
- Dominio propio tras filtrar con la sección privada de la Public Suffix List y una lista de plataformas: 57.6 % (2024), 45.8 % (mar-may 2026) y 54.2 % (sep-nov 2026). Dominio propio más patrón de título: 22.1 %, 27.3 % y 34.8 %.
- Simulación del reactivo del plan con adivinadores sin memoria sobre 10,154 productos reales: centroide 63.0 % (41.2 % con TF-IDF), nombre por embeddings 38.3-50.8 % (32.4-45.0 % tras quitar solapes de tokens), solape de tokens 35-37 %, clasificador de estilo 22.4 % en objetivos de 3 puntos o menos contra 31.8 % en 50 o más. El largo de la descripción no delata (unos 43 caracteres en todas las bandas).
- Arreglos probados: con 'ancla oculta' la regla inversa acierta 42.9 % (no sirve); con cliques rotados el adivinador de centroide da 25.0 % en 1,936 reactivos (484 cliques).
- Streaming de dos versiones del rank de dominios de Common Crawl con curl | gunzip | awk: cc-main-2026-mar-apr-may (2.35 GB, 118.8 M de dominios, 375 s) y cc-main-2025-mar-apr-may (2.87 GB, 156.1 M, 439 s), con 4 descargas simultáneas en la laptop y sin guardar los archivos.
- Contaminación del placebo: 22.2 % de los dominios posteriores al corte ya estaba en el grafo previo al corte y 17.1 % en el de un año antes; 17.3 % de los de 10 puntos o más tenía historia previa en HN (muestra de 600).
- Cobertura de la dosis en el grafo más cercano al corte para lanzamientos de mar, abr y may 2026: 81 %, 75 % y 58 %, con mediana de posición cercana a 30 millones.
- Reposts: 14.5 % de los dominios de 2024 tiene más de un Show HN en el año; 8.0 % en las 12 semanas de sep-nov 2026.
- Deriva del estilo de títulos: patrón 'Nombre – descripción' en 35-43 % de los Show HN de 2024 contra 59-66 % en 2026; el piso del adivinador cambia 6-7 puntos entre cohortes.
- Nombres: 10 % son palabra de diccionario, 2.4 % colisiona con otro producto de la muestra y en 27 % el nombre no aparece en el dominio.
- Ruta de la demo: de 30 productos conocidos, 6 tienen un Show HN con ese nombre y uno de ellos es otro producto; latencia mediana de Algolia 0.44 s.
- Proxy de exposición con fecha: el conteo de menciones de un dominio en comentarios de HN antes de cada corte funciona en Algolia (plausible.io 303, 317, 334, 356; ollama.com 0, 58, 159, 308).
- Revisé la muestra de la revisión anterior (cc_matches_2023.tsv): su parte alta son plataformas (instagram, linkedin, apple, entre otras), con 62 dominios en el top-10k y 108 en el top-100k.
- Embeddings en la M2: MiniLM cargó en 12.2 s y codificó 8,845 textos en 13.6 s con 372 MB de memoria; cabe en CPU.
- PyPI: torch 2.15.0 pesa 484 MB (aarch64) y 539 MB (x86_64) y declara dependencias CUDA; onnxruntime 1.32.0 pesa 23-28 MB.
- Documentación oficial leída hoy: límites de Anthropic (Evaluation tier, ramp limits, tier Start, lotes), guía de límites de OpenAI (tiers por compra de créditos; no publica la cola de lotes) y límites de Gemini (Tier 1 con 10 M de tokens encolados en Flash-Lite). Mi recuerdo de que OpenAI pedía 7 días para subir de tier ya no aparece en su guía, así que no lo uso.
- Referencia de la API de Claude: precios, retiros y reglas de thinking, effort y temperature coinciden con lo que dice la ficha.
- Aritmética: piso de 2 de 3, techo de AUC con etiqueta ruidosa, potencia del acantilado con pisos de 0.25, 0.45 y 0.60, y resolución de la auditoría con 3 a 20 reactivos.
- No verificado: no hice llamadas de pago, así que no medí la tasa real de reconocimiento, la latencia, los tokens de razonamiento ni cómo adivina un LLM. La API de arXiv respondió vacío; el estudio de Fractl solo lo vi en un snippet; no levanté ningún contenedor.
- Mis scripts (pm_*.py, pull_showhn.py, build_domains.py) están en (tmp)/scratchpad/mm_review/scripts y los datos en (tmp)/scratchpad/mm_review/data. Otro revisor usó la misma carpeta; sus archivos no los toqué. Borré el entorno de Python que creé (1.1 GB): para repetir las pruebas hay que reinstalar scikit-learn, tldextract y sentence-transformers.

## Mejor versión

Memory Moat como auditor de auditorías. Tesis: cuánto de lo que un LLM parece recordar de un producto es adivinación, y cuánta memoria gana una generación nueva.

Alcance: unos 1,500 lanzamientos de Show HN con dominio propio nacido con el producto (ausente de HN y del grafo de Common Crawl antes del lanzamiento) y nombre no ambiguo, sobremuestreando los de 10 puntos o más. Se suman unos 300 controles limpios de sep-nov 2026 y 50 marcas famosas. Cuatro o cinco modelos en pares de la misma familia (Haiku 4.5 y Haiku 5.5; gpt-4o-mini y gpt-6-luna) y un modelo grande en una submuestra de 600. Reactivos en cliques rotados del mismo trimestre y banda de puntos, 4 por marca más 2 ensayos trampa con opción 'ninguna', con las opciones parafraseadas por un mismo modelo. Son 9 a 11 mil sondas por modelo, síncronas con asyncio y sin lotes.

Resultado principal:
1. El factor de inflación de tres instrumentos sobre las mismas marcas: pregunta abierta, opción forzada ingenua y opción forzada calibrada. Incluye la demostración, ya medida, de que un modelo de embeddings de 22 M de parámetros sin memoria 'reconoce' 63 % de los productos con el diseño ingenuo y 25 % con el calibrado.
2. La ganancia de memoria entre generaciones, como diferencia en diferencias sobre los mismos reactivos (lanzados entre los dos cortes contra lanzados después de ambos), por banda de huella: puntos de HN, menciones en comentarios de HN antes del corte y cubeta del rank de Common Crawl, con bootstrap por marca.
La curva en S y el umbral solo entran si el piloto muestra que el modelo reconoce 20 % o más en la banda alta. H1 (AUC) y H4 quedan fuera.

Demo de 8 a 10 minutos:
- En la laptop y sin red, el adivinador sin memoria contesta el instrumento ingenuo y acierta cerca de 60 %; se cambia al calibrado y cae a 25 %. Es determinista.
- En vivo, una marca elegida de un menú con autocompletar de unas 300: 5 modelos por 12 reactivos más trampas, con barras e intervalo que se llenan.
- Un Show HN limpio de la semana, con barras en el piso.
- Precalculado: ganancia entre generaciones por banda de huella y el gancho de Show HN (de 17,616 lanzamientos en 2024 a 45,644 en 2026, y títulos formulaicos de cerca de 40 % a 65 %).
- Arquitectura y los tres artefactos que se cazaron con datos como 'qué fue difícil'.
Plan B: modo replay con respuestas grabadas en la misma interfaz, hotspot propio y video.

Ingeniería: Compose con postgres, redis, api y worker; embeddings con onnxruntime o precalculados; `docker compose up` sin llaves corre el pipeline completo en replay sobre un extracto y sirve el tablero en menos de 2 minutos; CI en amd64.
