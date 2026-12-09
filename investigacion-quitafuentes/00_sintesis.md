# Quitafuentes: ¿son reales los diferenciadores? Síntesis de la verificación

Fecha: 2026-12-02. Se pegaron los dos párrafos del servicio en tres LLM externos, que hicieron un análisis competitivo escéptico. Tres agentes verificaron sus afirmaciones contra las fuentes originales. Detalle en `verificacion_competidores.md`, `verificacion_papers.md` y `verificacion_apis.md`.

## Veredicto por diferenciador

| # | Diferenciador | Veredicto tras verificar | Qué hacer |
|---|---|---|---|
| 1 | Intervenir la recuperación bloqueando dominios (causal, no por citas) | **Real hoy.** No se encontró ningún producto, repo ni estudio que bloquee dominios en búsqueda en vivo para medir recomendaciones de marca. Peec y Profound son observacionales y lo dicen en sus propios textos. El interruptor es público (Anthropic, OpenAI, Perplexity), así que no es un foso técnico. | Es el centro del pitch: "intervención contra observación". |
| 2 | Tasa sin búsqueda contra tasa con búsqueda ("memoria") | **No es nuestro.** Evertune lo vende ("the only platform that reports both"), Graphite lo publicó (PKO, 16 oct 2026) y lo recomienda, Elmo lo permite, y Chen & Koudas (arXiv 2610.15033) lo hacen. | Se queda como brazo de control, no como diferenciador. Llamarlo "tasa sin búsqueda", no "parte que es memoria" (no es una resta válida). |
| 3 | Fragilidad por dosis (1, 2, 4, 8, 16) | **Real como métrica de producto; el método tiene antecedentes** (RAGE 2024, Rorseth et al. 2025, AMIP). Nadie lo ofrece comercialmente. | Describirlo como cota superior ("fragilidad ante las k fuentes más leídas"), no como el mínimo. |
| 4 | Placebo y muestreo repetido | **Muestreo repetido: ya es estándar** (Evertune muestrea 100 veces). **Bloques placebo: nadie los usa**, pero son control de calidad interno, no algo que se venda. | Mantenerlos para la credibilidad; no anunciarlos como diferenciador. |

## Lo que cambió del panorama

- **Profound Index existe** (16 jun 2026): leaderboards por industria (50+), actualizado cada semana, con share de citas por dominio. Es "gratis" con formulario de captura. Nuestro índice público solo tiene sentido si publica lo que el suyo no puede: fragilidad por marca y qué dominios mueven la recomendación.
- **"Solo Claude" tiene salida parcial:** Perplexity Agent API (hasta 200 dominios excluidos, USD 2.50 por mil búsquedas, búsqueda con fecha pasada), OpenAI (lista de bloqueo de hasta 100 en la guía, no en la referencia; un usuario reportó fugas en 13 de 213 casos; probar antes), Grok (máximo 5). Gemini queda fuera: la API normal no excluye y los términos de Google prohíben analizar respuestas con búsqueda.
- **Vecinos académicos que hay que citar y contrastar:** Jack et al. (arXiv 2605.27439, mayo 2026; misma herramienta de Anthropic, 37 mil corridas, 215 consultas comerciales, solo observacional, dejan la intervención como trabajo futuro), Chen & Koudas (arXiv 2610.15033), Luo & Chen "One Polluted Page Is Enough" (arXiv 2606.13610; dosis y marcas, pero inyectando contenido), Nestaas et al. (ICLR 2025), Scale AI STC (arXiv 2508.13180; bloqueo de un solo dominio, mide exactitud).

## Errores de los LLM externos

- La cita "does not establish that a source alone caused…" no es de Profound: es de un perfil de Umbrex.
- La página de info.link no es de Graphite, y las 158 mil cifras son respuestas de Chen & Koudas.
- arXiv 2510.22689 no es "RAGE" (es Rorseth et al. 2025, reglas de omisión de fuentes); 2408.09008 no es el AMIP original (es 2011.14999).
- Lo de que CS224V de Stanford enseña el bloqueo de dominios: no se encontró.
- Un análisis contó dos veces el costo ("2–7 USD por consulta × cientos de corridas"). Los 2–7 USD ya incluyen todas las corridas.

## Cambios de diseño adoptados

1. En el brazo con búsqueda no forzar la búsqueda (Graphite midió ~20 puntos de sesgo); reportar con qué frecuencia busca cada consulta.
2. Registrar las URL recuperadas en cada corrida bloqueada para detectar fugas del bloqueo.
3. Agregar un control de dosis igual: bloquear 16 dominios que sí se recuperan pero en posiciones bajas, para separar "se quitó una fuente decisiva" de "se degradó la búsqueda".
4. Bloquear tanto `example.com` como `www.example.com` (uno no cubre al otro).
5. Presupuestar la búsqueda a precio completo incluso en modo por lotes (el descuento aplica a tokens).
6. **Nueva pregunta para la prueba del día 1:** ¿el orden causal de fuentes difiere del orden por número de recuperaciones (lo que Peec ya muestra)? Si no difiere, el producto no tiene razón de existir.

## Frase de novedad corregida

> "Hasta donde pudimos buscar, este es el primer estudio dosis-respuesta que excluye en el momento de la búsqueda los dominios más recuperados por un motor de respuesta en producción, con controles placebo y sin búsqueda, para medir qué tan robustas son sus recomendaciones de marca. El bloqueo previo quitó un solo dominio y midió exactitud (Han et al., 2025); los estudios de marcas en estos motores fueron observacionales (Jack et al., 2026) o inyectaron contenido (Nestaas et al., 2025; Luo & Chen, 2026)."

## Posicionamiento

No competir con los tableros (Peec USD 95–495/mes, Otterly €29–489, Profound enterprise). Ser la prueba de laboratorio que viene después del tablero: "los tableros te dicen qué fuentes aparecen; esto te dice cuáles importan". El foso no es la técnica (copiable en 1–3 meses): sería la base histórica de experimentos, la prueba de que el orden causal difiere del observacional y la cobertura de varios motores.
