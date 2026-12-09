# Ataque a Quitafuentes (Knockout) — lente: sinodal

Recomendación: **construir_con_cambios**

## Veredicto

Tal como está escrita, incluso con los recortes de la revisión de factibilidad, no debe construirse. El mapa por par consulta-marca-dominio no tiene potencia: el efecto mínimo detectable real es de 26-36 pp tras FDR, contra efectos plausibles de un dígito por dilución y redundancia. El knockout en vivo de 30+30 es indistinguible de su placebo una de cada cinco veces, en un salón sin internet. Lo que queda después de la presentación es un snapshot que no acepta una consulta nueva. Y la 'lista de acción' para la marca retadora no se sigue de un experimento que mide necesidad y no suficiencia. Los puntajes califican esa versión. El instrumento sí es bueno y, hasta donde pude buscar, nadie lo ha usado así: datos reales, costo bajo (~USD 0.02 por corrida) y una metáfora de demo excelente. Sobrevive si cambia de titular: de 'kingmakers por dominio' a 'curva y radio de fragilidad con piso de memoria', de la marca retadora al auditor o a la marca líder, y de estudio de 72 horas a herramienta que audita cualquier consulta y corre cada noche. Recomiendo construirla solo con esos cambios y solo si el piloto de los tres mundos del día 1 (~USD 26, medio día) muestra que quitar fuentes mueve algo. Si no mueve nada, se abandona ese mismo día por otra candidata.

## Puntajes

- novedad_real: 6
- complejidad_tecnica: 6
- factibilidad_en_2_semanas: 5
- ajuste_al_curso: 5
- fuerza_de_la_demo: 4
- conexion_con_la_narrativa: 6
- valor_para_un_usuario_real: 4

## Defectos fatales

### El resultado principal (mapa de kingmakers por par consulta-marca-dominio) casi seguro sale vacío con el N planeado, y el 'nulo bien potenciado' que se ofrece como respaldo no es alcanzable.

- **Evidencia:** Lo calculé. (1) Con 200 corridas por consulta y bloqueo con p=0.3 el error estándar por par es 7.7 pp; después de Benjamini-Hochberg con q=0.10 sobre 360-720 pruebas el efecto mínimo detectable queda en 26-36 pp, no en los 22 pp que dio la revisión de factibilidad sin corregir. (2) La métrica de éxito de la ficha pide un mínimo detectable de 10 pp o menos: eso exige unas 930 corridas por consulta sin corrección y unas 1,400 con FDR. (3) Lo que se mide es intención de tratar: efecto = tasa de recuperación del dominio x efecto cuando sí se recupera. Un dominio que entra en 40 % de las corridas necesita un efecto condicional de 65 pp para dar 26 pp. (4) Redundancia: al bloquear un dominio el buscador rellena con el siguiente, que suele decir lo mismo. La ficha misma cita que 69 % de los listicles citados no logran la recomendación, y la auditoría de 37,000 corridas (arXiv 2605.27439, que la prueba de novedad no vio) reporta que las marcas líderes aparecen en casi toda recuperación pero ganan solo 25-41 % de los espacios. (5) La prueba agregada (pi0 de Storey) que propuso el revisor de factibilidad dice si existen efectos, no cuáles; el producto prometido es justo el 'cuáles'. (6) La regla de paro original (semiancho menor de 5 pp) pide 768 corridas por brazo: unas 92,000 corridas para 5 candidatos en 12 consultas.
- **¿Se puede arreglar?** parcial
- **Arreglo:** (a) Cambiar la unidad de inferencia a (vertical, marca, dominio) con un modelo lineal agrupado y efectos fijos por consulta: 1,200 corridas dan un error estándar de ~3.1 pp y un mínimo detectable de ~11 pp con ~100 pruebas. Ojo: el revisor de factibilidad, al cambiar el modelo jerárquico por 'un modelo por consulta', quitó justo el agrupamiento que daba potencia. (b) Comprar potencia: a ~USD 0.02 por corrida en Haiku, 1,000 corridas por consulta en 8 consultas cuestan ~USD 180; el límite real es el rate limit de búsqueda, no el dinero. (c) Pasar el titular a knockouts acumulados (curva Quitafuentes: top-1, top-3, top-8, top-16 y libro cerrado), donde los efectos son grandes y bastan ~60 corridas por nivel. (d) Decidir entre mapa por dominio y curva con el piloto del día 1. Queda en 'parcial' porque si el mundo real es redundante, ningún N razonable rescata el mapa por dominio.

### El knockout en vivo, tal como está planeado (30 contra 30, cuatro tarjetas, placebo en vivo), muestra ruido y depende de una red que el salón no tiene.

- **Evidencia:** Simulación binomial exacta, 200,000 repeticiones. Un kingmaker real de 20 pp solo da un intervalo que excluye 0 en 35 % de las demos, y en 12 % se ve de 5 pp o menos, o con el signo contrario. El placebo se mueve 15 pp o más en 24 % de las demos. Con 6 marcas en pantalla, alguna barra del placebo se mueve 15 pp o más en 81 % de las demos (20 pp o más en 53 %). El placebo muestra una diferencia mayor que un kingmaker real de 20 pp en 21 % de los casos: el público no puede distinguir la tarjeta placebo. Además, el material del curso dice 'en el aula no hay internet' (../notas-clase/11_computo_y_concurrencia.md, línea 5747): el momento central depende de red, cuota y una API de pago.
- **¿Se puede arreglar?** si
- **Arreglo:** En vivo solo contrastes de efecto grande ya validados en el panel (30 pp o más): knockout acumulado de top-8 contra control, o búsqueda contra libro cerrado. Una sola barra (la marca líder) y 40-60 corridas por brazo. El placebo se enseña precalculado con n grande, no en vivo. Abrir con 'la misma pregunta 20 veces en paralelo, 20 listas distintas' para que el ruido sea parte del relato y no una sorpresa. El modo replay sin red es el camino principal, ensayado; el hotspot es el extra.

### Es un estudio con tablero, no un artefacto: después de la presentación queda un snapshot congelado que no acepta una consulta nueva.

- **Evidencia:** El plan concentra el panel en 48-72 h y 'make demo' carga un snapshot. El revisor de factibilidad quitó 'el vertical que dicte el profesor' porque la extracción de marcas necesita una tabla de alias hecha a mano. Un vertical nuevo cuesta ~2,800 corridas (~USD 60) más horas de etiquetado. El temario dice: 'Este es un curso sobre construir cosas que funcionan más de una vez' (../notas-clase/1_introduccion.md, línea 165). La primera pregunta de un profesor ingeniero será '¿puedo poner mi propia consulta?', y hoy la respuesta es no.
- **¿Se puede arreglar?** si
- **Arreglo:** Modo 'quitafuentes audit "<consulta>" --budget 3' (CLI y formulario web): extracción de marcas de vocabulario abierto, sin tabla de alias (canonización por reglas y agrupamiento); 20 corridas de línea base, 20 a libro cerrado y 3 niveles de knockout acumulado de 20; reporte de fragilidad en 2-3 minutos por ~USD 2. Más un servicio programado que repite el panel base cada noche desde el día 2 (~USD 5 al día): deja 10 o más días de serie con la deriva de fuentes, prueba que el pipeline corre más de una vez y que no se hizo la víspera.

### La decisión que se le promete al usuario principal (la marca retadora) no se sigue de lo que el sistema mide.

- **Evidencia:** La ficha promete '5 fuentes donde está ausente, ordenadas por efecto causal' con 'efecto esperado en puntos'. Un knockout mide necesidad: cuánto pierde una marca que ya aparece cuando se quita una fuente que ya la menciona. No identifica suficiencia: cuánto ganaría otra marca si lograra aparecer ahí. Una marca retadora con probabilidad base cercana a 0 no puede bajar (efecto piso): en arXiv 2605.27439, 48-52 % de las marcas de los niveles bajos nunca aparecen en 37,000 corridas. El instrumento informa al líder y al auditor, no al retador. Se suma que lo medido es Claude Haiku por API, cuyo buscador de fondo sería Brave (indicio secundario, no verificado de primera mano), no ChatGPT ni Google, donde está el tráfico; el reporte E del propio proyecto dice: 'la respuesta de la API no es igual a la que ve un usuario en la interfaz, y lo que se quiere medir es la interfaz'.
- **¿Se puede arreglar?** si
- **Arreglo:** Cambiar de usuario y de promesa: auditor, investigador o marca líder que quiere saber 'a cuántas fuentes estoy de perder la recomendación' (radio de fragilidad y piso de memoria). Quitar la 'lista de acción' para la retadora, o condicionarla a un brazo de suficiencia con allowed_domains (¿a quién recomienda el motor si solo lee esta fuente?) presentado como cota, no como pronóstico. OpenAI como segundo motor desde el inicio si pasa la prueba de vida (ahí tool_choice required sí fuerza la búsqueda), para que el resultado no sea 'solo Claude Haiku'.

## Defectos serios

### H3 ('citar no es causar') está sesgada a confirmarse por puro ruido.

- **Evidencia:** Simulación con 32 dominios (16 por vertical) y efectos reales con desviación de 4 pp. Aunque la correlación real entre citas y efecto sea 0.8, la Spearman observada tiene mediana 0.46 (intervalo de 90 %: 0.19 a 0.67) con error de estimación de 5.5 pp, y 0.35 con 7.7 pp. Una correlación 'débil' sale aunque sea fuerte.
- **Arreglo:** Corregir por atenuación con la fiabilidad de mitades (que ya está entre las métricas), reportar el intervalo, o degradar H3 a descriptivo. Mejor: reportar efecto por exposición (efecto / tasa de recuperación) y compararlo con el predictor ingenuo 'frecuencia de recuperación'.

### La cascada 'memoria + resto de la web + dominios' no es una identidad y no reparte causas.

- **Evidencia:** El brazo a libro cerrado es otra configuración del producto, no 'la parte de memoria' de la respuesta con búsqueda. Con causas redundantes (memoria y recuperación, cada una suficiente) el reparto depende del orden del telescopio. Para marcas grandes la probabilidad a libro cerrado puede superar a la de búsqueda y dar barras negativas, y el techo (marca al 95 %) se lee como memoria. El contraste con y sin búsqueda ya está en Graphite, Monaco et al. e Ibrahim y Zaki.
- **Arreglo:** Mostrar por marca tres probabilidades crudas con intervalo (libro cerrado, top-16 bloqueado, completo), sin porcentajes 'de memoria'. La suma se usa como prueba de aditividad, no como resultado.

### Dos estimandos distintos bajo el mismo nombre de 'efecto del dominio'.

- **Evidencia:** El cribado con p=0.3 estima el efecto de un dominio promediado sobre mundos donde además faltan ~6 de los otros 20 dominios; la confirmación A/B mide quitar uno solo contra el mundo real. Con redundancia el primero es mayor que el segundo, así que la métrica 'el cribado predice la confirmación (rangos de 0.5 o más)' puede fallar por diseño y no por ruido. La prueba de novedad lo trató como verificación interna, no como dos preguntas distintas.
- **Arreglo:** Elegir el estimando del titular y decirlo: quitar uno solo para 'si esta fuente desaparece'; coaliciones solo para la curva acumulada y la prueba de aditividad.

### El placebo no controla lo que tiene que controlar.

- **Evidencia:** Los placebos son dominios que nunca se recuperan, es decir, oscuros. Si el modelo ve la lista de bloqueados (sin verificar; la documentación que leí no lo dice), bloquear reddit.com o g2.com tiene una saliencia que un dominio oscuro no tiene. La documentación tampoco dice si el filtro rellena o recorta resultados.
- **Arreglo:** Segundo placebo con dominios famosos pero irrelevantes para la categoría; sonda directa en 20 corridas ('¿qué dominios no puedes consultar?'); comparar número de resultados y texto de las consultas por brazo.

### Resultados triviales o tautológicos posibles.

- **Evidencia:** Entre los 16 dominios más recuperados estarán los de las propias marcas (bloquear hubspot.com baja a HubSpot). Y el 'kingmaker' puede ser simplemente el primer resultado del buscador de fondo para la consulta que escribe el modelo: Chen y Koudas ya muestran que la recuperación explica 32 % contra 2.8 % de las propiedades de la página. Eso sería SEO de siempre y propiedad del buscador, no del modelo. Además el signo de un efecto depende de qué entra en lugar de lo bloqueado.
- **Arreglo:** Separar dominios propios de terceros; reportar efecto por exposición; comparar contra el predictor ingenuo y, si predice igual, decirlo como hallazgo.

### 'Dominio' no es 'fuente', y la ablación por URL que la ficha recorta no cuesta más.

- **Evidencia:** reddit.com, youtube.com y g2.com son plataformas con miles de páginas que dicen cosas distintas; 'consigue cobertura en reddit.com' no es una acción. Verifiqué en la documentación de server tools de Claude que blocked_domains acepta subrutas y comodines en la ruta para web search ('example.com/blog' cubre 'example.com/blog/post-1'; válido 'example.com/*/articles').
- **Arreglo:** Segunda etapa a nivel de ruta para los 3-5 dominios-plataforma con efecto: bloquear el subreddit, la categoría o la página concreta.

### Ajuste al curso: la infraestructura es decorativa y lo difícil cae fuera del temario.

- **Evidencia:** Una sola fuente de datos (la API del motor) llamada ~6,000 veces; ~6,000 filas. Redis Streams con consumer groups y multiprocessing no hacen falta a esa escala. La ficha pone la extracción con un LLM (espera de red) en un pool de multiprocessing, lo contrario de lo que enseña la unidad 11; el bootstrap sobre 6,000 filas se vectoriza en menos de un segundo. Lo difícil es diseño experimental, que no es del curso; el revisor de factibilidad lo dijo como virtud, pero para el profesor es el riesgo.
- **Arreglo:** Que la ingeniería cargue peso real: controlador de knockout secuencial (cada ronda depende de qué fuentes sustitutas aparecieron: trabajos dependientes, estado, reanudación tras matar el worker sin pagar dos veces), panel nocturno programado, y pipeline de páginas pivote (HTML a texto a reglas regex) como segunda fuente. Medir y mostrar dónde pasa el tiempo; quitar lo que no se justifique con un número.

### Tras los recortes, el MVP no mide nada sintético ni manipulado, y su entregable estrella es un mapa de objetivos.

- **Evidencia:** El detector de IA salió del MVP y H4 (listicle) quedó exploratoria. Lo que queda conecta bien con 'distribución', pero no con internet muerto. La 'lista de fuentes donde conseguir cobertura' le sirve igual a quien quiere sembrar contenido: tensión con la línea de alcance y con la tesis de la charla.
- **Arreglo:** Conservar en el MVP el tipado por reglas de la página pivote (propia, afiliación, contenido de usuarios, medio). Presentar el radio de fragilidad como superficie de ataque de la recomendación. Publicar agregados.

### Riesgo de rúbrica: 'datos simulados' y 'hecho con IA sin entender'.

- **Evidencia:** Los datos son respuestas de un LLM a prompts elegidos por el estudiante, y el resultado lo extrae otro LLM; un profesor puede leerlo como datos generados (el revisor de factibilidad lo dio por cumplido 'con holgura'). El curso exige: 'Debes poder explicar, sin ayuda [...] La IA vale para estudiar; la explicación es tuya' (unidad 11, anexo B). Preguntas que hoy no tienen respuesta: ¿el buscador rellena o recorta al bloquear?, ¿el modelo ve la lista?, ¿por qué una cola para 6,000 trabajos?, ¿qué pasa si mato el worker a media corrida y cuánto pago de más?, ¿si lo corro mañana da lo mismo?, ¿por qué importa Claude Haiku si la gente usa ChatGPT?, ¿qué es FDR en una frase?
- **Arreglo:** Preguntarlo explícitamente en el correo de autorización. Consultas tomadas de demanda real y documentadas. Estadística reducida a diferencia de proporciones con intervalo y BH. Ensayo de preguntas sin notas el día 5.

### La afirmación de novedad necesita dos ajustes más de los que pidió la prueba de novedad.

- **Evidencia:** (a) El resultado 'probabilidad de recomendación por muestreo repetido' ya está formalizado (BRP@k, Malthouse et al., arXiv 2609.16304) y la auditoría de 37,000 corridas (2605.27439) ya separa recuperación de recomendación con marcas reales en producción: el punto (2) de la prueba de novedad no es diferenciador. (b) Quitar una fuente de un buscador en producción para medir su valor tiene antecedente conceptual en McMahon, Johnson y Hecht (ICWSM 2017) y Vincent et al. (2019, 2021, 'data leverage'); confirmé que existen en OpenAlex, el método lo describo de memoria. No encontré a nadie que bloquee dominios por API para atribuir recomendaciones de marca: la afirmación estrecha sobrevive.
- **Arreglo:** Citar esas líneas y reclamar solo: aleatorización por coaliciones con filtros oficiales, validación del instrumento y curva de fragilidad medida en producción.

## Pruebas antes de comprometerse

- Día 0. Correo al profesor con cuatro preguntas: tema; si respuestas repetidas de una API de LLM cuentan como datos reales y no simulados; fecha exacta del final; si habrá red en el salón. Se abandona si considera los datos 'generados' o si no autoriza antes del día 2.
- Día 1, piloto de los tres mundos (~1,200 corridas, ~USD 26, Haiku 5.5, web_search_20250305, max_uses=2): 4 consultas x 5 brazos (línea base, top-1 bloqueado, top-5, top-16, libro cerrado) x 60 corridas. Agrupando las 4 consultas el error es ~4.6 pp. Si top-1 mueve a la marca líder o a la segunda 20 pp o más en al menos 2 consultas, el mapa por dominio es viable. Si solo mueven top-5 o top-16, el proyecto es la curva Quitafuentes y se quita el mapa. Se abandona la idea si top-16 mueve menos de 15 pp en 3 de 4 consultas y además búsqueda y libro cerrado difieren menos de 10 pp en las 3 marcas principales: no hay nada que atribuir y lo que queda ya lo publicaron Graphite y Monaco et al.
- Día 1, validez del instrumento (mismas corridas más ~80): fuga del dominio bloqueado en resultados o citas (0 en 300 o más corridas bloqueadas; se cambia de motor si pasa de 2 %); número de resultados por búsqueda igual entre brazos (más o menos 1); sonda '¿qué dominios no puedes consultar?' en 20 corridas; placebo famoso e irrelevante contra control. Se abandona la lectura causal por dominio si ese placebo difiere del control más de 10 pp agrupado.
- Día 1, concentración de la recuperación, sin costo extra: tasa de recuperación por dominio en la línea base. Si el dominio más recuperado entra en menos de 40 % de las corridas y el quinto en menos de 20 %, el efecto por dominio no llega a 10 pp por dilución: solo curva acumulada.
- Día 2, repetibilidad: repetir la línea base 24 h después (240 corridas, ~USD 5). Si el cambio entre días es más del doble del cambio entre dos mitades del mismo día, el panel entero debe caber en 24 h o menos y se retira cualquier 'lista de acción'.
- Día 2, extractor de vocabulario abierto: etiquetar a mano 100 respuestas de 4 categorías, una nunca vista (~2 h). F1 de 0.85 o más sin tabla de alias. Si no se alcanza, no hay modo 'audita cualquier consulta' y el proyecto vuelve a ser un estudio congelado: reconsiderar la candidata.
- Día 2, rendimiento de la demo: 80 corridas en paralelo con búsqueda desde la laptop con hotspot, terminadas en menos de 90 s y sin too_many_requests; revisar en la consola el límite de búsqueda web de la organización. Si no pasa, la parte en vivo es replay y hay que decidir si eso basta.
- Día 5, prueba de explicación: André explica sin notas, en 3 minutos, qué se bloquea, por qué 60 corridas, qué significa el intervalo, qué es el placebo y por qué hay una cola. Si no puede, se simplifica más la estadística antes de seguir construyendo.

## Comprobaciones hechas

- Leí completo sintesis/candidatas/quitafuentes.md (356 líneas), el índice de la investigación, las notas de fusión y los pasajes relevantes de los reportes D y E.
- Documentación viva de Claude (web-search-tool.md y server-tools.md, HTTP 200): allowed_domains y blocked_domains son excluyentes; los subdominios se incluyen; web search acepta subrutas y comodines en la ruta (la ablación por URL es viable); claude-haiku-5-5 está entre los modelos soportados; USD 10 por 1,000 búsquedas y las fallidas no se cobran; 'Claude determina cuándo buscar', ajustable con el system prompt. No dice si el filtro rellena o recorta resultados ni si el modelo ve la lista.
- La misma página menciona web_search_20260318 (con response_inclusion) además de 20250305 y 20260209: la corrección de las notas de fusión ('el tipo vigente es 20260209') está incompleta. No afecta si el panel usa la versión básica.
- Referencia de la API (skill claude-api, caché del 2026-11-03): precios de Haiku 5.5, Sonnet 5.5 y Opus 5.5 coinciden con la ficha; tool_choice forzado da 400 en Opus 5.5 y Sonnet 5.5 (Haiku 5.5 no aparece en esa lista: queda por probar); los parámetros de muestreo no por defecto dan 400, así que no se puede bajar la temperatura para reducir varianza.
- Novedad: 6 búsquedas web, 7 consultas a la API de arXiv (la primera tanda falló por usar http y la repetí por https), 10 a OpenAlex y 4 a GitHub. No encontré ningún trabajo, repo ni estudio de practicante que bloquee dominios por API para atribuir recomendaciones de marca.
- Trabajos cercanos que la prueba de novedad no listó (leí los abstracts): arXiv 2605.27439 (auditoría de 37,000 corridas), 2609.16304 (BRP@k), 2610.03195 (preferencia por fuente con reetiquetado), 2609.33065 (la exposición pasiva mueve decisiones hasta ~50 pp), 2611.06044 (auditoría contrafactual por enmascarado en recomendadores con búsqueda).
- Confirmé en OpenAlex que existen McMahon, Johnson y Hecht (ICWSM 2017), Vincent et al. (ICWSM 2019; CSCW 2021) y 'Data Leverage' (FAccT 2021); su método lo describo de memoria, no lo releí.
- El repo clixite/GEO-EU cita que Brave aparece como subprocesador de Anthropic (TechCrunch y Willison, marzo de 2025). Es un indicio secundario: no lo verifiqué de primera mano.
- Simulaciones propias en (tmp)/scratchpad/sim/power.py: error estándar y mínimo detectable del cribado con y sin FDR; corridas necesarias para la regla de paro original; comportamiento del knockout en vivo 30+30 con placebo y varias marcas; atenuación de H3. Los números están en los defectos.
- Notas del curso: el temario ('cosas que funcionan más de una vez', 1_introduccion.md línea 165), 'en el aula no hay internet' y 'Debes poder explicar, sin ayuda' (11_computo_y_concurrencia.md, anexo B). La rúbrica del proyecto final no está en las notas locales.
- Lo que NO hice: ninguna llamada de pago a las APIs. El comportamiento real del filtro (fugas, relleno, si el modelo ve la lista), los tokens por corrida y el límite de tasa siguen sin comprobar; para eso son las pruebas del día 1.
- El argumento de redundancia (que quitar un solo dominio mueve poco) es razonamiento apoyado en literatura, no una medición: el piloto de los tres mundos lo decide.

## Mejor versión

Quitafuentes pasa de 'mapa de kingmakers para marcas retadoras' a 'auditoría de fragilidad de las recomendaciones de un motor de respuesta'.

Resultado principal: la curva Quitafuentes por consulta y marca líder. Es la probabilidad de recomendación en línea base, con top-1, top-3, top-8 y top-16 fuentes bloqueadas, y a libro cerrado como piso. El orden es voraz: tras cada paso se recalcula qué fuentes sustitutas entraron. De ahí salen dos números: el radio de fragilidad (cuántas fuentes hay que quitar para que cambie la líder) y el piso de memoria.

Alcance:
- Un vertical con panel completo (8 consultas, 600-1,000 corridas cada una en Haiku 5.5, ~USD 150-250) y efectos por dominio solo a nivel vertical, con modelo agrupado y efectos fijos por consulta. El segundo vertical lleva solo curvas.
- OpenAI como segundo motor en una submuestra desde el inicio, si pasa la prueba de vida.
- La validación del instrumento es entregable de primera clase: fugas, relleno o recorte, cambio en las consultas, dos tipos de placebo.
- Knockout a nivel de ruta para dominios-plataforma.
- Tipado por reglas de la página pivote (propia, afiliación, contenido de usuarios, medio), sin detector de IA.

Artefacto que sobrevive a la presentación:
- 'quitafuentes audit "<consulta>" --budget 3': acepta cualquier consulta, extrae marcas sin tabla de alias y entrega un reporte de fragilidad en 2-3 minutos.
- Panel nocturno programado desde el día 2, con serie de deriva de fuentes.
- Todo idempotente y reanudable, con replay sin red.

Demo de 10 minutos:
1. La misma pregunta 20 veces: 20 listas distintas.
2. Curvas y mapa precalculados con intervalos y placebos.
3. En vivo o en replay: se quitan los bloques (top-8 contra control, 40+40, una sola barra, efecto ya validado de 30 pp o más) y se ve qué tipo de página sostenía la recomendación.
4. La torre que no se cae: una marca grande a la que se le quitan 16 fuentes y sigue igual.
5. Diez noches de deriva.
6. Arquitectura y lo difícil: validar el filtro, el ruido, la sustitución.

Los dos desenlaces sirven a la narrativa: o tres páginas sostienen la recomendación, o la máquina se repite sin leer la web.

Afirmación de novedad honesta: atribución contrafactual al estilo ContextCite y RAGE llevada a motores en producción a nivel dominio con los filtros oficiales, con precedente del instrumento en Search-Time Data Contamination y una métrica de resultado ya conocida (BRP@k).
