# Quitafuentes: documento de diseño

SaaS que audita cómo un motor de IA recomienda marcas y de qué fuentes web depende esa recomendación.

- Fecha: 2026-12-02. Entrega: miércoles 16 de diciembre de 2026 (el proyecto es el examen final de Fuentes de Datos, ITAM).
- **Estado: aprobado por André el 9 de diciembre de 2026, con el cambio de alcance de la sección 19.** Donde la sección 19 contradice a las anteriores, manda la 19.
- Construye: André, solo. Su compañero, Emiliano Millán, aporta ideas y deja evidencia con etiquetas a mano (sección 15).
- Repo: `github.com/butronand-png/proyecto-final-fdd` (público, MIT).
- "Quitafuentes" es nombre clave interno (ver riesgo en sección 17).
- Contexto: `tres-ideas.md`, `investigacion-quitafuentes/00_sintesis.md` y los reportes de `investigacion/` y `sintesis/`.

---

## 1. Intención

Los compradores le preguntan cada vez más a un asistente de IA "¿cuál es el mejor X para Y?" y el asistente contesta con tres o cuatro marcas. Las herramientas que existen (Peec, Profound, Evertune, Otterly, Ahrefs Brand Radar) **observan**: cuentan menciones y qué URL se citan. Quitafuentes **interviene**: hace la misma pregunta cientos de veces, quita fuentes de la búsqueda del motor y mide qué cambia. El cliente recibe tres respuestas: si lo recomiendan, qué tan frágil es su lugar y qué fuentes lo mueven de verdad.

Por qué un SaaS: André quiere que el resultado sea un producto por el que alguien pague, no solo una tarea. El mismo artefacto tiene que aprobar el examen (repo público, Docker Compose, datos reales, demo en vivo) y poder lanzarse el 17 de diciembre.

Narrativa del proyecto: "first-time founders are obsessed with product, second-time founders are obsessed with distribution" (Justin Kan, 2018). Si unas pocas páginas deciden lo que recomienda la IA, hay un incentivo para inundar la web de contenido hecho para la IA, que es la teoría del internet muerto en versión comercial. Quitafuentes vende el diagnóstico, no la inundación.

## 2. Objetivos, no objetivos y anti-objetivos

**Objetivos (al 16 de diciembre)**
1. Una persona crea su cuenta, da de alta su marca y sus consultas, lanza una auditoría y recibe un reporte: la rápida en unos 6 minutos y la completa en 1 a 3 horas, con aviso cuando termina (sección 7.2).
2. El reporte muestra: tasa de recomendación por marca con intervalos, tasa sin búsqueda, fragilidad por dosis, efecto por dominio y si el orden causal de fuentes difiere del orden por frecuencia.
3. Una página pública con el estudio completo de un vertical (CRMs, 10 consultas), con metodología y límites.
4. Todo se levanta con `docker compose up` y tiene un modo de repetición que funciona sin internet y sin llaves.
6. **De preferencia, el SaaS está en internet el 16** en un dominio propio con HTTPS: landing, índice público, lista de espera e inicio de sesión. Las auditorías son solo por invitación (sección 8.1).
5. Los resultados son defendibles: placebos, controles de dosis, detección de fugas y corrección por comparaciones múltiples.

**No objetivos (por ahora)**
- Cobros reales. A lo más, Stripe en modo de prueba si sobra tiempo.
- Vigilancia semanal automática, equipos con varios usuarios y PDF.
- Medir las apps de consumo (ChatGPT, claude.ai). Se mide la API y se dice así.
- Gemini: sus términos prohíben analizar respuestas con búsqueda.

**Anti-objetivos (aunque funcione, sería un fracaso si…)**
- Genera contenido, reseñas o enlaces para manipular a los motores. Quitafuentes solo mide.
- Presenta correlaciones como causas, o la "tasa sin búsqueda" como "porcentaje que viene de la memoria". No es una resta válida.
- Vende el radio de fragilidad como el mínimo exacto. Es una cota superior.
- Deja que un visitante gaste la cuenta de la API sin topes.
- Llega al 16 con una interfaz bonita sobre un método que no se probó.

## 3. Restricciones

| Restricción | Detalle |
|---|---|
| Rúbrica | Repo público con licencia, Docker o Compose, datos reales (no simulados), demo en vivo sin enseñar código, tema autorizado por el profesor, evidencia por integrante. |
| Tiempo | 14 días (2–16 de diciembre). Versión presentable el viernes 11. |
| Máquina | MacBook M2 con 8 GB de RAM y unos 25 GB libres. La VM de Docker tiene ~4 GB. |
| Aula | Puede no tener internet. La demo tiene que poder correr en repetición. |
| Dinero | API: 220–320 USD estimados (prueba del día 1 ~30, estudio 90–130, desarrollo y demo 40–60), con un tope de 400 USD en un workspace dedicado de la consola de Anthropic. Publicación: VPS ~5–10 USD al mes, dominio ~12 USD al año, correo transaccional en plan gratuito. |
| API de Claude | Búsqueda: 10 USD por 1,000 búsquedas más tokens (en lotes el descuento es solo de tokens). `blocked_domains` y `allowed_domains` no se combinan. Bloquear `example.com` no bloquea `www.example.com`. Con nada en la lista quedan resultados vacíos, no un error. |
| Alcance ético | Solo medición. Nada de evasión de detección ni contenido sintético. |

## 4. Enfoques considerados

| Enfoque | Pros | Contras |
|---|---|---|
| **A. Todo en Python: FastAPI + plantillas con HTMX, worker con cola en Redis, Postgres, 4 servicios en Compose** (elegido por André) | Un solo lenguaje; el código del experimento es el del producto; corre sin internet; usa SQL, concurrencia, colas y Docker del curso | Se ve sobrio |
| B. Next.js en Vercel + worker de Python aparte | Se ve como producto comercial; URL pública | Dos lenguajes y dos despliegues; el modo sin internet se complica; quita días al motor |
| C. Streamlit | Sale en un día | No es un SaaS (cuentas, varios clientes, cola); parece tablero de clase |

André eligió A el 2 de diciembre.

## 5. Decisiones

**De André**
- SaaS vendible, construido con el enfoque A.
- Mercado en inglés y global.
- Entrega el 16 de diciembre.
- Presupuesto de API amplio, con tope.
- De preferencia, público en internet para el 16 de diciembre.
- La interfaz en inglés y las demás decisiones de abajo (aprobadas el 2 de diciembre).

**Decisiones de Claude, que André puede cambiar**
- **Cliente:** primero founders y marketing de SaaS B2B en categorías saturadas; las agencias de SEO/GEO entran como canal. El modelo de datos permite varias marcas por cuenta desde el día 1.
- **Precios propuestos:** auditoría rápida 39 USD, completa (10 consultas) 399 USD, paquete para agencia 1,500 USD al mes. En el MVP no se cobra; los precios aparecen en la landing.
- **Motor:** Claude Haiku 5.5 (`claude-haiku-5-5`) con la herramienta de búsqueda web. La versión de la herramienta se fija con la prueba del día 1 (ver 7.1).
- **Vertical del estudio:** CRMs para pymes y agencias, 10 consultas.
- **Licencias:** código MIT; datos y resultados del estudio CC BY 4.0. Queda pendiente confirmar los términos de Anthropic sobre publicar resultados (investigación legal de esta noche).
- **Datos que se publican en el repo** (para el modo de repetición y el estudio): texto de las respuestas, URL, título y dominio de cada resultado, marcas extraídas y uso. No se guarda ni se publica `encrypted_content` ni el contenido de las páginas. Se revisa cuando llegue la investigación legal.
- **Idioma:** la interfaz y los reportes van en inglés, porque el mercado es global. La demo se narra en español. El README va en inglés con un resumen en español para el curso. Los textos fijos del reporte citados en este documento se traducen al inglés.
- **Paper:** no se entrega el 16. El análisis agregado vive en un notebook y en la página pública. El paper se escribe del 17 al 31 de diciembre (plan de distribución).
- **Otros verticales:** cualquier vertical se puede auditar. Si no es CRM, el reporte lleva el aviso "extracción no validada para este vertical". Los alias se normalizan solos y el admin puede corregirlos después; no hay cola de revisión.
- **Estadística y costo:** se suben las corridas por brazo y se cambia la prueba principal a una de tendencia por dosis (secciones 7.2 y 7.4). El costo de la auditoría completa sube de ~6 a ~9 USD por consulta; el margen con el precio de 399 USD sigue en ~75 %.

## 6. Producto

### 6.1 Usuarios y flujos

1. **Registro e inicio de sesión** con enlace al correo. En producción el correo sale por un proveedor transaccional. En desarrollo y en el modo sin internet, el enlace aparece en una página "buzón" que solo existe fuera de producción. Cualquiera puede entrar a la lista de espera, pero solo las cuentas invitadas por el admin tienen créditos para auditar.
2. **Marcas:** una cuenta da de alta una o varias marcas. Cada marca tiene nombre, alias, competidores opcionales y vertical.
3. **Nueva auditoría:**
   - Se elige la marca, se escriben de 1 a 10 consultas en inglés y la profundidad (rápida o completa).
   - Se muestra el costo estimado y el saldo de créditos.
   - Al lanzar se reserva el costo.
4. **Progreso:** la página se actualiza con HTMX (corridas hechas sobre el total, costo real acumulado).
5. **Reporte:** el que se bosquejó en la conversación (abajo). Exporta CSV.
6. **Índice público:** página sin sesión con el estudio de CRMs, la metodología y los límites.
7. **Landing:** qué hace, a quién sirve, precios, lista de espera.

### 6.2 Reporte (por consulta)

```
"best CRM for small agencies" · Claude Haiku 5.5 por API · 280 corridas · 2026-12-10

¿A quién recomienda?          con búsqueda   sin búsqueda
  HubSpot    ████████████ 82 % [74–88]   90 % [79–96]
  Nido CRM   ██████       41 % [32–51]   12 % [5–25]
  ...
  Variación normal entre corridas (placebo): ±6 puntos

Fragilidad (cota superior)
  Nido CRM: cae de 41 % a 9 % al quitar las 4 fuentes más leídas.
  HubSpot: robusta (> 16): quitando 16 fuentes no cae ni a la mitad.
  Zoho: no concluyente con esta muestra.

Fuentes que mueven la recomendación (quitando una a la vez)
  dominio          frecuencia   efecto en Nido CRM
  g2.com           #1           −34 pts [−52, −12]  ★
  reddit.com       #2            −2 pts [−15, +11]
  zapier.com       #5            −9 pts [...]
  ¿El orden causal coincide con el de frecuencia?  No (ρ = 0.1)

Calidad de la medición
  La búsqueda ocurrió en 93 % de las corridas · fugas del bloqueo: 0.4 %
  Control de dosis (16 dominios de rango bajo): −3 pts, sin efecto
```

El reporte se muestra en inglés (aquí va en español solo como ilustración). El texto fijo dice: "Mide a Claude por API, no a las apps de consumo" y "La fragilidad es una cota superior".

### 6.3 Créditos y topes

- Cada cuenta tiene créditos en dólares, que en el MVP asigna el admin.
- Una auditoría reserva su costo estimado, cobra el real y libera la diferencia.
- Hay un tope global diario (`MAX_DAILY_USD`) y un tope por auditoría. Si se alcanzan, el worker detiene la auditoría y la marca como "pausada por presupuesto".

## 7. Método de medición

### 7.1 La corrida

- Una corrida es una pregunta al motor: el mensaje de usuario es la consulta tal cual, sin system prompt, con la temperatura por omisión.
- La herramienta de búsqueda va con `max_uses` = 5 y sin forzar la búsqueda. Graphite midió ~20 puntos de sesgo cuando se fuerza.
- **Versión de la herramienta:** si Haiku 5.5 acepta `web_search_20260209` o posterior, se usa con `allowed_callers: ["direct"]` para recibir los resultados crudos. Si no, se usa `web_search_20250305`. La prueba del día 1 lo decide y la versión queda fija en la configuración.
- Se guarda la respuesta cruda completa (JSONB):
  - texto;
  - si buscó y cuántas veces;
  - cada resultado (URL, dominio registrable, título, posición);
  - citas;
  - uso de tokens y costo.

### 7.2 Brazos por consulta

| Brazo | Qué es | Rápida | Completa |
|---|---|---|---|
| B0 | Con búsqueda, sin bloqueo | 40 | 60 |
| SB | Sin herramienta de búsqueda | 20 | 20 |
| D2, D4, D8, D16 | Bloquear los k dominios más recuperados en B0 | D4 y D16, 30 c/u | 30 c/u |
| LOO | Bloquear uno por uno los 5 dominios más recuperados | — | 30 c/u (150) |
| P16 | Placebo: 16 dominios plausibles que no aparecieron en B0 | 30 | 30 |
| C16 | Control de dosis: 16 dominios que sí aparecieron pero en rangos de frecuencia 17–32 | — | 30 |
| **Total** | | **~150 corridas, ~3.3 USD, ~6 min** | **~410 corridas, ~9 USD, ~15 min por consulta** |

Tiempos estimados a ~25 corridas por minuto. Una auditoría completa de 10 consultas tarda de 1 a 3 horas, según los límites de la cuenta, y avisa por correo cuando termina. B0 lleva más corridas porque se compara contra todos los demás brazos.

Notas:
- Los costos suponen ~0.022 USD por corrida con Haiku. Se recalculan con lo que mida el día 1.
- Las listas de bloqueo incluyen cada dominio con y sin `www.`.
- B0 y SB corren primero. Con B0 se construyen los demás brazos.
- La pila de placebos sale de dominios que el motor sí recupera en otras consultas (de la misma auditoría, del estudio o de auditorías anteriores) y que no aparecieron en B0 de esta consulta. Es una tabla `domain_pool` en Postgres que crece con el uso, así que funciona sin internet. El estudio de CRMs y las pruebas del día 1 la siembran.
- Si no hay 32 dominios distintos para armar C16, se usa lo que haya y el reporte lo dice.
- Dentro de cada fase, el orden de las corridas se mezcla al azar para que los brazos no queden separados en el tiempo.

### 7.3 Extracción de marcas

- Haiku 5.5 con una herramienta forzada (`tool_choice` a una herramienta `record_brands`) devuelve la lista ordenada de marcas que la respuesta **recomienda**, distinta de las que solo menciona.
- Las marcas se normalizan con una tabla de alias por vertical, con sugerencias automáticas y revisión humana.
- La extracción se valida con 150–200 respuestas etiquetadas a mano por el compañero. Meta: F1 ≥ 0.9. Si no se alcanza, se ajusta el prompt o la tabla antes de correr el estudio.

**Reglas de etiquetado (qué cuenta como "recomendada").** Se usan igual para las etiquetas a mano y para el prompt del extractor:

| Caso | Etiqueta |
|---|---|
| Aparece como opción adecuada para quien pregunta, aunque sea en una lista neutral de "top options" | **Recomendada** |
| Recomendada con matices ("buena pero cara", "algo grande para agencias chicas") pero sigue presentada como opción | **Recomendada** |
| Recomendada solo para otro segmento ("si fueras enterprise, usa X") | **Condicional**: se guarda la etiqueta y cuenta como no recomendada en la métrica principal |
| Desaconsejada, o citada solo como fuente | **No recomendada** |
| X en consultas "alternatives to X" | **No recomendada** (es lo que se quiere reemplazar) |

Se guarda también el lugar en el que aparece cada marca.

### 7.4 Métricas

- **Tasa de recomendación** por marca y brazo, con intervalo de Wilson.
- **Marcas analizadas:** la marca auditada y hasta 4 competidores (los que dio el cliente o, si no dio, los 4 más frecuentes en B0). Las demás marcas se muestran solo con su tasa, sin pruebas.
- **Efecto del brazo** contra B0: diferencia de proporciones con intervalo de Newcombe. Se muestra para todas las marcas analizadas, como estimación con su intervalo.
- **Prueba principal por marca:** prueba de tendencia de Cochran-Armitage sobre las dosis 0 (B0), 2, 4, 8 y 16. Usa todas las corridas de dosis a la vez, así que tiene mucha más potencia que comparar brazo contra brazo. Benjamini-Hochberg se aplica **por consulta**, sobre las 5 marcas analizadas (familia de 5 pruebas).
- **Tasa sin búsqueda** (SB). Se presenta al lado de B0, nunca como resta.
- **Fragilidad (cota superior), con tres estados posibles:**
  - **Radio k:** la prueba de tendencia es significativa tras BH. k es la menor dosis cuya tasa estimada cae al menos 50 % respecto a B0. Se reporta con un intervalo bootstrap.
  - **Robusta (> 16):** el intervalo de D16 excluye una caída de 50 %. Se puede afirmar que quitar 16 fuentes no la tumba.
  - **No concluyente:** ninguno de los dos casos. El reporte dice "con esta muestra no se puede afirmar" y ofrece ampliar la auditoría.
- **Controles de la fragilidad:** P16 y C16 se muestran como chequeo. Si C16 cae casi tanto como D16, el reporte avisa que la caída puede deberse a que la búsqueda se degradó y no a fuentes específicas.
- **Efecto por dominio:** los brazos LOO, con 30 corridas cada uno, solo para la marca auditada. Se muestra el efecto con su intervalo de Newcombe para los 5 dominios, con BH sobre esos 5. La marca ★ significa q < 0.10. El reporte dice que solo se detectan efectos grandes (≈ 30 puntos) y que "sin ★" quiere decir "no detectable con esta muestra", no "sin efecto".
- **Causal contra frecuencia:** correlación de Spearman entre el orden de los 5 dominios por frecuencia en B0 y su orden por efecto LOO, más una indicación de si el top-3 cambia. En el estudio se agrega sobre las 10 consultas.
- **Calidad:**
  - tasa de búsqueda por brazo;
  - tasa de fugas (resultados de dominios bloqueados en corridas que los bloqueaban; alerta si pasa de 2 %);
  - tasa de errores;
  - costo real.

### 7.5 Estudio del vertical (página pública; el paper viene después del 16)

- 10 consultas de CRM con demanda real, de tipo "best X for Y" y "alternatives to X".
- Cada una con la auditoría completa: ~4,100 corridas, unos 90–130 USD.
- Análisis agregado: distribución de efectos de dominios reales contra placebos y proporción de efectos no nulos (π0 de Storey), además de la comparación causal contra frecuencia en las 10 consultas.
- Frase de novedad: la de `investigacion-quitafuentes/00_sintesis.md`.
- Vecinos que hay que citar: Jack et al. 2026, Chen & Koudas 2026, Luo & Chen 2026, Nestaas et al. 2025 y Han et al. 2025 (STC).

## 8. Arquitectura

```
navegador ──HTTP──> web (FastAPI + Jinja2 + HTMX)
                        │  encola trabajos           ▲ lee resultados
                        ▼                            │
                    redis (cola arq + límite de tasa)│
                        │                            │
                        ▼                            │
                    worker (arq) ──> motor (Claude | Repetición | Perplexity*)
                        │
                        ▼
                    postgres (cuentas, auditorías, corridas crudas, métricas)
```
\* Perplexity solo si sobra tiempo.

- **Producción:** el mismo Compose corre en un VPS (decisión de Claude: Hetzner o similar, 4 GB de RAM, ~5–10 USD al mes) con un servicio extra, Caddy, como proxy con HTTPS automático. Se activa con un perfil `prod` de Compose. Ver 8.1.
- **Imágenes:** `web` y `worker` comparten imagen (Python 3.12, dependencias con uv). Postgres 16 y Redis 7 oficiales. Hay límites de memoria en Compose para caber en ~4 GB.
- **Configuración:** variables de entorno, desde `.env` (no se sube al repo; se sube `.env.example`).
  - `ENGINE_MODE=live|replay`
  - `ANTHROPIC_API_KEY`
  - `MAX_DAILY_USD`
  - `MAX_CONCURRENCY`
  - `RUNS_PER_MINUTE`
  - `SEARCH_TOOL_VERSION`
  - `ENGINE_MODEL`
- **Sin internet:** Chart.js y HTMX van incluidos en el repo, sin CDN. tldextract usa una copia local de la Public Suffix List.
- **Interfaz del motor:** `run(query, blocked_domains | None, search_enabled) -> RunResult`. Tiene tres implementaciones:
  - `ClaudeEngine`.
  - `ReplayEngine`: lee corridas grabadas en JSONL por (consulta, brazo, índice); si falta una corrida, se usa otra del mismo brazo.
  - `PerplexityEngine` (extra).
- **Concurrencia y fallos:**
  - Semáforo de concurrencia y límite de tasa con un token bucket en Redis.
  - Reintentos con espera exponencial ante 429, 529 y 5xx.
  - Cada corrida tiene un ID determinista, así que un reintento no cuenta doble.
  - El worker puede reiniciarse y retomar una auditoría donde iba.
- **Modelo de datos (tablas):** `account`, `user`, `login_token`, `brand`, `brand_alias`, `audit`, `audit_query`, `arm`, `run`, `retrieved_result`, `citation`, `extraction`, `brand_mention`, `metric`, `credit_ledger`. Las migraciones se hacen con Alembic.
- **Seguridad básica:**
  - Cookies de sesión firmadas.
  - CSRF en los formularios.
  - Las auditorías solo las ve su cuenta.
  - El admin se define por variable de entorno.

### 8.1 Publicación en internet

- **Dónde:** un VPS con Docker (decisión de Claude: Hetzner; cualquier VPS de 4 GB sirve). Se despliega con `docker compose --profile prod up -d`. Caddy obtiene el certificado HTTPS solo.
- **Lo que tiene que hacer André** (requiere su tarjeta y sus cuentas): crear la cuenta del VPS, comprar el dominio una vez que haya nombre (sección 17) y crear la cuenta del proveedor de correo.
- **Correo:** Resend o similar (decisión de Claude), con los registros DNS de verificación en el dominio. Se usa para los enlaces de inicio de sesión y el aviso de auditoría terminada.
- **Qué es público:** la landing, el índice de CRMs, la metodología, la lista de espera, la política de privacidad y el inicio de sesión.
- **Qué requiere invitación:** lanzar auditorías. El admin invita desde la lista de espera y asigna créditos.
- **Protección contra abuso:**
  - Límite de envíos de enlaces por IP y por correo.
  - Un campo trampa (honeypot) en los formularios.
  - El tope global diario de gasto (`MAX_DAILY_USD`) también aplica en producción.
- **Secretos:** solo en el `.env` del servidor, que nunca se sube al repo.
- **Respaldos:** `pg_dump` nocturno en el servidor.
- **Privacidad:** página breve que explica que se guarda el correo para la lista de espera y el inicio de sesión. Se revisa con la investigación legal.
- **La demo del 16:** si el aula tiene internet, se presenta sobre la URL pública. Si no, sobre la laptop en modo de repetición. Se ensayan las dos el lunes 14.

## 9. Pipeline de una auditoría

1. Se valida y se reserva el costo.
2. Fase 1: B0 y SB, mezclados.
3. Se extraen marcas y dominios de B0. Se arman D2–D16, LOO, P16 y C16.
4. Fase 2: los brazos de bloqueo, mezclados.
5. La extracción de marcas corre a medida que terminan las corridas.
6. Se calculan y guardan las métricas.
7. El reporte queda listo. Se cobra el costo real y se libera el resto.

Si algo falla, la auditoría queda en "error" con el motivo y se puede reanudar.

## 10. Prueba del día 1 (antes de construir el producto)

Es un script provisional en `spike-dia1/`, que no forma parte del producto. Cuesta unos 30 USD. Se corre con luz verde de André.

| Prueba | Qué se corre | Se abandona o se ajusta si… |
|---|---|---|
| 0. Cuenta | Límites de la API y tope del workspace | No permite ~20 corridas por minuto |
| 1. Herramienta | Qué versión acepta Haiku 5.5; tokens y costo reales por corrida | El costo por corrida es más del doble de lo supuesto: se recalcula el diseño |
| 2. El filtro funciona | 2 consultas: 15 B0, 15 bloqueando el dominio principal, 15 placebo | Fugas > 2 % o búsqueda en < 80 % de las corridas |
| 3. El efecto existe | 6 consultas: 40 B0, 40 bloqueando los 10 principales, 40 SB | Ninguna marca se mueve 25–30 puntos |
| 4. Causal contra frecuencia (nueva) | 2 mejores consultas: LOO de los 5 dominios principales, 30 c/u | No se abandona, pero si el orden causal es igual al de frecuencia en ambas, se replantea el valor del producto con André |

Si la prueba 3 sale nula, el proyecto sigue como estudio ("no hay una fuente que decida: hay consenso redundante") y el producto se reenfoca en la tasa con y sin búsqueda. Antes de seguir, se decide con André.

## 11. Demo (10 minutos, sin enseñar código)

1. La landing y el problema (1 minuto).
2. La misma pregunta 20 veces da listas distintas: por qué hay que medir con muchas corridas (1 minuto).
3. Crear una cuenta y lanzar una auditoría rápida, en vivo si hay internet o en repetición si no (3 minutos).
4. Leer el reporte: fragilidad, fuentes que mueven y causal contra frecuencia (3 minutos).
5. El índice público de CRMs y el hallazgo principal (1 minuto).
6. Límites y lo que sigue (1 minuto).

## 12. Pruebas y calidad

- pytest:
  - estadística contra valores conocidos (Wilson, Newcombe, BH);
  - normalización de dominios;
  - construcción de brazos;
  - topes de presupuesto;
  - `ReplayEngine`.
- Una prueba de integración corre una auditoría completa en modo repetición. Si hay tiempo, también en GitHub Actions.
- Un script evalúa la extracción contra las etiquetas del compañero (precisión, recall y F1).

## 13. Calendario y cortes

| Días | Entregable |
|---|---|
| Mié 2 – jue 3 | Llave, mensaje al profesor y prueba del día 1. Decisión de seguir. |
| Vie 4 | Diseño aprobado, plan y esqueleto del repo con Compose. El compañero empieza a etiquetar. |
| Sáb 5 – lun 7 | Motor, extracción, modelo de datos y pipeline. Arranca el estudio. |
| Mar 8 – vie 11 | Cuentas, auditoría, progreso, reporte y estadística. **Versión presentable.** |
| Sáb 12 – dom 13 | Índice público, modo de repetición pulido y landing. **Despliegue en el VPS con dominio, HTTPS y correo.** Perplexity si vamos adelantados. |
| Lun 14 | Se congelan las funciones. Se ensaya la demo en la URL pública y sin internet. |
| Mar 15 | Colchón: README, licencia, evidencia. |
| Mié 16 | Entrega. |

**Orden de recorte, si falta tiempo:** primero Perplexity, luego Stripe, luego créditos (solo topes globales), luego C16 (queda solo P16). La publicación en internet se recorta solo si el sábado 12 el núcleo todavía no funciona; en ese caso se publica el 17.

**Lo que nunca se recorta:** el motor, la extracción validada, los placebos, el reporte, la repetición y Compose.

## 14. Riesgos y plan B

| Riesgo | Plan |
|---|---|
| Efecto nulo el día 1 | Ver sección 10. |
| Límites de tasa de la cuenta | Bajar la concurrencia, repartir el estudio en más horas y usar lotes para la extracción. |
| Costo por corrida mayor al supuesto | Recalcular el número de corridas por brazo; el tope del workspace protege. |
| Extracción con errores | Tabla de alias y etiquetas a mano antes del estudio. |
| Memoria de la laptop | Límites en Compose e imágenes slim. El estudio corre en el worker, no en el navegador. |
| Aula sin internet | Modo de repetición ensayado el lunes 14. |
| La API cambia | Versión de la herramienta y modelo fijos en la configuración; las respuestas crudas se guardan. |

## 15. Evidencia del compañero

El compañero hace:
- las etiquetas a mano de 150–200 respuestas, en CSV, subidas por pull request;
- la revisión de la tabla de alias de CRMs;
- issues con hallazgos del estudio;
- revisar la sección de narrativa del README.

Todo queda en el historial de git.

## 16. Lo que queda a criterio del constructor

- Librerías concretas: arq u otra cola sobre Redis; SQLAlchemy 2 o similar.
- Estilo visual, siempre sobrio y legible.
- Umbrales finos (por ejemplo, el 50 % relativo de la fragilidad) y el número de corridas por brazo, si el día 1 indica otra cosa. Cualquier cambio se documenta en la metodología.
- La estructura de carpetas del repo y el nombre del repo.

## 17. Riesgos de negocio y decisiones pendientes

- **Nombre (decisión pendiente de André, a más tardar el jueves 10):** el nombre clave original ("Jenga") es una marca registrada de un juego de mesa, así que no sirve para un dominio, un repo ni un producto público. Desde el 9 de diciembre el nombre clave interno es "Quitafuentes". Como el SaaS sale a internet el 16, hace falta un nombre público y un dominio antes del despliegue; el código lee el nombre de la variable `PRODUCT_NAME`, así que la decisión no frena la construcción.
- **Que alguien pague:** no está probado. La investigación de distribución (programada para esta noche) y el plan de ventas de diciembre y enero lo abordan.
- **Copia:** cualquiera puede copiar la técnica en 1–3 meses. El foso sería la base histórica de experimentos y la evidencia de que el orden causal difiere del observacional.

## 18. Cambios que propone la investigación de distribución (3 de diciembre; aprobados el 9 de diciembre; los precios los sustituye la sección 19.1)

Vienen de `investigacion-distribucion/00_sintesis.md`, sección 10.

- **Obligatorio antes de publicar el 16:**
  - Nombre nuevo en todo lo público.
  - Páginas de aviso de privacidad y de términos.
  - Consentimiento en la lista de espera.
  - Aviso modelo en el reporte y en el estudio (que las salidas pueden estar equivocadas, qué mide y qué no).
  - Mostrar citas cuando se muestre texto de respuestas de Claude.
  - Nada de Perplexity en lo público, por sus términos.
- **Precios en la landing:**
  - Auditoría completa a 499 USD como precio de lanzamiento.
  - Sin la revisión de 39 USD.
  - Para agencias, precio por auditoría con marca blanca (299 USD, o 5 por 1,250).
- **Redacción:** en el reporte y en los estudios se describen mediciones ("the recommendation rate fell from X to Y when…"), no juicios ("brand X is fragile").
- **Opcional, si da tiempo:** un explorador del estudio sin registro (si no, en enero).

## 19. Alcance aprobado el 9 de diciembre: el experimento

Viene de `investigacion-distribucion/7_mapa_de_mercado.md` (sección "Recomendación") y de los datos de la prueba del día 1. André lo aprobó el 9 de diciembre. Sustituye lo que contradiga a las secciones 2, 5, 6, 7.2, 7.4, 8, 11 y 13. El plan de construcción está en `diseno/2026-12-09-plan-construccion.md`.

### 19.1 Cliente, oferta y precios

- **Cliente:** SaaS B2B retadoras (Serie A a C, que no son el #1 de su categoría) que gastan en PR, en perfiles de sitios de reseñas o en colocaciones declaradas, en el momento de renovar ese gasto. Los líderes no son cliente objetivo: en el día 1, 20 de 23 marcas líderes casi no se movieron con 10 dominios bloqueados.
- **Producto:** un **experimento** por pregunta de compra. La palabra "auditoría" ya no se usa.
  - El cliente trae hasta 10 fuentes (dominios o URLs) en las que gasta o piensa gastar.
  - Se bloquea cada una por separado, con placebos, y se entrega el efecto de cada fuente en su tasa de recomendación, con intervalo y etiqueta.
  - Incluye la curva de dosis del líder de su categoría.
- **Encuadre:** "dónde invertir tu PR y tus reseñas legítimas". Nunca "qué colocaciones comprar" ni "cómo hacer que Claude te recomiende". La Usage Policy de Anthropic prohíbe servicios para manipular las fuentes de los sistemas de IA (`investigacion-distribucion/5_legal_y_riesgos.md`). Solo se habla de colocaciones declaradas.
- **Precios en la landing:**
  - 499 USD por experimento, precio de fundador (lista: 990).
  - Programa de 1,490 USD, con re-mediciones a 30, 60 y 90 días.
  - Sin la revisión de 39 USD y sin la marca blanca de 299 USD. El paso de 149 USD abonable no aparece en el MVP.
  - En el MVP no se cobra.
- **Lo gratis:** el estudio público por categoría y un hallazgo causal por marca. El hallazgo lo entrega André a mano y sale del mismo motor; no es una función aparte.

### 19.2 Qué se construye (el 20 %) y qué sale del MVP

| Se construye | Sale del MVP |
|---|---|
| Motor (Claude y repetición) en el worker, con cola, límite de tasa y topes de gasto | Cuentas de clientes, inicio de sesión por correo, créditos y saldo |
| Experimento de una pregunta: B0, SB, un brazo por fuente, placebos y curva de dosis | Seguimiento diario, tableros y puntajes |
| Reporte de una página por experimento, con enlace secreto para el cliente y CSV | Brazo C16 y bootstrap del radio de fragilidad |
| Acceso de admin con una contraseña para lanzar experimentos | Proveedor de correo (el MVP no manda correos) |
| Landing, metodología, privacidad, términos y lista de espera con consentimiento | Perplexity y Stripe |
| Estudio público de CRMs (10 preguntas) | Varias preguntas por experimento (se lanzan varios experimentos) |
| Compose, modo de repetición y publicación en el VPS | Alembic (el esquema vive en un `schema.sql` idempotente) |

### 19.3 Brazos de un experimento (sustituye a 7.2)

| Brazo | Qué bloquea | Corridas |
|---|---|---|
| B0 | Nada; con búsqueda | 60 |
| SB | Sin la herramienta de búsqueda | 20 |
| `SRC:<fuente>` | Una fuente del cliente (dominio o ruta). Sin fuentes del cliente (modo estudio): uno por uno, los 5 dominios más recuperados en B0 | 30 c/u |
| D2, D4, D8, D16 | Los k dominios más recuperados en B0 | 30 c/u |
| `PL:<dominio>` (2 brazos) | Un dominio plausible que no apareció en B0 (placebo de una fuente) | 30 c/u |
| P16 | 16 dominios plausibles que no aparecieron en B0 (placebo de dosis) | 30 |
| **Total con 10 fuentes** | | **590 corridas, ≈ 9.4 USD** |
| **Total en modo estudio** | | **440 corridas, ≈ 7 USD** |

- Costos con lo medido el día 1: 0.0152 USD por corrida con búsqueda, 0.0004 sin búsqueda y 0.0002 por extracción. Se suma un margen por el `max_tokens` más alto (19.5), así que la estimación usa 0.0165 por corrida con búsqueda.
- Los dominios plausibles salen de la tabla `domain_pool`, que se siembra con los 361 dominios del día 1 y crece con cada B0.
- B0 y SB corren primero. Con B0 se arman los demás brazos.
- Dentro de cada fase, el orden de las corridas se mezcla al azar.
- En modo estudio no hay marca del cliente: la marca analizada es la más recomendada en B0.

### 19.4 Métricas, etiquetas y redacción del reporte (ajusta 7.4)

- **Tasa de recomendación** con intervalo de Wilson, en B0 y SB. Se calcula para la marca del cliente, sus competidores (hasta 4) y el líder (la marca con la tasa más alta en B0).
- **Efecto de cada fuente** sobre la marca del cliente:
  - tasa sin la fuente menos tasa en B0;
  - intervalo de Newcombe al 95 %;
  - p de la prueba exacta de Fisher, de dos colas;
  - Benjamini-Hochberg sobre las fuentes del experimento (los placebos no entran en la familia).
- **Etiqueta por fuente:**
  - "Moves your rate" si q < 0.10;
  - "Possible effect" si q ≥ 0.10 y el efecto es de al menos 10 puntos en valor absoluto;
  - "No detectable effect at this sample size" en los demás casos.
- **Placebos:** el efecto de cada `PL:` y de P16 se muestra igual que el de una fuente, como referencia de la variación normal.
- **Curva de dosis:**
  - tasa en 0 (B0), 2, 4, 8 y 16 dominios bloqueados, para la marca del cliente y para el líder, con intervalo de Wilson;
  - prueba de tendencia de Cochran-Armitage;
  - Benjamini-Hochberg sobre las marcas de la curva.
- **Frecuencia contra causa:**
  - el lugar de cada fuente por frecuencia de recuperación en B0, junto a su efecto;
  - el Spearman, cuando hay al menos 3 fuentes recuperadas en B0.
  - Una fuente que no aparece en B0 se marca "not retrieved in baseline".
- **Calidad:**
  - tasa de búsqueda;
  - fugas por brazo, es decir, resultados que coinciden con lo bloqueado (alerta si pasan de 2 %);
  - errores;
  - respuestas cortadas por `max_tokens` (alerta si pasan de 5 %);
  - costo real.
- **Redacción:** se describen mediciones, no juicios. Ejemplo: "Your recommendation rate fell from 83% to 13% when g2.com was blocked".
- **Avisos fijos** (en inglés, en el reporte y en el estudio):
  - "Measures Claude Haiku 5.5 through the API with web search. It does not measure the Claude apps or other AI assistants."
  - "AI outputs can be wrong, and they change over time."
  - "These are measured effects, not guarantees. A source with no detectable effect may still matter at a larger sample size."

### 19.5 Cambios técnicos

- **`max_tokens` sube de 1,024 a 4,096.** En la prueba del día 1 se cortó el 69 % de las corridas con búsqueda (604 de 870). Las comparaciones entre brazos siguen valiendo, porque el corte fue igual en todos, pero las tasas absolutas eran de respuestas cortadas. El reporte muestra cuántas respuestas se cortan.
- **Bloqueo de un dominio:** se manda el dominio y su variante `www.`, que en el día 1 dieron 0 % de fugas. La documentación dice que un dominio cubre sus subdominios, así que la variante `www.` es una redundancia segura.
- **Bloqueo de una ruta** (`g2.com/categories/crm`): se manda como ruta. **No está verificado.** Se prueba con unas 20 corridas (≈ 0.30 USD) antes de ofrecerlo. Si hay fugas, esa fuente se bloquea como dominio y el reporte lo dice.
- **Base de datos:** psycopg 3 con SQL directo, sin ORM. El esquema vive en `app/schema.sql`, que es idempotente y se aplica al arrancar.
- **Un experimento es una sola pregunta.** El reporte se calcula al terminar y se guarda como JSON en la fila del experimento.
- **Por omisión `ENGINE_MODE=replay`**, así que nada gasta dinero hasta que se pida `live` de forma explícita.
- **El nombre público** sale de `PRODUCT_NAME`. "Quitafuentes" no aparece en ninguna página.

### 19.6 Calendario nuevo (sustituye a la sección 13)

| Día | Entregable | Lo que necesita de André |
|---|---|---|
| Mié 9 | Diseño aprobado, plan, repo conectado y kit de etiquetado para Emiliano | Revisar el plan |
| Jue 10 | Esqueleto con Compose, dominios, estadística, motor y extracción | **Nombre público**; luz verde para la prueba de rutas (≈ 0.30 USD) |
| Vie 11 | Esquema, brazos, reporte (cálculo), pipeline y worker. Emiliano entrega etiquetas | — |
| Sáb 12 | Admin y página del reporte; grabar el experimento de la demo (≈ 9 USD) | Luz verde para grabar; **VPS y dominio** |
| Dom 13 | Landing, legales, lista de espera y metodología; correr el estudio (≈ 70 USD); publicar en el VPS | "correlo" para el estudio |
| Lun 14 | Página del estudio; se congelan las funciones; ensayo de la demo en línea y sin internet | Ensayar |
| Mar 15 | README, evidencia de los dos integrantes, colchón | — |
| Mié 16 | Entrega | — |

- **Orden de recorte:**
  1. la página del estudio queda como resumen estático;
  2. la publicación en el VPS pasa al 17;
  3. la curva de dosis;
  4. P16.
- **Nunca se recorta:** el motor, el bloqueo con placebos, el reporte, la repetición y Compose.
- **Requisito para correr el estudio:** la extracción alcanza F1 ≥ 0.9 contra las etiquetas de Emiliano.

### 19.7 Demo (ajusta la sección 11)

1. La landing y el problema (1 minuto).
2. La misma pregunta da listas distintas (1 minuto).
3. Lanzar un experimento desde el admin, en vivo o en repetición (3 minutos).
4. Leer el reporte: qué fuentes mueven la tasa, los placebos y la curva del líder (3 minutos).
5. El estudio público de CRMs (1 minuto).
6. Límites y lo que sigue (1 minuto).
