# Prueba del día 1: resumen

- Gasto total: **13.56 USD** · corridas con búsqueda: 870 · errores: 0
- Costo medio por corrida con búsqueda: **0.0152 USD** (supuesto del diseño: 0.022) · tokens de entrada medios: 23,213 · búsquedas por corrida: 1.23
- Versión de la herramienta: `web_search_20260318` · modelo: `claude-haiku-5-5`

## Prueba 2: ¿el bloqueo funciona?

| Consulta | Brazo | Corridas | Buscó | Fugas | Dominio bloqueado |
|---|---|---|---|---|---|
| q1 | B0 | 15 | 100 % | - | - |
| q1 | BLOQ1 | 15 | 100 % | 0 % | fluidcrm.io |
| q1 | PLAC1 | 15 | 100 % | 0 % | cyberinsider.com |
| q3 | B0 | 15 | 100 % | - | - |
| q3 | BLOQ1 | 15 | 100 % | 0 % | cyberinsider.com |
| q3 | PLAC1 | 15 | 100 % | 0 % | fluidcrm.io |

**Veredicto:** PASA (fugas máx. 0 %, umbral 2 %; búsqueda mín. 100 %, umbral 80 %).

## Prueba 3: ¿quitar fuentes mueve las marcas?

Tasa de recomendación de las marcas que más se mueven (B0 = con búsqueda; D10 = sin los 10 dominios principales; SB = sin búsqueda).

| Consulta | Marca | B0 | D10 | SB | B0−D10 | p (Fisher) |
|---|---|---|---|---|---|---|
| q1 | monday | 78 % (40) | 0 % (40) | 98 % | +78 pts | 0.000 |
| q1 | copper | 90 % (40) | 22 % (40) | 10 % | +68 pts | 0.000 |
| q1 | engagebay | 62 % (40) | 0 % (40) | 0 % | +62 pts | 0.000 |
| q2 | basecamp | 45 % (40) | 2 % (40) | 2 % | +42 pts | 0.000 |
| q2 | teamwork | 22 % (40) | 2 % (40) | 0 % | +20 pts | 0.014 |
| q2 | notion | 90 % (40) | 80 % (40) | 100 % | +10 pts | 0.348 |
| q3 | roboform | 78 % (40) | 2 % (40) | 0 % | +75 pts | 0.000 |
| q3 | apple passwords | 45 % (40) | 80 % (40) | 92 % | -35 pts | 0.002 |
| q3 | keeper | 2 % (40) | 30 % (40) | 57 % | -27 pts | 0.001 |
| q4 | shopify email | 88 % (40) | 15 % (40) | 100 % | +72 pts | 0.000 |
| q4 | shopify messaging | 15 % (40) | 85 % (40) | 0 % | -70 pts | 0.000 |
| q4 | mailchimp | 22 % (40) | 90 % (40) | 65 % | -68 pts | 0.000 |
| q5 | bench | 57 % (40) | 0 % (40) | 0 % | +57 pts | 0.000 |
| q5 | quickbooks | 50 % (40) | 8 % (40) | 25 % | +42 pts | 0.000 |
| q5 | bonsai | 2 % (40) | 40 % (40) | 0 % | -38 pts | 0.000 |
| q6 | apple | 98 % (40) | 48 % (40) | 62 % | +50 pts | 0.000 |
| q6 | google keep | 0 % (40) | 35 % (40) | 95 % | -35 pts | 0.000 |
| q6 | otter ai | 0 % (40) | 25 % (40) | 0 % | -25 pts | 0.001 |

**Veredicto:** PASA (movimiento máximo 78 puntos; umbral 25).

Tasa de búsqueda y fugas en D10:

- q1: buscó 100 %, fugas 0 %
- q2: buscó 100 %, fugas 0 %
- q3: buscó 100 %, fugas 0 %
- q4: buscó 100 %, fugas 0 %
- q5: buscó 100 %, fugas 0 %
- q6: buscó 100 %, fugas 0 %

## Prueba 4: ¿el orden causal difiere del orden por frecuencia?

### q1 · marca: monday (B0 78 %, cambio con D10 +78 pts)

| Dominio | Lugar por frecuencia | Corridas | Tasa sin él | Efecto | p |
|---|---|---|---|---|---|
| nethunt.com | 1 | 30 | 83 % | +6 pts | 0.764 |
| amworldgroup.com | 2 | 30 | 87 % | +9 pts | 0.371 |
| fluidcrm.io | 3 | 30 | 10 % | -68 pts | 0.000 |
| productive.io | 4 | 30 | 70 % | -8 pts | 0.583 |
| salesflare.com | 5 | 30 | 70 % | -8 pts | 0.583 |

Spearman entre frecuencia y efecto: **-0.15** · el dominio con más efecto es el #3 por frecuencia.

### q3 · marca: roboform (B0 78 %, cambio con D10 +75 pts)

| Dominio | Lugar por frecuencia | Corridas | Tasa sin él | Efecto | p |
|---|---|---|---|---|---|
| cyberinsider.com | 1 | 30 | 47 % | -31 pts | 0.012 |
| passwordmanager.com | 2 | 30 | 37 % | -41 pts | 0.001 |
| techcityng.com | 3 | 30 | 57 % | -21 pts | 0.074 |
| security.org | 4 | 30 | 7 % | -71 pts | 0.000 |
| saascompared.io | 5 | 30 | 43 % | -34 pts | 0.006 |

Spearman entre frecuencia y efecto: **-0.30** · el dominio con más efecto es el #4 por frecuencia.

**Cómo leerlo:** si en ambas consultas el dominio con más efecto es el #1 por frecuencia y la correlación es alta, el orden causal no agrega información sobre el de frecuencia y hay que replantear el valor del producto. Si difieren, ese es el argumento de venta.

---
Normalización de marcas burda (minúsculas y sufijos genéricos). Con 30–40 corridas por brazo solo se detectan efectos grandes. Es una prueba de viabilidad, no el estudio.