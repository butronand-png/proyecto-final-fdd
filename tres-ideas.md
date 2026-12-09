# Proyecto final FDD: tres ideas y cómo construirlas

25 de noviembre de 2026 · para decidir entre André y su compañero

## Recomendación

**No elijan hoy a ciegas. Las dos mejores ideas dependen de una prueba barata de un día; córranlas el jueves 26 y el viernes 27 y decidan el viernes por la noche.**

1. **Quitafuentes**, si pasa su prueba del día 1 (unos 30 dólares). Es la más nueva de las tres y la que habla más directo de distribución: mide quién decide lo que recomienda un motor de IA.
2. **Necrópolis**, si Quitafuentes no pasa. Es la más sólida como proyecto de ingeniería de datos y la que mejor usa los temas del curso. Sus pruebas del día 1 son gratis, así que pueden correr en paralelo.
3. **Eco forense** queda como tercera opción. Tiene el pipeline más limpio, pero su parte nueva probablemente no se puede demostrar con el tamaño de muestra que cabe en dos semanas.

Ninguna de las tres es "completamente nueva". Quitafuentes y Necrópolis quedaron como "nuevas con matices": las piezas existen por separado y lo nuevo es la combinación y la pregunta. Más abajo está la frase exacta que se puede defender de cada una sin exagerar.

## Antes de escribir código

| Qué | Por qué |
|---|---|
| Hablar con el profesor | La rúbrica exige que autorice el tema antes de empezar. Pregúntenle también la fecha exacta del examen final (el periodo es del 7 al 19 de diciembre). |
| Arreglar Docker en la laptop de André | Hoy `docker info` devuelve un error 500 y la rúbrica exige Docker o Docker Compose. |
| Diseñar la demo para un aula sin internet | Las notas del curso dicen que en el aula no hubo internet el 3 de noviembre. La demo debe poder correr con datos grabados. |
| Acordar cómo deja evidencia el compañero | La rúbrica revisa evidencia de trabajo de cada integrante (commits, issues, revisiones o una bitácora con enlaces). Aportar ideas sin dejar rastro no cuenta. |
| Revisar el tope de gasto de la cuenta de la API | Según la documentación, el nivel "Start" de la API de Claude tiene un tope de 500 dólares al mes; al alcanzarlo la API deja de responder hasta el mes siguiente. |

La laptop tiene 8 GB de RAM y unos 25 GB libres. Las tres ideas caben ahí con los recortes descritos; lo pesado va por API o en lotes.

## Cómo se llegó a estas tres

| Paso | Resultado |
|---|---|
| Investigación en 6 frentes, con verificación independiente | 54 mil palabras; 73 cifras revisadas, 59 confirmadas, 14 corregidas |
| Generación de ideas desde 3 ángulos (huecos, datos, distribución) | 12 ideas |
| Fusión de duplicadas | 7 ideas distintas |
| Prueba de novedad y revisión de factibilidad de cada una | Las 7 son factibles solo con recortes; 2 "nuevas con matices", 5 "existen en parte" |
| Abogado del diablo: 2 revisores adversariales por cada una de 5 finalistas | Las 5 quedaron en "construir con cambios". Los revisores corrieron pilotos con datos reales y tumbaron la señal original de tres de ellas |
| Segunda prueba de novedad de las 3 mejores, ya reformuladas | Quitafuentes y Necrópolis: nuevas con matices. Eco forense: existe en parte |

Las tres ideas de abajo son las versiones reformuladas, no las originales.

---

## Idea 1: Quitafuentes

**En una frase:** le quita fuentes a un motor de IA, usando el filtro de dominios de su API oficial, y mide cuántas hay que quitar para que cambie la marca que recomienda y cuánto de esa recomendación venía de la memoria del modelo.

**La pregunta:** cuando un motor de IA recomienda un producto, ¿lo decide lo que leyó en la web o lo que ya traía aprendido? ¿Y de cuántas páginas depende?

**Cómo funciona**
- La API de Claude con búsqueda web acepta una lista de dominios bloqueados. Eso permite hacer un experimento controlado sobre un motor real: la misma pregunta, muchas veces, con y sin ciertas fuentes.
- Para cada consulta ("best CRM for small agencies", por ejemplo) se corren tres familias de pruebas:
  - **Sin búsqueda:** qué recomienda el modelo solo de memoria. Es el "piso de memoria".
  - **Dosis creciente:** se bloquean las 1, 2, 4, 8 y 16 fuentes más recuperadas y se mide cómo cambia la probabilidad de que cada marca sea recomendada.
  - **Controles:** bloquear dominios que el motor nunca recupera (placebo), para saber cuánto se mueve el resultado por puro azar.
- De ahí salen dos números por consulta y marca: el **radio de fragilidad** (cuántas fuentes hay que quitar para que la recomendación cambie) y la **parte que es memoria**.

**Qué se construye**
- Un colector concurrente (asyncio, con límite de tasa y reintentos) que lanza unas 9,000 corridas con Claude Haiku 5.5 y guarda cada una: consulta, fuentes bloqueadas, resultados recuperados, respuesta y marcas extraídas.
- Una base Postgres con las corridas y un módulo de análisis (efectos agrupados por vertical, pruebas por aleatorización, corrección por comparaciones múltiples).
- Un comando y una página web: `quitafuentes audit "<consulta>"` audita cualquier consulta nueva en 2 a 3 minutos por unos 2 dólares.
- Todo en Docker Compose, con un modo de repetición que funciona sin red y sin llaves.

**La parte difícil:** el motor no contesta igual dos veces. Hay que separar el efecto de quitar una fuente del ruido normal, comprobar que el filtro de verdad saca el dominio y manejar que, al bloquear una fuente, el buscador la sustituye por otra parecida.

**Qué es nuevo y qué no**
- Frase defendible: *"Hasta donde pudimos buscar, nadie ha intervenido la recuperación de un motor de respuesta en producción para medir recomendaciones de marca con dosis creciente de fuentes eliminadas."* Una revisión de 38 estudios de octubre de 2026 dice por escrito que ese experimento no se ha hecho.
- Lo que ya existe y hay que citar: el filtro de dominios como instrumento (Search-Time Data Contamination, Scale AI, 2025, con un solo dominio y otra variable de resultado), la comparación con y sin búsqueda (Graphite y otros) y la idea de "cuánto hay que quitar para que cambie" (RAGE; Broderick et al.).

**Demo (10 minutos):** la misma pregunta 20 veces da 20 listas distintas; luego la curva precalculada con sus intervalos; luego se quitan en vivo (o en repetición) las 8 fuentes principales y la marca recomendada cambia; y al final "la torre que no se cae": una marca grande a la que se le quitan 16 fuentes y sigue igual.

**Pruebas del día 1 (unos 30 dólares en total)**

| Prueba | Costo | Se abandona si… |
|---|---|---|
| Nivel y tope de la cuenta de la API | 0 | no permite unas 20 corridas con búsqueda por minuto o el tope es menor a 300 dólares |
| El filtro funciona: 2 consultas, 15 corridas de control, 15 con bloqueo y 15 con placebo | ~3 USD | el dominio bloqueado sigue apareciendo en más de 2 % de las corridas, o menos de 80 % de las corridas hacen búsqueda |
| El efecto existe: 6 consultas, 40 de control, 40 con las 10 fuentes principales bloqueadas y 40 sin búsqueda | ~16 USD | en ninguna consulta una marca se mueve 25 a 30 puntos |
| Un solo dominio: 100 contra 100 en las 2 mejores consultas | ~5 USD | no se abandona; si el efecto es menor a 10 puntos, el titular es "radio de fragilidad" y no "la fuente que decide" |
| Ráfaga en frío, como en la demo | ~2 USD | no se abandona; si falla, la demo va en repetición |

**Costo:** 250 a 350 dólares. **Tiempo:** cabe en unas dos semanas con los recortes ya aplicados, si pasa el día 1. Si el examen cae el 7 de diciembre quedan 11 días y el alcance baja a un solo vertical.

**Riesgos**
- El efecto puede no existir: si las marcas grandes salen de memoria y las fuentes son redundantes, quitar fuentes no mueve nada. Por eso la prueba va primero. Si la dosis máxima mueve mucho y un dominio solo no, el hallazgo es "no hay una fuente que decida, hay consenso redundante", y también se puede presentar.
- La API no es la interfaz: un estudio de noviembre de 2026 midió que las marcas que nombra la API de ChatGPT coinciden poco con las de su sitio web. El resultado vale para "Claude por API", y hay que decirlo así.
- Usa menos temas del curso que las otras dos: es sobre todo llamadas a una API. La concurrencia, la cola, el límite de tasa y Docker sí están.
- La ventana de medición cae en la semana de Black Friday, que puede alterar las consultas comerciales.

---

## Idea 2: Necrópolis

**En una frase:** un censo de dominios que murieron y fueron comprados para vender otra cosa, cuánta autoridad de enlaces conservan, y un auditor que le dice a cualquier sitio a cuáles de esos dominios sigue enlazando.

**La pregunta:** cuando un sitio muere y alguien compra su dominio para poner apuestas, ¿cuánto tiempo sigue el resto de internet "votando" por él con sus enlaces?

**Por qué conecta con la idea original:** es la idea de los backlinks, vista desde la detección. Comprar dominios caducados para heredar sus enlaces es una de las prácticas que Google persigue en sus políticas de spam (*expired domain abuse*).

**Cómo funciona**
- **Semillas:** Wikipedia mantiene una lista pública de dominios usurpados. La página principal tiene 31,055 dominios y con sus archivos suman 76,173. Ojo: solo 394 están marcados como "ya usurpados"; el resto son solicitudes de editores, así que son etiquetas con ruido que hay que reconfirmar.
- **Trayectoria de autoridad:** Common Crawl publica cada trimestre un ranking de centralidad de todos los dominios. Con eso se arma la curva de cada dominio usurpado de 2023 a 2026.
- **Estado actual:** una descarga por dominio para ver qué sirve hoy: a dónde redirige, en qué idioma, de qué trata.
- **Descubrimiento:** un clasificador entrenado con esas semillas busca casos nuevos fuera de Wikipedia, usando los vectores de sitios que Common Crawl publicó en septiembre de 2026.
- **Auditor:** se le da un sitio, recorre hasta 300 páginas, extrae los dominios externos y avisa cuáles cambiaron de dueño, con un "acta de defunción" por dominio: qué era, qué es hoy y su curva de autoridad.

**Qué se construye**
- Scripts de bash y awk que leen por streaming los archivos trimestrales (2 a 3 GB cada uno) sin guardarlos.
- Una cola en Redis con trabajadores asyncio y límite por proveedor para las descargas.
- Postgres para la evidencia y DuckDB para el procesamiento por lotes.
- Cuatro servicios en Docker Compose: API, trabajador, base de datos y web.

**La parte difícil:** la señal que proponía la idea original (comparar lo que los enlaces dicen que el sitio era con lo que su contenido dice que es) no pasó la prueba con datos reales: distinguió usurpados de controles apenas mejor que el azar. La versión nueva la deja como una variable más y reporta con honestidad cuánto agrega cada fuente sobre una línea base trivial (idioma, palabras clave y redirección).

**Qué es nuevo y qué no**
- Frase defendible: *"Hasta donde pudimos buscar, nadie ha medido con datos abiertos cuánta centralidad conservan en el grafo de Common Crawl los dominios que Wikipedia marcó como usurpados, ni ha publicado un auditor de código abierto que use esa lista para revisar los enlaces salientes de cualquier sitio."*
- Lo que ya existe y hay que citar: la lista de Wikipedia y sus bots, auditores comerciales pequeños (Link Invader, Dr. Link Check), un estudio de un proveedor sobre sitios de gobiernos locales de EE. UU. y papers de seguridad sobre "confianza residual" de dominios.

**Demo:** el acta de defunción de un dominio conocido; el grafo donde cientos de dominios muertos apuntan al mismo sitio de apuestas; se mata el trabajador con `docker compose kill` y la cola se reanuda; y el profesor dicta un sitio para auditarlo. Casi todo corre sobre datos precalculados.

**Pruebas del día 1 (gratis)**

| Prueba | Se abandona si… |
|---|---|
| Descargar el estado actual de los ~17,500 dominios de la lista que tienen vector | menos de 40 % sigue sirviendo contenido ajeno (una muestra de hoy dio 60 %, con un margen de 39 a 78 %) |
| Entrenar el clasificador y revisar a mano los 100 mejores candidatos fuera de Wikipedia | la precisión es menor a 30 % |
| Comprobar que sitios reales enlazan hoy a dominios usurpados | casi ninguno lo hace: el auditor no tendría nada que mostrar |
| Autorización del profesor, avisando que el proyecto toca sitios de apuestas y contenido adulto, solo como texto | objeta el tema |

**Costo:** 60 a 130 dólares. **Tiempo:** 9 a 10 días de trabajo; es la más justa de calendario.

**Riesgos**
- Novedad moderada: es un buen proyecto de ingeniería con ángulo propio, no un hallazgo.
- La lista de Wikipedia es sobre todo de redes de apuestas de Indonesia y Vietnam. El clasificador puede aprender ese estilo y "descubrir" más de lo mismo.
- No se puede separar la autoridad heredada de la que el nuevo dueño fabricó después. El censo debe decir que mide "centralidad conservada más agregada".
- Doble uso: una lista de dominios muertos ordenados por autoridad es una lista de compras para quien hace spam. El proyecto solo debe publicar dominios ya usurpados y orientar el auditor a quien se defiende.
- Los datos derivados de la lista heredan la licencia CC BY-SA 4.0 de Wikipedia.
- Al nombrar dominios en un repo público conviene decir "cambió de dueño y de contenido", con la evidencia, y no "spam".

---

## Idea 3: Eco forense

**En una frase:** cuenta cuántas páginas de la web llevan enlaces que salieron de una respuesta de ChatGPT y mide si los motores de IA vuelven a recuperar y citar esas páginas.

**La pregunta:** ¿el internet ya empezó a citar a la máquina, y la máquina se vuelve a citar a sí misma?

**Cómo funciona**
- Cuando ChatGPT pone un enlace en una respuesta, le agrega la etiqueta `utm_source=chatgpt.com`. Si alguien copia esa respuesta a una página, el enlace conserva la etiqueta. Es una huella que no depende de detectores de texto.
- **Censo:** un pipeline de bash, expresiones regulares y multiprocessing lee por streaming entre 100 y 150 archivos de Common Crawl por cada rastreo, en 6 a 8 rastreos de 2023 a 2026, y cuenta páginas con esa huella en enlaces hacia otros dominios.
- **Cierre del bucle:** 400 a 500 consultas comerciales en 2 motores por API; se guarda lo que recuperan y lo que citan, y se cuenta cuántas de esas páginas llevan la huella.

**Lo que ya se midió**
- Un revisor leyó 17 archivos (437 mil páginas): 0 páginas con huella en 2023 y 2024, y 6.2 por cada 10 mil en noviembre de 2026.
- Otro revisor lo repitió con archivos distintos y una definición más estricta: 0 de 57,289 páginas en diciembre de 2024 y 16 de 43,386 en noviembre de 2026, es decir 3.7 por cada 10 mil (margen de 2.1 a 6.0). Los dos resultados son compatibles.

**Por qué queda tercera**
- **Hay un antecedente de hace 8 días:** un censo de la misma etiqueta en expedientes judiciales, documentos de la SEC, papers y 11,702 artículos de Wikipedia (Mıhcı, 17 de noviembre de 2026). Lo nuestro sería la extensión a la web abierta.
- **La parte nueva casi no se puede demostrar:** con una tasa de 3.7 por 10 mil, en 2,000 páginas recuperadas se espera menos de un caso. Harían falta unas 10,000 páginas únicas para tener una probabilidad razonable de ver algo.
- **La huella prueba menos de lo que parece:** indica que un enlace pasó por ChatGPT, no que se pegó una respuesta entera. En una muestra de 10 páginas, 4 eran perfiles o fichas de negocios.
- **La serie de tiempo mezcla dos cosas:** lo que hace la gente y los cambios de producto de OpenAI. En octubre de 2026 la etiqueta casi desapareció durante una semana.

**A favor:** el censo no puede salir vacío, usa de lleno los temas del curso (terminal, expresiones regulares, concurrencia), la demo corre sin internet leyendo un archivo local y el censo es gratis. El costo total, de 150 a 300 dólares, se va casi todo en el cierre del bucle.

---

## Matriz de decisión

Valoración mía de las versiones reformuladas, a partir de las revisiones.

| Criterio | Quitafuentes | Necrópolis | Eco forense |
|---|---|---|---|
| Novedad | La más alta: el hueco está documentado por terceros | Media | Media-baja: antecedente directo de hace 8 días |
| Complejidad técnica | Media-alta (diseño experimental y estadística) | Alta (grafo, cola, clasificador, auditor) | Media |
| Temas del curso | Media: sobre todo APIs y concurrencia | Alta | Alta |
| Cabe en 2 semanas | Sí, si pasa el día 1 | Justo | Sí |
| Riesgo de quedarse sin resultado | Alto hasta el día 1; después medio | Bajo | Bajo en el censo; alto en el cierre del bucle |
| Demo sin internet | Con repetición grabada | Sobre datos precalculados | La más fácil |
| Conexión con la narrativa | Alta | Alta | Fuerte como imagen, débil como evidencia |
| Utilidad para alguien real | Media (auditores, marcas líderes) | Media-alta (dueños de sitios, editores) | Baja-media |
| Costo | 250–350 USD | 60–130 USD | 150–300 USD |

Los revisores adversariales calificaron las versiones **originales** con una escala estricta (5 es "aceptable"). Sobre 70 puntos: Necrópolis 41, Quitafuentes 38.5, Memory Moat 37, Ouroboros 36, Portero 36. Quitafuentes tuvo la mejor nota en novedad (6.5) y Necrópolis en complejidad (8) y ajuste al curso (8.5).

## Cómo encaja cada una en la narrativa

La presentación abre con la frase de Justin Kan (tuit del 7 de noviembre de 2018): *"First-time founders are obsessed with product. Second-time founders are obsessed with distribution."* Sigue con el dato central de la investigación: cerca de la mitad de los artículos nuevos son de IA, pero solo 14 % de lo que posiciona en Google y 18 % de lo que citan ChatGPT y Perplexity lo es. El contenido abunda; la distribución decide.

- **Quitafuentes:** en las respuestas de IA, ¿quién reparte la distribución? O unas pocas páginas sostienen cada recomendación, o el modelo repite de memoria a las marcas que ya eran grandes. Las dos respuestas le importan a un founder.
- **Necrópolis:** la versión más cruda de "obsesionarse con la distribución" es comprarla a los muertos. El internet vivo sigue votando por sitios que ya no existen.
- **Eco forense:** la web empieza a citar a la máquina. La imagen es potente, pero la evidencia del bucle completo es la más débil.

## Descartadas y plan seguro

- **Portero (plan seguro):** censo de quién escribe las reglas que bloquean a los bots de IA en los `robots.txt`. Es la que menos riesgo tiene de no llegar al examen. Un revisor encontró un resultado limpio en cinco minutos: todo el crecimiento del bloqueo a GPTBot desde mayo de 2025 viene del interruptor de un solo proveedor. Novedad baja y conexión débil con la narrativa. Úsenla solo si el examen cae el 7 de diciembre y las otras fallan.
- **Memory Moat:** qué productos de Show HN recuerdan los modelos sin buscar. Un piloto de 50 centavos mostró que su instrumento "reconocía" entre 40 % y 76 % de productos que no existían cuando el modelo se entrenó. Reformulada como benchmark es viable, pero con poca utilidad para un founder.
- **Fanout Atlas y Calibre:** la mayor parte de lo que proponían ya está publicado.
- **Autopsia del clic:** era un estudio, no un artefacto.

## Dónde está todo

| Carpeta o archivo | Contenido |
|---|---|
| `investigacion/00_indice.md` | Cifras ancla verificadas y huecos comunes |
| `investigacion/A…G` | Los seis reportes de investigación, cada uno con su verificación |
| `sintesis/candidatas/` | Ficha completa de las 7 ideas, con su prueba de novedad y de factibilidad |
| `sintesis/ataques/` | Las 10 revisiones adversariales, con las pruebas del día 1 detalladas y los pilotos |
| `sintesis/novedad_versiones_reparadas.json` | Segunda prueba de novedad de las tres finalistas |
