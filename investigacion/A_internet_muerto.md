# Frente A: teoría del internet muerto, mito vs. evidencia

Fecha: 2026-11-25. Etiquetas usadas en todo el documento:

- **MEDIDO**: dato con metodología publicada.
- **ESTIMACIÓN**: proyección, o medición sin metodología pública.
- **ANÉCDOTA/OPINIÓN**: declaración de una persona o caso aislado.
- **MITO/MAL ATRIBUIDO**: cifra sin fuente primaria, o con la fuente deformada.

Notas de método: el presupuesto de búsquedas web de la sesión se agotó a mitad del trabajo, así que el resto se verificó leyendo directamente las fuentes primarias que ya tenía (Pew, Graphite, Cloudflare, Imperva/Thales, Deezer, Pangram, API de arXiv). Scholar Gateway respondió `ACCESS_DENIED`. No pude abrir *The Atlantic* ni extraer el texto del PDF de Europol, y para esos dos puntos me apoyo en fuentes secundarias, como indico en cada caso.

---

## En corto

- **La versión fuerte de la teoría no tiene evidencia; la débil está medida.** No hay prueba de que el internet "murió en 2016" por una conspiración. Sí está medido que cerca de la mitad del tráfico es automatizado, que cerca de la mitad de los artículos nuevos en inglés son principalmente IA y que existen mercados enteros de contenido sintético: granjas de noticias, slop en video, música y reseñas.
- **Tráfico:** Thales/Imperva reporta 53 % de tráfico automatizado en 2025 (40 % bots maliciosos, 47 % humano). Cloudflare ve 47 % de peticiones HTML humanas y 44 % de bots no-IA. Las dos cifras no se pueden comparar directamente: cada proveedor mide sobre su propia base de clientes.
- **Contenido:** Pew (agosto de 2026, 490 mil páginas de Common Crawl) encontró señales de IA en ~10 % de una muestra aleatoria del web y en más de un tercio de las páginas fechadas después de ChatGPT. Graphite (mayo de 2026) estima 49.9 % de artículos nuevos "principalmente IA", una cifra que lleva cinco trimestres estancada en ~50 %.
- **El dato más útil para la tesis es la brecha entre lo que se produce y lo que se consume.** La IA escribe ~50 % de los artículos, pero según Graphite solo ~14 % de lo que rankea en Google (pendiente de verificar). En Deezer, la IA es más de 50 % de las subidas diarias y apenas 1–3 % de los streams. La oferta sintética explota y la atención no la sigue. Ese filtro es justo donde la distribución decide.
- **La IA extrae contenido sin devolver tráfico:** Anthropic rastreó 38,066 páginas por cada visita que refirió en julio de 2025 (286,930:1 en enero), OpenAI ~1,091:1 y Google ~5:1 (Cloudflare). El CTR desde apps de IA cayó de 0.8 % a 0.27 % (TollBit), y con un resumen de IA en Google los clics bajan de 15 % a 8 % (Pew).
- **"90 % del contenido será sintético en 2026" es MAL ATRIBUIDO:** la cadena va Europol → libro de Nina Schick → una frase de Victor Riparbelli, CEO de Synthesia, que hablaba de *video*.
- ***Model collapse*:** es real en laboratorio cuando los datos sintéticos *reemplazan* a los reales (Shumailov, *Nature* 2024) y se evita si se *acumulan* (Gerstgrasser 2024). El riesgo práctico es la escasez de datos humanos frescos.
- **De conspiración a mainstream:** Sam Altman (septiembre de 2025), Alexis Ohanian (octubre de 2025) y la verificación de humanidad de Reddit (marzo de 2026).

---

## 1. Origen y evolución

**Origen.** Hay antecedentes difusos en Wizardchan y 4chan a fines de la década de 2010, que Wikipedia marca como "needs better source" [1]. El texto fundacional es del **5 de enero de 2021**: el usuario "IlluminatiPirate" publicó *"Dead Internet Theory: Most of the Internet is Fake"* en Agora Road's Macintosh Cafe [1]. El hilo superaba las 363 mil vistas en octubre de 2025 [3]. Su tesis es que el internet "murió" hacia 2016–2017 y quedó "empty and devoid of people". Conviene separar siempre sus dos partes:

1. **Parte empírica:** bots y contenido generado dominan la actividad.
2. **Parte conspirativa:** eso lo hacen a propósito gobiernos y corporaciones para manipular a la población.

**Cobertura.** El **31 de agosto de 2021**, Kaitlyn Tiffany publicó en *The Atlantic* "Maybe You Missed It, but the Internet 'Died' Five Years Ago" y llamó al post el "ur-text" de la teoría [2]. El slug de la URL (`dead-internet-theory-wrong-but-feels-true`) resume su veredicto. Con ChatGPT (noviembre de 2022), la parte empírica dejó de sonar a creepypasta.

| Fecha | Evento | Tipo |
|---|---|---|
| 2024 | Slop religioso tipo "Shrimp Jesus" en Facebook. DiResta y Goldstein documentan spammers "motivated by profit or clout, not ideology", y un Feed que recomienda imágenes de IA sin etiqueta a quien no sigue esas páginas [23] | MEDIDO (caso) |
| Feb 2024 | Yoshija Walter, opinión en *AI & Society* sobre "artificial influencers" [1] | OPINIÓN académica |
| Ene 2025 | Meta anuncia cuentas de IA con bio y foto, y las retira tras la reacción pública [1]. Muzumdar et al. publican una revisión cualitativa en arXiv (2502.00007) [46] | ANÉCDOTA / revisión |
| 3 sep 2025 | Sam Altman en X: "i never took the dead internet theory that seriously but it seems like there are really a lot of LLM-run twitter accounts now" [4] | OPINIÓN |
| ~13 oct 2025 | Ohanian en el podcast TBPN: "so much of the internet is now just dead… whether it's botted, whether it's quasi-AI, LinkedIn slop". Propone "proof of life" y redes "verifiably human" [3] | OPINIÓN |
| Mar 2026 | El relanzamiento de Digg cierra su app por un "unprecedented bot problem" [1][5] (sin verificar en fuente primaria) | ANÉCDOTA |
| 25 mar 2026 | Reddit pedirá verificar humanidad solo a cuentas sospechosas (passkeys, Face ID/World ID, ID oficial donde lo exija la ley) y pondrá la etiqueta [APP] a bots de servicio. Elimina ~100 mil cuentas al día. Huffman: "Our aim is to confirm there is a person behind the account, not who that person is" [5] | Política |
| 20 ago 2026 | Pew publica la primera medición de una organización no comercial sobre cuánto del web está escrito con IA [15] | MEDIDO |

**Lectura:** la parte conspirativa sigue sin evidencia; Caroline Busta la llama "paranoid fantasy" [1]. La parte empírica ya es posición pública de CEOs, varios de los cuales venden la solución: Altman está ligado a World ID y Ohanian invierte en productos de "prueba de humanidad" [3]. Ese conflicto de interés hay que mencionarlo si se los cita. Hal Berghel (*Computer*, 2026) propone una versión "leaner" sin conspiración [1].

---

## 2. Tráfico: qué está medido

| Fuente (fecha) | Cifra clave | Universo y sesgo |
|---|---|---|
| **Thales/Imperva Bad Bot Report 2026** (29 abr 2026) [6][7] | **53 % automatizado** (40 % bots maliciosos, 13 % bots buenos), **47 % humano**, año 2025. 17.2 billones (*trillion*) de peticiones de bots bloqueadas. Ataques "AI-enabled" ×12.5 (de 2 M a 25 M diarios). Los "AI agents" pasan a ser una tercera categoría | Red de clientes de Imperva: sitios que compran protección anti-bot. No es "el internet". MEDIDO con sesgo de muestra |
| **Imperva 2025** (abr 2025) [8] | 2024: 51 % automatizado (37 % malicioso, 14 % bueno), 49 % humano | Dice "for the first time in a decade", o sea que ya había pasado antes. Wikipedia cita 52 % en 2016 [1] |
| **Cloudflare Radar Year in Review 2025** (15 dic 2025) [9] | Peticiones HTML al 2 dic 2025: **humanos 47 %, bots no-IA 44 %**. Bots IA: promedio de 4.2 %. Googlebot: 4.5 %. Entre bots verificados: Googlebot >28 %, GPTBot ~7.5 % | Sitios detrás de Cloudflare, solo HTML. MEDIDO |
| **Cloudflare, "crawl-to-click gap"** (29 ago 2025) [10] | Rastreo de IA por propósito: **80 % entrenamiento**, 18 % búsqueda, 2 % acción de usuario | Datos de AI Insights. Referidos medidos en clientes de noticias |
| **Akamai SOTI** (nov 2025, abr y jul 2026) [11] | Bots de IA **+300 %**, aunque son ~1 % del tráfico de bots. Comercio concentra 47.9 % del tráfico de bots de IA. Los chatbots refieren ~96 % menos que la búsqueda de Google | La base del +300 % es inconsistente entre comunicados. ESTIMACIÓN de proveedor |
| **TollBit Q3–Q4 2025** (feb 2026) [12] | Bot IA vs. humano: de 1:200 (Q1) a **1:31 (Q4 2025)**. CTR desde apps de IA: 0.8 % → **0.27 %**. Cita: "many of these web scrapers are indistinguishable from human visitors" | Editores clientes de TollBit, que vende licencias a IA. MEDIDO con sesgo |
| **Wikimedia** (oct 2025) [13] | Páginas vistas humanas **−8 % interanual** (mar–ago 2025), después de reclasificar el tráfico: parte del "pico humano" eran bots evasivos | Fuente primaria con datos abiertos. Cambió su regla de detección. MEDIDO |

**Rastreos por cada visita referida** (Cloudflare [9][10], MEDIDO). La métrica es: peticiones HTML del agente de la plataforma ÷ peticiones HTML con `Referer` de esa plataforma.

| Plataforma | Ene 2025 | Jul 2025 | Rango 2025 |
|---|---|---|---|
| Anthropic | 286,930:1 | 38,066:1 | pico ~500k:1; 25k–100k:1 después de mayo |
| OpenAI | 1,217:1 | 1,091:1 | pico 3,700:1 (marzo) |
| Perplexity | 55:1 | 195:1 | <200:1 desde septiembre |
| Microsoft | 39:1 | 41:1 | 50–70:1 |
| Google | 3.8:1 | 5.4:1 | 3–30:1 |

Los referidos de Google a sitios de noticias bajaron ~9–15 % frente a enero de 2025, y Cloudflare lo asocia con AI Overviews y AI Mode [10]. Pew lo confirma desde el lado del usuario: con un resumen de IA se hizo clic en un resultado en **8 %** de las visitas, contra **15 %** sin resumen, y en un enlace del propio resumen solo en **1 %**. La muestra: 900 adultos de EE. UU. y 68,879 búsquedas de marzo de 2025 [14].

**Qué se puede decir:**

1. Siempre "según Imperva, en su red". Nunca "más de la mitad del internet son bots" a secas.
2. Las cifras se deforman al pasar de un medio a otro. Fortune atribuyó a Imperva "20 % bad bots" cuando el reporte decía 37 %, y citó a Cloudflare con "nearly one-third" de tráfico de bots [3].
3. Que los bots superen a los humanos no es nuevo (Imperva/Incapsula, ~2013–2016). Lo nuevo es que los bots de IA **extraen sin devolver** y que la frontera entre bot y humano se borra con los agentes: `ChatGPT-User` creció hasta 16 veces en 2025 [9].

---

## 3. Contenido: qué está medido

### 3.1 Texto en la web abierta

| Estudio (fecha) | Muestra e instrumento | Resultado | Lectura correcta |
|---|---|---|---|
| **Pew Research** (20 ago 2026) [15] | 490 mil páginas en inglés: 10 mil por cada uno de 49 crawls de Common Crawl (2021–2026). Modelo open-weight de Pangram (`editlens_Llama-3.2-3B`), umbral ≥0.2, que coincide 96 % con Pangram 3.3 comercial. ~1 % de falsos positivos en 2021–2022 | **~10 %** de la muestra de julio de 2026. **>1/3** de las páginas fechadas posteriores a ChatGPT. Entre ene 2021 y ene 2026: `.com` de 1.09 % a 9.35 %, `.org` de 0.83 % a 4.59 %, `.edu` de 0.57 % a 1.03 %, `.gov` de 0.41 % a 0.76 % | MEDIDO. Solo 10–15 % de las páginas tienen fecha, así que el 35 % no describe todo el web |
| **Graphite** (15 may 2026) [17] | 55.4 mil artículos de Common Crawl (2020 a mar 2026). Promedio de Pangram, Copyleaks y GPTZero, con falsos positivos de 1.4–1.8 % | **Q4 2025: 50.9 %** (primer trimestre arriba de los humanos). **Q1 2026: 49.9 %**. Meseta de ~50 % durante cinco trimestres | MEDIDO por una agencia de SEO/AEO. No mide textos editados por humanos ni tráfico |
| **Graphite** (14 oct 2025) [16] | ~43 mil URLs, detector de Surfer (falsos positivos 4.2 %) | "Overtook… in November 2024" | **Corregido por el autor:** sobreestimaba 3.3 puntos. No usar |
| **Ahrefs** (19 may 2025) [18] | 900 mil páginas nuevas (abr 2025), detector interno sin validación publicada | **74.2 % con *algo* de IA**. Solo **2.5 % "pure AI"** y 71.7 % mixtas | ESTIMACIÓN. El titular suele malinterpretarse |
| **Liang et al.**, *Patterns* 2025 [19] | 687 mil quejas, 537 mil comunicados, 304 M ofertas de empleo, 15.9 mil comunicados de la ONU (2022–sep 2024). Estimación distribucional, no por documento | ~**18 %** de las quejas financieras, hasta **24 %** de los comunicados corporativos, ~10 % de las ofertas de empleo de firmas pequeñas, ~14 % de los comunicados de la ONU. **Se estabiliza en 2024** | MEDIDO (paper revisado). El método es reutilizable |
| **Brooks et al.** 2024 [20] | Artículos nuevos de Wikipedia, GPTZero y Binoculars calibrados a 1 % de falsos positivos | **>5 %** de los artículos nuevos en inglés, a menudo autopromocionales | MEDIDO (cota inferior) |

**Lectura:** Pew, Graphite y Liang coinciden en dos cosas. Una parte grande del texto nuevo (entre 15 % y 50 % según el corpus) es generado o asistido por IA, y la curva **se aplanó entre 2024 y 2026**. Graphite atribuye la meseta a que el contenido de IA rinde mal en búsqueda [17]. Es una hipótesis de los autores, no una medición, pero es justo la tesis del proyecto.

### 3.2 Granjas de noticias y contaminación de los LLM

- **NewsGuard** [22] contaba 49 sitios en mayo de 2023, 1,121 en noviembre de 2024, 3,006 en marzo de 2026 y **3,749 al 23 de junio de 2026**, en 16 idiomas, con 300–500 nuevos al mes. Para entrar a la lista, un sitio tiene que cumplir cuatro criterios: contenido sustancialmente hecho con IA, sin supervisión humana (por ejemplo, mensajes de error de chatbot publicados tal cual), apariencia de medio humano y ninguna divulgación del uso de IA. Es un conteo de casos detectados, o sea una cota inferior y no una prevalencia.
- Según el *AI False Claims Monitor* de NewsGuard [22], los chatbots repitieron afirmaciones falsas sobre noticias en "más de un tercio" de los casos en agosto de 2025 y en más de 28 % en enero de 2026. En marzo de 2025 repitieron narrativas de la red pro-Kremlin "Pravda" 33 % de las veces. Es MEDIDO, pero sobre un panel de prompts propio de NewsGuard.

### 3.3 "AI slop" por plataforma

| Plataforma | Dato | Fuente / tipo |
|---|---|---|
| **YouTube** | En una cuenta nueva, 104 de los primeros 500 Shorts (**21 %**) eran IA y 33 % "brainrot". La cobertura secundaria habla de 278 canales de puro slop entre 15 mil en tendencia, con ~$117 M al año estimados | Kapwing, 28 nov 2025 [24]. MEDIDO (n=1 cuenta). La cifra de 278 canales viene de TechSpot, no del blog de Kapwing |
| **Música (Deezer)** | Subidas diarias 100 % IA: ~10 % (ene 2025), 28 % (sep 2025), 44 % (abr 2026, ~75 mil al día) y **>50 %** en el pico de junio de 2026 (~90 mil al día). Pero solo **1–3 % de los streams**, y hasta 85 % de los streams de esas pistas fueron fraude en 2025. Detector con 99.8 % de exactitud | Deezer, 21 jul 2026 [25]. MEDIDO |
| **Amazon (libros)** | Límite de 3 títulos nuevos al día en KDP desde septiembre de 2023, y obligación de declarar lo "AI-generated" (no lo "AI-assisted"). **No hay medición pública del % del catálogo** | [26]. Política, sin cifra |
| **Amazon (reseñas)** | **~3 %** (909 de ~30 mil) de las reseñas de primera página de 500 best-sellers son IA. De ellas, 74 % dan cinco estrellas (contra 59 % de las humanas) y **93 % llevan "Verified Purchase"** | Pangram, 4 may 2026 [27]. MEDIDO por un vendedor de detectores, sin tasa de falsos positivos publicada |
| **Reseñas de servicios** | De 73 M reseñas, ~14 % serían falsas y 2.3 M parcial o totalmente IA | The Transparency Company vía Fast Company [28]. ESTIMACIÓN de un vendedor |

### 3.4 Bots y cuentas falsas en redes

- **X/Twitter:** no hay una medición independiente reciente de toda la plataforma. Ng & Carley (*Scientific Reports* 2025) encontraron ~**20 %** de cuentas tipo bot en más de 200 M de usuarios durante siete eventos, y advierten que "there is no universal definition of a bot" [29]. Como referencia histórica: 5–8.5 % según la SEC filing de 2014 y 9–15 % según Varol et al. (2017) [30]. Se puede afirmar "entre 10 % y 20 %, según la definición". Afirmar "la mitad" no se sostiene.
- **Reddit:** en r/ChangeMyView, la Universidad de Zúrich (fines de 2024 a inicios de 2025) publicó respuestas de IA haciéndose pasar por humanos en 1,061 posts. Según el borrador, la IA fue **3 a 6 veces** más persuasiva que la línea base humana (~3 %) [31]. Los resultados **no se publicaron** por razones éticas, así que solo son preliminares. Aun así muestran que los bots no solo inflan volumen: también mueven opiniones.

---

## 4. Cifras famosas de dudosa procedencia

| Cifra | Origen real | Veredicto |
|---|---|---|
| **"El 90 % del contenido en línea será sintético para 2026"** | Europol Innovation Lab, *Facing reality? Law enforcement and the challenge of deepfakes* (2022): "experts estimate that as much as 90% of online content may be synthetically generated by 2026" [33][34]. Europol cita *Deepfakes: The Coming Infocalypse* de Nina Schick (2020), que a su vez reporta que **Victor Riparbelli (CEO de Synthesia, que vende video sintético)** "believes that synthetic **video** may account for up to 90 per cent of all **video** content in as little as three to five years" [32][36]. El NYT lo repitió en enero de 2023 [32], y Schick lo amplió en noviembre de 2022 [35] | **MAL ATRIBUIDO.** Era la proyección de una sola persona con interés comercial, sobre video, generalizada a "todo el contenido". Riparbelli mismo no cree que 90 % de lo que se consume sea IA [36]. Lo medido en 2026: ~10 % de las páginas (Pew) y ~50 % de los artículos nuevos (Graphite) |
| "99–99.9 % del contenido será IA para 2025–2030" | Timothy Shoup (Copenhagen Institute for Futures Studies), escenario de 2022 [1] | ESTIMACIÓN especulativa. No usar |
| "El 57 % del internet es IA o traducción por IA" | Thompson et al., *Findings of ACL 2024* [21]: 57.1 % de las **oraciones** de un corpus de 6.38 mil millones aparecen traducidas a dos o más idiomas, probablemente con traducción automática (MT) | **MAL ATRIBUIDO.** Se trata de traducción automática en idiomas de pocos recursos, no de IA generativa |
| "Más de la mitad del internet son bots" | Imperva [6][8] | MEDIDO pero mal generalizado: es la red de Imperva |
| "74 % del contenido nuevo es IA" | Ahrefs [18] | Malinterpretado: son páginas con *algo* de IA; la IA pura es 2.5 % |
| "Más artículos de IA que humanos desde noviembre de 2024" | Graphite 2025 [16] | Corregido por el autor: el cruce fue en Q4 2025 y hay paridad [17] |

---

## 5. Consecuencias

### 5.1 *Model collapse*

- **Shumailov et al., *Nature* 631:755–759 (24 jul 2024)** [37]: "indiscriminate use of model-generated content in training causes irreversible defects in the resulting models, in which tails of the original content distribution disappear." Lo mostraron con GMM, VAE y un LLM (fine-tuning de OPT-125m sobre wikitext2). En el escenario principal **no se conserva nada de los datos originales**; en otro se conserva 10 %.
- **Gerstgrasser et al. 2024** [38]: si los datos sintéticos se **acumulan** junto a los reales, "the test error has a finite upper bound… model collapse no longer occurs".
- **Alemohammad et al. 2023 ("MAD")** [39]: sin datos reales *frescos* en cada generación, se degradan la calidad o la diversidad.
- **2025–2026:** Bakshi & Chakraborty (feb 2026) encuentran que el modelo puede *mejorar* si conserva una fracción no trivial de datos reales [40]. Keisha et al. (2025) describen un "knowledge collapse": la fluidez sobrevive pero los hechos fallan [41]. *collapsebench* (ICLR 2026) mide caídas de desempeño que se mitigan con curaduría (fuente secundaria) [48].
- **Veredicto:** que "la IA se va a comer a sí misma" es una **sobreextrapolación**. Lo defendible es que los **datos humanos frescos y verificables se vuelven escasos y caros**, y que quien no filtra pierde las colas de la distribución. No encontré evidencia pública de que un modelo de frontera se haya degradado por contaminación del web.

### 5.2 El corpus se cierra y se agota

- **Longpre et al., "Consent in Crisis" (2024)** [42]: en un año (2023–2024), robots.txt dejó **~5 %+ de los tokens de C4** y **28 %+ de las fuentes críticas** totalmente vetados para IA. Por términos de servicio, el 45 % de C4 tiene restricciones.
- **Cloudflare:** GPTBot, ClaudeBot y CCBot son los agentes más bloqueados por completo en el top 10k de sitios [9].
- **Villalobos et al. (Epoch AI, 2024)** [43]: el stock de texto humano público se agotaría para entrenamiento **entre 2026 y 2032**.
- **Implicación:** se juntan dos presiones. El web abierto se llena de texto sintético mientras las fuentes humanas se cierran o se licencian. Reddit hace las dos cosas: licencia sus datos y verifica humanidad [5].

### 5.3 Buscadores

- **Bevendorff et al., ECIR 2024** [44]: con 7,392 consultas de reseñas de productos durante un año en Google, Bing y DuckDuckGo, encontraron dominio del spam de afiliados, calidad de texto a la baja en los tres buscadores y mejoras solo temporales después de cada actualización: "search engines seem to lose the cat-and-mouse game". Es MEDIDO.
- **Google, marzo de 2024** [45]: "45% less low-quality, unoriginal content". Es autorreportado y sin metodología (ESTIMACIÓN). Con esa actualización se crearon las políticas de *scaled content abuse* y *site reputation abuse*, que cubre el Frente B.
- **Brecha entre publicado y rankeado:** según Graphite, ~86 % de lo que rankea en Google y ~82 % de lo que citan ChatGPT y Perplexity es humano, contra ~50 % de lo publicado [16][17]. Viene de un estudio separado que no leí en fuente primaria, así que hay que verificarlo. Si se sostiene, es el mejor argumento empírico de la tesis: **el filtro de distribución descarta mucho más contenido sintético del que se produce.**

### 5.4 Confianza

Las encuestas disponibles las pagan empresas que venden la solución, así que solo sirven como contexto. Tools for Humanity (World ID) reporta que los estadounidenses creen que solo 41 % de lo que consumen en línea es exacto y hecho por humanos. WordPress/Talker reporta que creen, en promedio, que 55 % de sus interacciones en internet son con IA [47]. El contraste útil para la presentación es entre **percepción** (~55 %) y **medición** (~10 % de las páginas, ~50 % de los artículos nuevos, 1–3 % de los streams de música).

---

## 6. Tabla para la presentación: qué podemos afirmar, con qué fuente y con qué matiz

| # | Afirmación | Fuente | Matiz obligatorio | Tipo |
|---|---|---|---|---|
| 1 | "En 2025, 53 % del tráfico web fue automatizado y 40 % fue de bots maliciosos." | Thales/Imperva 2026 [6][7] | "…en la red de Imperva". Cloudflare: 47 % humano y 44 % bots no-IA (HTML) | MEDIDO (sesgo de proveedor) |
| 2 | "Los bots de IA ya son ~4 % de las peticiones HTML, casi lo mismo que Googlebot." | Cloudflare YIR 2025 [9] | Solo HTML y solo sitios en Cloudflare | MEDIDO |
| 3 | "Anthropic rastreó ~38 mil páginas por cada visita que devolvió; Google, ~5." | Cloudflare, ago 2025 [10] | Julio de 2025. En enero era 287 mil:1 y la cifra varía mucho | MEDIDO |
| 4 | "~80 % del rastreo de IA es para entrenar." | Cloudflare, ago 2025 [10] | El propósito se clasifica según lo que declara el operador | MEDIDO |
| 5 | "Con un resumen de IA, los clics en resultados de Google bajan de 15 % a 8 %." | Pew, jul 2025 [14] | 900 adultos de EE. UU., un mes | MEDIDO |
| 6 | "~1 de cada 10 páginas, y más de 1 de cada 3 de las nuevas, muestra señales de IA." | Pew, ago 2026 [15] | Detector probabilístico. El 35 % es sobre las páginas con fecha | MEDIDO |
| 7 | "Cerca de la mitad de los artículos nuevos en inglés son principalmente IA, y la proporción lleva un año estancada." | Graphite, may 2026 [17] | Agencia de SEO. Solo inglés y Common Crawl | MEDIDO |
| 8 | "La IA escribe la mitad, pero solo ~14 % de lo que rankea en Google." | Graphite [16][17] | **Verificar antes de usar** | Pendiente |
| 9 | "En Deezer, más de la mitad de las canciones nuevas son IA, pero reciben 1–3 % de los streams." | Deezer, jul 2026 [25] | Es un pico de junio de 2026, con detector propio | MEDIDO |
| 10 | "NewsGuard ha identificado 3,749 granjas de noticias de IA en 16 idiomas." | NewsGuard, jun 2026 [22] | Cota inferior, no prevalencia | MEDIDO |
| 11 | "Hasta 24 % del texto de comunicados corporativos ya es asistido por LLM." | Liang et al. 2025 [19] | Datos hasta septiembre de 2024, a nivel población | MEDIDO (paper) |
| 12 | "93 % de las reseñas de IA en Amazon llevan 'Verified Purchase'." | Pangram, may 2026 [27] | Vendedor de detectores. Las reseñas de IA son ~3 % del total | MEDIDO (sesgo) |
| 13 | "Entrenar con salidas propias borra las colas de la distribución." | Shumailov, *Nature* 2024 [37] | Solo si se reemplazan los datos reales. Si se acumulan, no colapsa [38] | MEDIDO (laboratorio) |
| 14 | "La teoría nació en un foro en 2021 y hoy la repiten Altman y el cofundador de Reddit." | [1][3][4] | Ambos tienen productos de "prueba de humanidad" en juego | OPINIÓN |
| ✗ | "El 90 % del contenido será sintético en 2026." | [32][33] | Era sobre video, de una sola persona con interés comercial | MAL ATRIBUIDO |
| ✗ | "El 57 % del internet es IA." | [21] | Son oraciones con traducción automática | MAL ATRIBUIDO |
| ✗ | "74 % del contenido nuevo es IA." | [18] | Es "algo de IA"; la IA pura es 2.5 % | Malinterpretado |

---

## Ángulos de proyecto que detecté

1. **Observatorio de la "brecha de filtro".** Medir por nicho y en el tiempo qué % es sintético en (a) lo que se **publica** (Common Crawl), (b) lo que **rankea** (SERPs vía DataForSEO o Serper) y (c) lo que **citan los LLM** (respuestas con fuentes de ChatGPT, Perplexity y Gemini). La brecha entre las tres mide cuánto filtra la distribución, que es la tesis convertida en métrica. Graphite tiene una foto aislada; nadie publica una serie por vertical. Usa lo que ve el curso: crawling, APIs, concurrencia y contenedores.
2. **Replicar y extender el método de Pew, que es abierto** (Common Crawl más `editlens_Llama-3.2-3B` con umbral 0.2). Habría una línea base publicada contra la cual comparar, y se puede extender a idiomas distintos del inglés (nadie los mide bien) y a tipos de página como reseñas, afiliados y recetas.
3. **"Índice de extracción" por nicho.** Cruzar la relación rastreo/referido de la API gratuita de Cloudflare Radar con la API de páginas vistas de Wikimedia, que separa `user`, `spider` y `automated` y también es gratuita.
4. **Detector abierto de granjas de contenido a nivel dominio.** Combinaría señales de WHOIS, plantillas, ritmo de publicación, mensajes de error de chatbot y stacks de anuncios, y preguntaría si los LLM citan esas granjas. Ese cruce lleva al *LLM grooming* tipo Pravda, que es el puente entre contaminación y manipulación de decisiones.
5. **Marcadores estilométricos baratos calibrados contra Pangram.** Pew publicó una línea base: rayas largas de 5.79 a 11.19 por cada 10 mil palabras y vocabulario favorito de la IA de 11.94 a 26.02, entre 2023 y 2026. Un clasificador así permitiría escalar el observatorio sin pagar un detector comercial.
6. **Reseñas de IA e inflación de estrellas en negocios locales.** Medir en Google Maps por categoría (abogados, clínicas) el patrón que encontró Pangram: 74 % de cinco estrellas en reseñas de IA contra 59 % en humanas. Conecta directo con la manipulación de decisiones de compra.
7. **Experimento "producción barata, atención escasa"**, al estilo Deezer, en YouTube Shorts con varias cuentas nuevas en lugar de una sola como Kapwing.

---

## Huecos y preguntas abiertas

- **Casi nadie mide la proporción sintética de lo *consumido* (ponderado por atención).** Solo hay piezas sueltas: Deezer (streams), Graphite (rankings) y Kapwing (una cuenta). Es el hueco más alineado con la tesis.
- **Los detectores no se validan en otros idiomas ni en textos editados por humanos**, y no hay una medición tipo Pew en español.
- **Las cifras de tráfico de bots no son comparables entre proveedores.** No existe un panel neutral y nadie publica la composición de su base de clientes.
- **Falta una taxonomía para el tráfico de agentes.** ¿Un agente que compra por mí cuenta como tráfico humano?
- **No hay evidencia pública de *model collapse* en modelos reales.** El filtrado de los laboratorios es opaco, y el precio de los datos "garantizados humanos" (licencias de Reddit y de editores) rara vez es público.
- **¿El internet estuvo "vivo" alguna vez?** Los bots ya superaban a los humanos hacia 2013–2016, pero no pude verificar la serie primaria de Imperva/Incapsula de esos años.
- **No hay medición independiente reciente de bots en X ni en Instagram.** El acceso a datos se cerró con los cambios de API de X en 2023 (no lo verifiqué en esta sesión).
- **Falta una medición del % del catálogo de libros de Amazon generado con IA.**
- **Datos poco usados:** el método y modelo abiertos de Pew, la API de Cloudflare Radar, la API de páginas vistas de Wikimedia por tipo de agente, el datastream de NewsGuard (de pago), el etiquetado de Deezer (licenciado a Billboard) y el grafo de hosts de Common Crawl.
- **Pendiente de verificar:** el estudio de Graphite con 86 % y 82 % de contenido humano en Google y LLM, los 278 canales de Kapwing, el cierre de Digg en marzo de 2026 y el estudio de Dolezal et al. (2026) que Pew cita como comparable (35 %).

---

## Fuentes

1. Wikipedia, "Dead Internet theory" (última edición 22 nov 2026; consultada 25 nov 2026). https://en.wikipedia.org/wiki/Dead_Internet_theory
2. Tiffany, K. "Maybe You Missed It, but the Internet 'Died' Five Years Ago". *The Atlantic*, 31 ago 2021 (no se pudo abrir; datos vía [1]). https://www.theatlantic.com/technology/archive/2021/08/dead-internet-theory-wrong-but-feels-true/619937/
3. Fortune, "Reddit co-founder Alexis Ohanian… dead internet theory", 15 oct 2025. https://fortune.com/2025/10/15/reddit-co-founder-alexis-ohanian-dead-internet-theory-ai-bots-linkedin-slop/
4. Futurism, cobertura del post de Sam Altman en X (3 sep 2025). https://futurism.com/sam-altman-dead-internet-theory
5. Perez, S., TechCrunch, "Reddit… new human verification requirements", 25 mar 2026. https://techcrunch.com/2026/03/25/reddit-bots-new-human-verification-requirements
6. Thales, comunicado del Bad Bot Report 2026, 29 abr 2026. https://cpl.thalesgroup.com/about-us/newsroom/ai-driven-bot-attacks-surged-according-to-bad-bot-report
7. Imperva, "Bad Bot Report 2026: Bots in the Agentic Age", 29 abr 2026, y PDF. https://www.imperva.com/blog/bad-bot-report-2026-bots-agentic-age/ · https://softprom.com/sites/default/files/materials/Imperva%20-%20Bad%20Bot%20Report%20April%202026.pdf
8. Imperva, "2025 Imperva Bad Bot Report", abr 2025. https://www.imperva.com/blog/2025-imperva-bad-bot-report-how-ai-is-supercharging-the-bot-threat/
9. Cloudflare, "Radar 2025 Year in Review", 15 dic 2025. https://blog.cloudflare.com/radar-2025-year-in-review
10. Tomé, J., Cloudflare, "The crawl-to-click gap", 29 ago 2025. https://blog.cloudflare.com/crawlers-click-ai-bots-training/
11. Akamai SOTI, comunicados de nov 2025, abr 2026 y jul 2026. https://www.akamai.com/newsroom/press-release/akamai-research-ai-bots-threaten-foundation-of-web-based-business-models · https://www.akamai.com/newsroom/press-release/publishing-industry-under-attack-global-ai-bot-activity-surges-by-300-percent-akamai-report-finds · https://www.akamai.com/newsroom/press-release/akamai-research-commerce-becomes-the-epicenter-for-ai-bot-attacks-and-agentic-fraud-in-2026
12. The Register, "Bots are taking over the internet…", 4 feb 2026 (TollBit Q3–Q4 2025). https://www.theregister.com/2026/02/04/ai_bot_traffic_web_browsers/ · https://tollbit.com/state-of-the-bots/q3-q4-2025/
13. TechCrunch, "Wikipedia says traffic is falling due to AI search summaries and social video", 18 oct 2025. https://techcrunch.com/2025/10/18/wikipedia-says-traffic-is-falling-due-to-ai-search-summaries-and-social-video
14. Pew Research Center, "Google users are less likely to click on links when an AI summary appears in the results", 22 jul 2025. https://www.pewresearch.org/short-reads/2025/07/22/google-users-are-less-likely-to-click-on-links-when-an-ai-summary-appears-in-the-results/
15. Pew Research Center (Bestvater et al.), "How Much of the Internet Is Written With AI?", 20 ago 2026, y su metodología. https://www.pewresearch.org/data-labs/2026/08/20/how-much-of-the-internet-is-written-with-ai/ · https://www.pewresearch.org/data-labs/2026/08/20/methodology-ai-content/
16. Graphite, "More Articles Are Now Created by AI Than Humans", 14 oct 2025. https://graphite.io/five-percent/more-articles-are-now-created-by-ai-than-humans
17. Graphite, "AI Now Writes as Many Online Articles as Humans Do", 15 may 2026. https://graphite.io/research/ai-now-writes-as-many-online-articles-as-humans-do
18. Law, R. (Ahrefs), "74% of New Webpages Include AI Content (Study of 900k Pages)", 19 may 2025. https://ahrefs.com/blog/what-percentage-of-new-content-is-ai-generated/
19. Liang, W. et al. "The Widespread Adoption of Large Language Model-Assisted Writing Across Society". arXiv 2502.09747, 2025 (*Patterns*). https://arxiv.org/abs/2502.09747
20. Brooks, C. et al. "The Rise of AI-Generated Content in Wikipedia". arXiv 2410.08044, oct 2024. https://arxiv.org/abs/2410.08044
21. Thompson, B. et al. "A Shocking Amount of the Web is Machine Translated". *Findings of ACL* 2024 (arXiv 2401.05749). https://aclanthology.org/2024.findings-acl.103
22. NewsGuard, "AI Tracking Center" (actualizado 23 jun 2026) y comunicado del datastream con Pangram (12 mar 2026). https://www.newsguardtech.com/special-reports/ai-tracking-center/ · https://www.newsguardtech.com/press/newsguard-launches-real-time-ai-content-farm-detection-datastream-to-counter-onslaught-of-ai-slop-in-news
23. DiResta, R., Goldstein, J. A. "How spammers and scammers leverage AI-generated images on Facebook for audience growth". *HKS Misinformation Review* 5(4), 2024. https://misinforeview.hks.harvard.edu/wp-content/uploads/2024/08/diresta_spammers_scammers_ai_images_facebook_20240815.pdf
24. Kapwing, "AI Slop Report", 28 nov 2025. https://www.kapwing.com/blog/ai-slop-report-the-global-rise-of-low-quality-ai-videos/ · TechSpot: https://www.techspot.com/news/110735-over-21-youtube-now-ai-slop-report.html
25. Deezer Newsroom, 21 jul 2026 y abr 2026. https://newsroom-deezer.com/2026/07/ai-music-exceeds-50-percent-daily-uploads-deezer/ · https://newsroom-deezer.com/2026/04/ai-generated-tracks-represent-44-of-new-uploaded-music/
26. Publishers Weekly, "KDP will limit daily number of new titles", sep 2023. https://www.publishersweekly.com/pw/by-topic/digital/content-and-e-books/article/93207-kdp-will-limit-daily-number-of-new-titles.html
27. Pangram, "Three percent of front-page Amazon reviews are now AI-generated", 4 may 2026. https://www.pangram.com/blog/ai-amazon-reviews
28. Fast Company, The Transparency Company y reseñas falsas con IA (fecha sin verificar, ~dic 2024). https://www.fastcompany.com/91252048/fake-ai-generated-reviews-internet-research
29. Ng, L. H. X., Carley, K. M. *Scientific Reports* 15:10973, 2025. https://doi.org/10.1038/s41598-025-96372-1
30. Varol, O. et al. arXiv 1703.03107, 2017. https://arxiv.org/abs/1703.03107
31. NPR, "A controversial experiment on Reddit reveals the persuasive powers of AI", 7 may 2025. https://www.npr.org/2025/05/07/nx-s1-5387701/a-controversial-experiment-on-reddit-reveals-the-persuasive-powers-of-ai
32. Walker, J. *Reason*, "That Time We Tried To Make Sense of a Statistic in a New York Times Story on Deepfakes", 27 ene 2023. https://reason.com/?p=8220617
33. Futurism, "Experts: 90% of Online Content Will Be AI-Generated by 2026", 18 sep 2022. https://futurism.com/the-byte/experts-90-online-content-ai-generated
34. Europol Innovation Lab, *Facing reality? Law enforcement and the challenge of deepfakes*, 2022. https://www.europol.europa.eu/cms/sites/default/files/documents/Europol_Innovation_Lab_Facing_Reality_Law_Enforcement_And_The_Challenge_Of_Deepfakes.pdf
35. Communicate Magazine, "CIPR Conf 2022: 90% of digital content to be AI-generated by 2026", 30 nov 2022. https://www.communicatemagazine.com/news/2022/cipr-conf-2022-90-of-digital-content-to-be-ai-generated-by-2026
36. Klein, M. ZINE, "Sourcing Truth: A Future of Synthetic Information", 2024. https://zine.kleinkleinklein.com/p/ai-synthetic-content
37. Shumailov, I. et al. "AI models collapse when trained on recursively generated data". *Nature* 631:755–759, 24 jul 2024. https://www.nature.com/articles/s41586-024-07566-y
38. Gerstgrasser, M. et al. "Is Model Collapse Inevitable?…". arXiv 2404.01413, abr 2024. https://arxiv.org/abs/2404.01413
39. Alemohammad, S. et al. "Self-Consuming Generative Models Go MAD". arXiv 2307.01850, jul 2023. https://arxiv.org/abs/2307.01850
40. Bakshi, S., Chakraborty, S. arXiv 2602.10531, feb 2026. https://arxiv.org/abs/2602.10531
41. Keisha, F. et al. "Knowledge Collapse in LLMs". arXiv 2509.04796, sep 2025. https://arxiv.org/abs/2509.04796
42. Longpre, S. et al. "Consent in Crisis: The Rapid Decline of the AI Data Commons". arXiv 2407.14933, jul 2024. https://arxiv.org/abs/2407.14933
43. Villalobos, P. et al. (Epoch AI). "Will we run out of data?". arXiv 2211.04325 (v2, jun 2024). https://arxiv.org/abs/2211.04325
44. Bevendorff, J. et al. "Is Google Getting Worse? A Longitudinal Investigation of SEO Spam in Search Engines". ECIR 2024, pp. 56–71. https://dblp.org/rec/conf/ecir/BevendorffWPS24.html
45. Google, "New ways we're tackling spammy, low-quality content on Search", 5 mar 2024 (actualizado 26 abr 2024). https://blog.google/products/search/google-search-update-march-2024/
46. Muzumdar, P. et al. "The Dead Internet Theory: A Survey…". arXiv 2502.00007, ene 2025. https://arxiv.org/abs/2502.00007
47. Encuestas pagadas por empresas: Tools for Humanity vía Yahoo (2025) https://www.yahoo.com/news/majority-americans-trust-online-less-223305575.html · Talker Research/WordPress https://talkerresearch.com/whats-making-4-in-5-americans-doubt-ai/
48. Minchev et al., *collapsebench*, ICLR 2026 (fuente secundaria). https://iclr.cc/virtual/2026/10019700

---

## Verificación independiente

Revisión hecha el 2026-11-25 por un verificador distinto del autor. Abrí cada fuente citada con WebFetch, y cuando la página no traía la cifra busqué el documento primario (PDF del Bad Bot Report, metodología de Pew, abstract de *Nature* vía Europe PMC). El presupuesto de búsquedas web se agotó a mitad de la revisión, así que varias segundas fuentes salieron de lecturas directas y no de búsquedas.

| # | Afirmación | Veredicto | Detalle | Fuente |
|---|---|---|---|---|
| 1 | Bots 53 % del tráfico en 2025 (40 % malos, 13 % buenos), humanos 47 %; 17.2 billones de peticiones bloqueadas (Thales/Imperva) | Confirmado | El comunicado de Thales (29 abr 2026) da 53 %, 40 % y 47 %, pero **no trae** el 13 % ni los 17.2 billones. Esos dos datos están en el PDF del reporte: la gráfica de 2025 marca 40 % / 13 % / 47 %, y la portada de cifras dice "17.2 TRILLION. The number of bot requests blocked by Thales in 2025". eWeek (11 may 2026) también da los 17.2 billones. Conviene citar el PDF [7], no solo el comunicado [6]. "Billones" está bien en escala larga (10^12), pero en la lámina escribe "17.2 × 10^12" para evitar confusiones. | https://softprom.com/sites/default/files/materials/Imperva%20-%20Bad%20Bot%20Report%20April%202026.pdf · https://www.eweek.com/news/bots-web-traffic-ai-attacks-2025/ |
| 2 | Cloudflare: al 2 dic 2025, humanos 47 % y bots no-IA 44 % de las peticiones HTML; bots IA promedio 4.2 %; Googlebot 4.5 % | Confirmado | Las frases coinciden: "As of December 2, human traffic generated 47% of HTML requests, and non-AI bots generated 44%"; "an average of 4.2% of HTML requests"; Googlebot "originated 4.5% of HTML requests". La fecha de publicación (15 dic 2025) sale de los metadatos de la página. Matiz: 47 % y 44 % son de un solo día, mientras que 4.2 % y 4.5 % son promedios del año, así que no se suman. | https://blog.cloudflare.com/radar-2025-year-in-review |
| 3 | Jul 2025: Anthropic 38,066:1 (286,930:1 en ene), OpenAI ~1,091:1, Google ~5.4:1; 80 % del rastreo de IA es para entrenamiento | Confirmado | La tabla del blog (João Tomé, 29 ago 2025) da Anthropic 286,930.1 → 38,065.7, OpenAI 1,217.4 → 1,091.4 y Google 3.8 → 5.4. El 80 % de entrenamiento (18 % búsqueda, 2 % acción de usuario) corresponde a los **últimos 12 meses**; en los últimos seis meses fue 82 %. La columna "Rango 2025" (pico de ~500k:1, 3,700:1, etc.) viene del Year in Review [9] y está confirmada ahí. La definición de la métrica que da el reporte (peticiones HTML ÷ peticiones con `Referer`) **no aparece** en el blog citado, que solo dice "how many pages a platform crawls compared with how often it drives users". La caída de referidos de Google (−9 % en marzo y junio, −15 % en abril, frente a enero) se mide solo en clientes de noticias. | https://blog.cloudflare.com/crawlers-click-ai-bots-training/ |
| 4 | Con resumen de IA, clic en un resultado en 8 % de las visitas contra 15 % sin resumen; en el enlace del resumen, 1 % | Confirmado | Pew, 22 jul 2025 (Chapekis y Lieb). La muestra es de 900 adultos de EE. UU. del KnowledgePanel Digital, con 68,879 búsquedas de marzo de 2025 (12,593 con resumen). El 1 % es sobre las visitas a páginas *con* resumen. | https://www.pewresearch.org/short-reads/2025/07/22/google-users-are-less-likely-to-click-on-links-when-an-ai-summary-appears-in-the-results/ |
| 5 | ~10 % de una muestra aleatoria (jul 2026) y más de un tercio de las páginas fechadas post-ChatGPT con señales de IA (Pew, 490 mil páginas, Pangram open-weight, umbral 0.2) | Confirmado | La metodología confirma: 10 mil páginas por cada uno de 49 crawls (ene 2021 a jul 2026), modelo `editlens_Llama-3.2-3B`, umbral ≥ 0.2, ~1 % de falsos positivos en los crawls tempranos y 10–15 % de páginas con fecha. Falta un matiz que el reporte omite: el acuerdo de 96 % con Pangram 3.3 tiene un **kappa de Cohen de 0.61**, o sea acuerdo moderado o sustancial, no casi perfecto. También se confirma la comparación con Dolezal et al. (2026, 35 %), que el reporte tenía pendiente. | https://www.pewresearch.org/data-labs/2026/08/20/how-much-of-the-internet-is-written-with-ai/ · https://www.pewresearch.org/data-labs/2026/08/20/methodology-ai-content/ |
| 6 | Artículos principalmente IA: 50.9 % en Q4 2025 y 49.9 % en Q1 2026 (Graphite, 55.4 mil URLs, Pangram + Copyleaks + GPTZero), meseta de cinco trimestres | Confirmado | Graphite, 15 may 2026. Se promedian las **estimaciones por detector** (la proporción trimestral de cada detector), no los puntajes por artículo. Los falsos positivos son 1.84 % (Pangram), 1.84 % (Copyleaks) y 1.36 % (GPTZero). La muestra son artículos con fecha de publicación entre ene 2020 y mar 2026. | https://graphite.io/research/ai-now-writes-as-many-online-articles-as-humans-do |
| 7 | ~86 % de lo que rankea en Google y ~82 % de lo citado por ChatGPT y Perplexity es humano (Graphite) | Corregido | **Las cifras existen, pero la fuente citada está mal.** La página [16] no trae 86 % ni 82 %, solo enlaza a un estudio aparte. La fuente correcta es Graphite, "How Does AI-Generated Content Perform in Search and Answer Engines?" (14 oct 2025): "86% of articles ranking in Google Search are written by humans, and only 14% are generated using AI"; "82% of articles cited by ChatGPT & Perplexity are written by humans". Método: 31,493 keywords en 10 categorías, SERPs de junio de 2025 y el detector de Surfer (4.2 % de falsos positivos). **Ojo con la comparación "50 % publicado vs. 14 % rankeado"**, porque mezcla detectores (Surfer contra el promedio de tres) y periodos (jun 2025 contra Q4 2025/Q1 2026). Graphite misma advierte que cifras con detectores distintos "are not directly comparable". | https://graphite.io/five-percent/ai-content-in-search-and-llms |
| 8 | Pistas 100 % IA: >50 % de las subidas diarias de Deezer en el pico de junio de 2026 (~90 mil al día), 1–3 % de los streams; hasta 85 % de sus streams fraudulentos en 2025 | Confirmado | Deezer, 21 jul 2026. Hay dos matices. (a) El comunicado dice a la vez "nearly 90,000 fully AI-generated tracks every day" y "a monthly average of 90,000 tracks", así que la base de los ~90 mil es ambigua. (b) La página de abril de 2026 da "up to 85%" de fraude en 2025 en el texto, pero "up to 70%" en las notas de fondo. El 10 % de enero de 2025 se confirma (FAQ: ~10 mil al día, ~10 %). El 28 % de septiembre de 2025 **no aparece** en las páginas citadas. | https://newsroom-deezer.com/2026/07/ai-music-exceeds-50-percent-daily-uploads-deezer/ · https://newsroom-deezer.com/2026/04/ai-generated-tracks-represent-44-of-new-uploaded-music/ |
| 9 | NewsGuard ha identificado 3,749 sitios de noticias generados por IA, en 16 idiomas | Confirmado | La página dice "Last Updated June 23, 2026": 3,749 "AI Content Farm" sites en 16 idiomas, con los cuatro criterios. El comunicado del 12 mar 2026 confirma 3,006 sitios y 300–500 nuevos al mes. Los conteos históricos de 49 (may 2023) y 1,121 (nov 2024) **no aparecen** en las fuentes citadas. En la lámina hay que decir "al 23 jun 2026": a ese ritmo, la cifra de hoy podría ser mayor. | https://www.newsguardtech.com/special-reports/ai-tracking-center/ · https://www.newsguardtech.com/press/newsguard-launches-real-time-ai-content-farm-detection-datastream-to-counter-onslaught-of-ai-slop-in-news |
| 10 | El "90 % será sintético para 2026" de Europol viene del libro de Schick (2020), que reporta una frase de Riparbelli sobre video | Confirmado | Reason (Jesse Walker, 27 ene 2023) cita la página 5 de Europol ("Experts estimate that as much as 90% of online content may be synthetically generated by 2026"), dice que Europol cita a Schick y transcribe el libro: "He believes that synthetic video may account for up to 90 per cent of all video content in as little as three to five years". No pude extraer el texto del PDF de Europol (fuentes codificadas), así que la cita de Europol queda confirmada solo vía Reason. Matiz: la propia Schick generalizó la cifra a "digital content" en noviembre de 2022 [35]. | https://reason.com/?p=8220617 |
| 11 | Entrenar recursivamente con contenido de modelos causa defectos irreversibles "in which tails of the original content distribution disappear"; si se acumulan datos reales y sintéticos, el error queda acotado (Gerstgrasser 2024) | Confirmado | El abstract (Europe PMC) dice textual: "indiscriminate use of model-generated content in training causes irreversible defects in the resulting models, in which tails of the original content distribution disappear". Es *Nature* 631:755–759, 24 jul 2024. El texto completo confirma OPT-125m sobre wikitext2 y el escenario con 10 % de datos originales conservados, donde la degradación es "only minor". Gerstgrasser et al. (arXiv 2404.01413, 1 abr 2024): "if data instead accumulate, the test error has a finite upper bound independent of the number of iterations… model collapse no longer occurs". | https://www.nature.com/articles/s41586-024-07566-y · https://arxiv.org/abs/2404.01413 |
| 12 | Sam Altman: "i never took the dead internet theory that seriously but it seems like there are really a lot of LLM-run twitter accounts now" | Confirmado | El texto textual en minúsculas está confirmado por Daily Dot, y el post es del 3 sep 2025. Corrección menor de referencia: el artículo de Futurism citado [4] es del **5 sep 2025** (no del 3) y escribe "I" con mayúscula. | https://www.dailydot.com/news/sam-altman-starting-to-buy-into-dead-internet-theory · https://futurism.com/sam-altman-dead-internet-theory |

### Problemas generales

- **Afirmación sin respaldo sobre Ohanian.** El reporte dice que Ohanian "invierte en productos de 'prueba de humanidad' [3]", pero Fortune [3] no lo menciona. Solo cuenta que Seven Seven Six invirtió en Doji, una app de avatares para probarse ropa. Hay que quitar la frase o buscarle fuente. El vínculo de Altman con World ID es real (cofundó Tools for Humanity), pero tampoco tiene una fuente propia en el reporte.
- **Fuente mal asignada para el dato estrella (86 % / 82 %).** Ver el punto 7. Además, la "brecha publicado vs. rankeado" compara detectores y periodos distintos, así que hay que presentarla como indicio y no como medición directa.
- **Cifras que no aparecen en las fuentes citadas:** 278 canales y $117 M (no están en el blog de Kapwing, que solo da cifras por país y por canal); 28 % de Deezer en sep 2025; 49 y 1,121 sitios de NewsGuard; "ur-text" de Tiffany (no se pudo abrir *The Atlantic*); los meses "mar–ago 2025" de Wikimedia (TechCrunch solo dice "past few months", y conviene citar el blog de Wikimedia como fuente primaria).
- **Venue de Liang et al. sin confirmar.** La página de arXiv no lista publicación en *Patterns*. Hasta confirmarlo, cítalo como preprint. Además, el "~10 %" de ofertas de empleo en firmas pequeñas es "just below 10%".
- **TollBit:** el 0.8 % de CTR es de **Q2** 2025 y no de Q1. Hay que escribir "de 0.8 % (Q2) a 0.27 % (Q4 2025)".
- **Graphite 2025 "corregido por el autor"** es una exageración. Graphite lo marca como *superseded*, dice que la nueva cifra es 3.3 puntos más baja por usar tres detectores y que "the overall story is the same". No es una fe de erratas formal.
- **Thompson et al. (57.1 %):** es el porcentaje de oraciones dentro de un corpus de *tuplas de traducción* (MWccMatrix, 6.38 mil millones de oraciones que ya tienen al menos una traducción), no del web completo. Eso refuerza el veredicto de MAL ATRIBUIDO.
- **Digg:** TechCrunch [5] sí dice que Digg "just shut down because it couldn't get a handle on the bots", y Wikipedia fecha el cierre el 14 mar 2026. Se puede bajar la marca de "sin verificar" a "fuente secundaria".
- **Sesgo de las fuentes:** casi todas las cifras cuantitativas vienen de vendedores con interés (Imperva/Thales y Cloudflare venden anti-bots; Graphite es agencia de SEO; Pangram vende detectores; TollBit vende licencias; NewsGuard vende su datastream). El reporte lo señala bien, pero en la presentación cada cifra debe llevar su "según X, en su red o muestra". Pew, Liang, Brooks y Shumailov son las únicas fuentes sin interés comercial directo.
- **Detectores:** todas las cifras de contenido dependen de detectores probabilísticos (Pangram aparece en Pew, Graphite, NewsGuard y en el estudio de reseñas de Amazon). Si Pangram tiene un sesgo sistemático, se replica en varias fuentes que parecen independientes.
- **Limitación de esta verificación:** el presupuesto de búsquedas se agotó, y no se revisaron en fuente primaria Akamai, Ahrefs más allá de su blog, Bevendorff, Google (45 %), Longpre (más allá del abstract), Muzumdar, Bakshi y Chakraborty, Keisha ni *collapsebench*.
