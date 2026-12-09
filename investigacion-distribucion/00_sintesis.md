# Distribución del SaaS: síntesis

Fecha: 3 de diciembre de 2026. Sale de los cinco reportes de esta carpeta (`1_competidores_gtm.md`, `2_compradores.md`, `3_canales_y_tacticas.md`, `4_canal_agencias.md`, `5_legal_y_riesgos.md`). Las cifras y sus fuentes están en cada reporte. Aquí van las conclusiones y lo que cambia del plan.

**En una línea:** el plan aguanta, pero con otro ritmo y otros precios. Diciembre sirve para preparar y para contactos cálidos uno a uno. Las ventas se juegan en enero, con una auditoría única a precio de mercado, un estudio causal que se ofrezca en exclusiva y outbound desde un dominio ya calentado.

---

## 1. Cliente prioritario

**Startups de software B2B con financiamiento, en categorías saturadas (CRM, gestión de proyectos, email marketing, automatización), que ya hablan de AEO o GEO en público.** El comprador es quien lleva marketing o SEO: head of growth, SEO lead, o el founder si la empresa es chica.

- **A favor:** fue la primera demanda en los dos casos mejor documentados. Lo dice el CEO de Profound, y los primeros clientes de Peec fueron n8n, Attio y ElevenLabs. El 51 % de los compradores B2B empieza a buscar en un chatbot, y el 69 % terminó con un proveedor distinto del que tenía pensado.
- **Dónde está el comprador:** el dinero sale del presupuesto de SEO, no de uno nuevo. En empresas grandes compra SEO o marketing digital, de gerente a director. El 29 % dice que nadie es dueño de GEO.
- **Las agencias, como canal secundario y en otro formato** (sección 3): agencias chicas enfocadas en SaaS B2B o en PR digital, que compran una auditoría por cliente con su marca. Nada de suscripción.

## 2. Posicionamiento y mensaje

**No somos otro tracker.** Ya hay entre 81 y 134 herramientas, y las agencias tienen 3 o 4 que usan solo como benchmark.

**El mensaje:** *"Dashboards show which sources appear. We test which ones actually move your AI recommendation."*

Ese mensaje responde las tres quejas que más se repiten: "¿qué hago con esto?", "no sé atribuir resultados a acciones" y "¿cómo elige sus fuentes el modelo?". La capa de fuentes y citas es lo mejor valorado del sector; la precisión es lo peor.

**Tres reglas para el mensaje:**
1. **Ir por delante de la objeción más fuerte:** solo medimos Claude por API. Claude genera el 2.66 % de las visitas que mandan los chatbots, y Surfer midió que la API y la app coinciden solo 15–24 %. El reporte lo dice primero, con la razón: es el único motor donde el experimento se puede hacer limpio y publicar. Ver sección 7 sobre Perplexity.
2. **Vender también los resultados nulos:** "quitamos 16 fuentes y tu recomendación no se movió" le da tranquilidad a un CMO.
3. **Describir mediciones, no juzgar marcas.** Se evita "Brand X is fragile". Se dice "Claude's recommendation rate for X fell from 78 % to 21 % when the 2 most-cited domains were blocked (n = 300, fechas, modelo)". La tabla de frases y el aviso modelo están en `5_legal_y_riesgos.md`.

**Lo que la causalidad no contesta:** la duda real del comprador es el ROI, es decir, si la recomendación trae ingresos. Nuestra causalidad va de las fuentes a la recomendación, no de la recomendación al ingreso. Por eso la promesa tiene que ser "dónde invertir tu PR y tu contenido", y la venta repetida es volver a medir después de actuar.

## 3. Qué dicen los datos de los precios

| Producto propuesto | Lo que dice el mercado | Decisión recomendada |
|---|---|---|
| Revisión rápida, 39 USD | HubSpot regala un grader de búsqueda con IA, HubSpot AEO cuesta 50 USD al mes, Otterly 29 y en Fiverr hay gigs de 100 USD. Además, una revisión con pocas corridas contradice nuestro argumento de que hacen falta muchas. | **Quitarla como producto.** La versión rápida se queda como herramienta interna de ventas: un hallazgo gratis en el primer mensaje. |
| Auditoría completa, 399 USD | Cae en la banda de "auditoría productizada": Citant cobra 440, Avante 500 o 1,500, un consultor 1,500–5,000 y la mediana de agencia es 4,300. | **Lanzar a 499 USD** (precio de lanzamiento hasta el 31 de enero; después 690–990). Incluye volver a medir a los 90 días o cuando cambie el modelo. El margen sigue arriba de 80 %. |
| Paquete para agencias, 1,500 USD al mes | Peec les cobra 205–795 USD al mes. Ningún proveedor paga comisiones relevantes. Las agencias revenden monitoreo a 500–1,500 USD por cliente y sus auditorías GEO van de 1,500 a 12,000. | **Cambiar a precio por auditoría con marca blanca: 299 USD cada una, o 5 por 1,250.** La agencia la mete en su propia auditoría con un margen de 4 a 10 veces. |
| Vigilancia mensual | El mercado vende "auditoría que lleva a un retainer". El ARPU de Peec es de ~260–330 USD al mes. | Fuera del lanzamiento. Se ofrece en febrero a quien ya compró, como "re-audit" mensual o trimestral. |

Nadie encontró evidencia directa de disposición a pagar por una auditoría causal: ni encuestas ni proveedores que la vendan. Lo más parecido es SearchPilot, que hace A/B de SEO y GEO solo para empresas grandes. Por eso enero tiene que medir justo eso.

## 4. Canales en orden

| # | Canal | Cuándo | Costo | Esfuerzo | Por qué en este lugar |
|---|---|---|---|---|---|
| 1 | **Contacto directo uno a uno con un hallazgo verificable**, a quienes ya publican sobre AEO/GEO (LinkedIn y correo, solo EE. UU.) | Cálido desde el 17 de diciembre; en frío desde el 4 de enero | 3–9 USD por hallazgo | Alto (manual) | Así consiguió Peec su tracción (~4 % de respuesta, "a thousand or more" mensajes). El formato "I audited your site" es spam conocido: hay que mandar **un** hallazgo con su enlace al método. |
| 2 | **Un estudio causal con marcas conocidas de una categoría saturada, ofrecido en exclusiva** a un newsletter o periodista del tema, con el método completo público | Se ofrece en diciembre y se publica la primera semana de enero | 90–130 USD | Medio | Lo que circuló en este nicho cabía en un titular con marcas famosas, salió en exclusiva (Graphite con Axios) y tenía el método a la vista (SparkToro). Un leaderboard no compite con índices de 100 a 1,000 veces más grandes; el ángulo causal sí. |
| 3 | **Show HN de un explorador de datos del estudio, sin registro** | Segunda semana de enero | 0 | Bajo | Los Show HN de "herramientas de visibilidad en IA" tienen una mediana de 2 puntos. El que funcionó (productrank.ai, 125) era para explorar datos sin registrarse. |
| 4 | **Product Hunt** | Martes 12 de enero | 0 | Medio | Otterly fue n.º 4 del día un 18 de diciembre. En 2026 solo el 4 % de los lanzamientos llega a destacado. Sirve para la lista de espera, no para ventas. |
| 5 | **Prueba con 10 agencias chicas** de SaaS B2B o PR digital (filas 2, 3, 4, 6, 11, 14, 16, 18, 21 y 30 de la tabla de `4_canal_agencias.md`) con el precio por auditoría | Segunda y tercera semana de enero | Tiempo | Medio | Una agencia compra por varios clientes. Pero no hay que contar con programas de partners: a Foundation le tomó 2 años ser partner verificado de Profound. |
| 6 | **Patrocinar un newsletter** (WTS desde £700, Marketing Syrup 700 USD) | Febrero o marzo, solo si enero vende | 700–900 USD | Bajo | Pagar por atención antes de tener prueba de venta es caro. |
| 7 | **Conferencias:** SMX Advanced (17–19 mar 2027) y WTSFest London (19 mar 2027) | Mandar propuesta de charla en enero | 0 | Bajo | Una charla con el experimento da credibilidad; las fechas límite están por confirmar. |
| 8 | **Paper en arXiv** | Enero–febrero, con aval | 0 | Medio | Desde el 21 de enero de 2026, un autor nuevo necesita un paper previo en arXiv o el aval de alguien establecido. Pedir el aval a un profesor del ITAM con historial en arXiv. |
| — | **Chequeo gratuito público** | No | — | — | HubSpot ya lo regala y con pocas corridas contradice el argumento central. Se queda como herramienta interna (canal 1). |
| — | **Reddit** (r/SEO, r/bigseo) | Solo para aportar datos | — | — | Prohíben la autopromoción y la comunidad ya detecta a los vendedores. |

## 5. Plan día por día, del 17 al 31 de diciembre

El 16 se entrega el proyecto y el sitio queda público con el nombre nuevo, aviso de privacidad y términos.

| Día | Qué |
|---|---|
| **Jue 17** | Comprar un dominio aparte para outbound y empezar a calentarlo (2–4 semanas). Contratar un buzón postal virtual (lo pide CAN-SPAM) y armar la lista de bajas. |
| **Vie 18** | Lista de 50 empresas de SaaS B2B en 3 categorías saturadas cuyos responsables de marketing o SEO publican sobre AEO/GEO. Solo datos de empresa y de perfiles públicos de trabajo. |
| **Sáb 19 – dom 20** | Correr auditorías rápidas internas de las 50 (~150–450 USD; o primero 20, ~60–180) y quedarse con las 20 que tengan el hallazgo más claro. |
| **Lun 21** | Escribir el resumen del estudio de CRM: el hallazgo principal, las 3 cifras, las gráficas y el aviso. Elegir 5 newsletters o periodistas del tema (la relevancia para su tema pesa 70 %; los datos propios, 40 %). |
| **Mar 22** | Ofrecer el estudio en exclusiva al primero de la lista, con embargo al 5 de enero. Mandar 10 mensajes cálidos uno a uno (LinkedIn o correo personal, sin envío masivo), cada uno con un hallazgo verificable. |
| **Mié 23** | Otros 10 mensajes cálidos. Contestar respuestas. |
| **Jue 24 – dom 27** | Pausa: solo contestar. La semana de Navidad tiene 78 % menos reuniones de venta. |
| **Lun 28** | Arrancar el segundo estudio (gestión de proyectos o email marketing, ~100 USD). Si el primer newsletter no contestó, ofrecer la exclusiva al segundo. |
| **Mar 29 – mié 30** | Preparar el explorador de datos sin registro para Show HN y los materiales de Product Hunt. Dar seguimiento a los 20 mensajes. |
| **Jue 31** | Revisar números: respuestas, conversaciones, lista de espera, ventas. Ajustar el mensaje para enero. |

## 6. Enero, semana por semana

| Semana | Qué | Meta de la semana |
|---|---|---|
| **1 (4–10 ene)** | Sale el estudio en exclusiva y la página del método. Arranca el correo en frío solo a EE. UU., ~30 por buzón al día, con un hallazgo por correo. Show HN del explorador de datos. | 1 medio o newsletter publica; 5 conversaciones |
| **2 (11–17 ene)** | Product Hunt el martes 12. Oferta a 10 agencias chicas (precio por auditoría). Posts en LinkedIn con los hallazgos de los dos estudios. | 100 personas en la lista de espera; **1.ª venta** |
| **3 (18–24 ene)** | Sale el segundo estudio. Seguimiento a todas las conversaciones. Pedir el aval de arXiv. Mandar propuestas de charla (SMX, WTSFest). | 10 conversaciones acumuladas; **2.ª venta** |
| **4 (25–31 ene)** | Cerrar las conversaciones abiertas. A quien ya compró, ofrecerle volver a medir. Evaluar con los criterios de abajo. | **3 ventas** |

## 7. Métricas y criterios para seguir o parar

**Métricas que adelantan el resultado:**
- Tasa de respuesta: ≥ 4 % en cálido y ≥ 1 % en frío.
- Conversaciones: ≥ 10 en enero.
- Lista de espera: ≥ 100.
- Al menos 1 medio o newsletter publica el estudio.
- Ritmo de gasto: costo por hallazgo y costo por conversación.

**La métrica de verdad:** auditorías pagadas.

**El 31 de enero:**
- **3 o más ventas:** hay negocio. En febrero: vigilancia para quienes ya compraron, más categorías, un patrocinio de newsletter y la versión con OpenAI.
- **1–2 ventas, o 10 o más conversaciones con interés y sin pago:** el problema está en el precio o en el formato. Un mes más probando otro precio, o la versión para agencias.
- **0 ventas y menos de 5 conversaciones:** dejar de vender. El proyecto sigue como portafolio, paper y estudio público.

**Señal de parada anterior:** si la prueba del día 1 muestra que el orden causal de las fuentes es igual al orden por frecuencia, el mensaje del canal 1 se cae y hay que replantear antes del 17.

## 8. Riesgos legales y qué hacer

| Riesgo | ¿Bloquea el 16? | Qué hacer |
|---|---|---|
| **El nombre "Jenga" en cualquier cosa pública** (producto, dominio, repo, paper, nombre de la métrica). Pokonobe tiene la marca viva en juegos y software de juegos; la ley de dilución no exige confusión. | **Sí** | Nombre nuevo antes del 10 de diciembre. Búsqueda rápida de conflictos en USPTO, EUIPO, UKIPO e IMPI (clases 9, 35 y 42), idealmente con un abogado. En los textos, el método se describe en términos genéricos ("source-removal test"). |
| Juntar correos (lista de espera o inicio de sesión) sin aviso de privacidad ni términos | **Sí** | Publicar el aviso de privacidad (LFPDPPP, porque el responsable está en México; GDPR art. 13; CalOPPA) y los términos antes de abrir el formulario. Consentimiento comprobable para la lista de espera. |
| Correo comercial sin dirección postal ni opción de baja (CAN-SPAM, hasta 53,088 USD por correo) | No, pero sí desde el 17 | Buzón postal virtual, enlace de baja y lista de supresión. |
| Correo en frío a la UE o al Reino Unido | No | La primera ola va solo a EE. UU. Nada a Alemania. La UE y el Reino Unido, después de hablar con un abogado. |
| Estudios que nombran marcas | No | Redactar mediciones, no juicios. Publicar método y datos completos, sin escoger solo lo conveniente. Política de correcciones. Que un abogado de medios revise el primer estudio. Opcional: avisar a las marcas antes (decisión de André). |
| Términos de Anthropic | No | Permiten vender, publicar y guardar las salidas. Hay que avisar que las salidas pueden estar equivocadas (D.3) y mostrar las citas cuando se muestre texto de respuestas. La Usage Policy del 12 de noviembre de 2026 prohíbe ofrecer servicios para "manipulate the sources from which search engines or AI systems draw answers". Los reportes nunca recomiendan contenido patrocinado sin divulgar ni nada parecido. |
| **Términos de Perplexity** | No | Restringen mostrar salidas fuera de la aplicación del cliente (2.1), tratan el desempeño de su servicio como confidencial (5.1) y prohíben el uso como "service bureau". **Perplexity queda fuera del repo público y de los estudios publicados.** Para un segundo motor publicable, el candidato es OpenAI, que todavía no revisamos. |
| Licencia CC BY del repo | No | Licenciar solo lo nuestro. Marcar como excluidos los títulos, URLs y fragmentos de terceros. Quitar URLs con datos personales. |
| Vender como persona física | No | Preguntarle a un abogado si conviene constituir una empresa antes de publicar estudios que nombran marcas. |

## 9. Lo que contradice nuestro plan

1. **La revisión de 39 USD y el chequeo gratuito público** no se sostienen: ya existen gratis, y con pocas corridas contradicen el argumento central. Se vuelven herramienta interna de ventas.
2. **El paquete para agencias de 1,500 USD al mes** cuesta de 2 a 7 veces lo que pagan por Peec. Se cambia por un precio por auditoría con marca blanca.
3. **El correo en frío desde el 17 de diciembre** no es realista: un dominio nuevo necesita 2–4 semanas de calentamiento y en Navidad no hay compradores. En diciembre solo contactos cálidos de bajo volumen; el frío empieza el 4 de enero.
4. **El "índice por industria"** pierde contra los índices gratis de Profound (1,500 M de conversaciones), Semrush y Ahrefs. Solo sirve el ángulo causal, y mejor como explorador sin registro.
5. **arXiv en diciembre** no se puede: hace falta un aval.
6. **"Perplexity como salida al problema de solo Claude"** queda limitado por sus términos: sirve para uso interno, no para publicar. El segundo motor publicable sería OpenAI, si su bloqueo de dominios funciona y sus términos lo permiten.
7. **Reddit** no sirve para promover; solo para aportar datos.
8. **La palabra "frágil"** como titular es riesgosa. Se presenta como medición, con el aviso modelo.
9. **La causalidad no contesta la pregunta de ROI**, que es la objeción número 2 del comprador. La promesa es "dónde invertir", y el seguimiento es volver a medir después de actuar.
10. **A favor del plan:** el cliente B2B SaaS, el outbound con algo personalizado, la auditoría como puerta de entrada y el estudio que se comparte tienen evidencia. Publicar en la segunda quincena de diciembre no es peor que otro momento para conseguir atención; lo que falta en esas fechas son compradores.

## 10. Lo que cambia en el producto antes del 16

Hay que agregarlo al documento de diseño:
- Nombre nuevo en todo lo público; "Quitafuentes" solo como nombre interno.
- Páginas de aviso de privacidad y de términos, y consentimiento en la lista de espera.
- Aviso en el reporte y en los estudios: el modelo de `5_legal_y_riesgos.md`, en inglés.
- Mostrar las citas cuando se muestre texto de respuestas de Claude.
- Nada de Perplexity en lo público.
- Precios de la landing: auditoría completa a 499 USD (lanzamiento), sin revisión de 39, y "para agencias: precio por auditoría".
- Un explorador de datos del estudio sin registro, si da tiempo; si no, va en enero.
