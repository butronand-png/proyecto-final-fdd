# Investigación — índice y lectura rápida

Corrida: 2026-11-25 · 6 frentes + 6 verificadores independientes · ~54 mil palabras.
Cada reporte termina con "## Verificación independiente" (tabla de afirmaciones revisadas).

| Frente | Archivo | Afirmaciones revisadas | Confirmadas | Corregidas | Refutadas |
|---|---|---:|---:|---:|---:|
| A. Internet muerto | `A_internet_muerto.md` | 12 | 11 | 1 | 0 |
| B. Detección | `B_deteccion_buscadores_y_plataformas.md` | 12 | 10 | 2 | 0 |
| C. Inbound y distribución | `C_inbound_y_distribucion.md` | 12 | 9 | 3 | 0 |
| D. Ángulos nuevos | `D_angulos_nuevos.md` | 13 | 11 | 2 | 0 |
| E. Fuentes de datos | `E_fuentes_de_datos.md` | 12 | 9 | 3 | 0 |
| G. Literatura académica | `G_literatura_academica.md` | 12 | 9 | 3 | 0 |

**Regla para la presentación:** si una cifra aparece como "corregida" o en "problemas generales" de la verificación, usar la versión del verificador.

## Limitaciones de la corrida

- Varios frentes agotaron el presupuesto compartido de búsquedas web a mitad del trabajo; quedan puntos marcados "POR VERIFICAR" dentro de cada reporte.
- Scholar Gateway dio ACCESS_DENIED y Semantic Scholar respondió 429: el frente G se apoyó en arXiv, búsqueda web y lectura directa. Algunos papers de 2026 se leyeron solo por abstract.
- Muchas cifras de la industria (Ahrefs, Graphite, Seer, SE Ranking, etc.) son "medidas por un proveedor" con interés comercial; varias mediciones de prevalencia usan el mismo detector (Pangram), así que coincidir no equivale a réplica independiente.

## Datos ancla para la narrativa (verificados)

- La frase de los founders es de **Justin Kan**, tuit del 7 nov 2018 ("first-time founders are obsessed with product, second-time founders are obsessed with distribution"). (C)
- "90 % del contenido será sintético para 2026" está **mal atribuida**: Europol → Nina Schick → Victor Riparbelli (CEO de Synthesia), y hablaba de video. (A)
- Tráfico: Thales/Imperva 2026 reporta 53 % automatizado en 2025 (en su red). Cloudflare: 47 % humano y 44 % bots no-IA en HTML (dic 2025). (A)
- Contenido: Pew (ago 2026) ~10 % de las páginas con señales de IA y más de 1/3 de las posteriores a ChatGPT; Graphite (may 2026) ~50 % de los artículos nuevos principalmente IA, en meseta. (A, G)
- Brecha producción/atención: Graphite (oct 2025) 86 % de lo que rankea en Google y 82 % de lo que citan ChatGPT/Perplexity es humano; Deezer: >50 % de subidas IA, 1–3 % de streams. (A)
- Clics: Pew, 8 % de clics con resumen de IA vs 15 % sin él. La caída defendible por AI Overviews es ~40–60 % según estudio. (A, C)
- HubSpot, creador del inbound, perdió ~80 % de tráfico orgánico del blog según estimaciones de terceros (no auditado). (C)

## El hueco que aparece en casi todos los frentes

Nadie mide de forma **independiente, longitudinal y con barras de error** qué parte de lo que **gana la atención** (lo que rankea y lo que citan los motores de IA) es sintético o manipulado, ni une **producción** (Common Crawl) → **ranking** (SERP) → **citación** (LLM) → **posición en el grafo de enlaces**. Lo señalan A, C, D, E y G por separado.

Otros huecos fuertes:
- No existe un detector open source serio de redes de enlaces/PBN sobre el grafo de Common Crawl. (E, B, G)
- El "colapso en tiempo de recuperación" (contenido IA → se cita → contenido que copia la respuesta) no tiene nombre ni medición. (G)
- El GEO coordinado solo está medido en China (GEOHunter, nov 2026); no en Reddit/Medium/Quora en inglés. (G, C)
- Las herramientas de "visibilidad en IA" no reportan la sensibilidad de su puntaje al corpus de prompts ni intervalos de confianza. (D, G)
