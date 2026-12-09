# 5. Legal y riesgos

Frente #5 de la investigación de distribución. Escrito el 3 de diciembre de 2026. Todas las fuentes se consultaron ese día, salvo que se diga otra cosa.

**Esto es investigación, no asesoría legal.** Sirve para saber qué preguntarle a un abogado y qué preparar antes del 16 de diciembre. Donde hace falta un abogado, se dice en el texto y en la lista final.

Las cláusulas de contratos y leyes se citan en su idioma original, entre comillas y sin cambios. La explicación va en español.

---

## Resumen en una tabla

| Tema | Riesgo | ¿Bloquea el lanzamiento del 16-dic? | Qué hacer |
|---|---|---|---|
| Nombre "Jenga" en público (producto, dominio, repo, paper) | **Alto** | **Sí, si sale con ese nombre** | No usar "Jenga" en nada público. Hacer una búsqueda de marcas del nombre nuevo antes del 16 (abogado). |
| Página sin aviso de privacidad ni términos al abrir la lista de espera y el login | Medio | **Sí (es requisito para recolectar correos)** | Publicar aviso de privacidad y términos antes de recolectar el primer correo. |
| Correo en frío a EE. UU. (CAN-SPAM) | Bajo si se cumple | No, pero falta una **dirección postal** para el 17-dic | Conseguir un apartado postal o buzón virtual. Poner enlace de baja y respetar las bajas. |
| Correo en frío a la UE y al Reino Unido | Medio a alto | No | Primera ola solo EE. UU. Nada a Alemania. UE y Reino Unido después de hablar con un abogado. |
| Estudios que nombran marcas como "frágiles" | Medio | No | Redactar como hechos medibles sobre el modelo, no como juicios de la marca. Publicar método y datos. Revisión legal del primer estudio. |
| Términos de Anthropic (publicar resultados, repo público, vender el servicio) | Bajo | No | Permitido, con 3 condiciones: avisar que las salidas pueden fallar, mostrar citas y no difundir información engañosa. |
| Términos de Perplexity (si se usa) | **Medio a alto** | No (solo si se usa) | No publicar salidas ni benchmarks de Perplexity en el repo público sin permiso por escrito. |
| Repo público CC BY 4.0 con URLs y títulos | Bajo a medio | No | Licenciar solo lo propio. Marcar el contenido de terceros como excluido. Quitar URLs con datos personales. |

**Conclusión:** No encontré ninguna regla que impida lanzar el 16 de diciembre de 2026. Para lanzar hay que cumplir tres cosas: (1) que nada público se llame "Jenga", (2) tener aviso de privacidad y términos publicados antes de recolectar correos y (3) tener una dirección postal válida para los correos comerciales que salen desde el 17.

---

## (a) Correo en frío B2B

### Estados Unidos: CAN-SPAM

**Aplica igual a B2B.** La guía de la FTC dice: "The law makes no exception for business-to-business email." ([FTC, CAN-SPAM Act: A Compliance Guide for Business](https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business), agosto de 2023, con nota de edición de enero de 2024).

CAN-SPAM no pide consentimiento previo. Pide cumplir siete reglas ([misma guía FTC](https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business)):

1. No usar encabezados falsos: "Don't use false or misleading header information."
2. No usar asuntos engañosos: "Don't use deceptive subject lines."
3. Decir que es publicidad: "you must disclose clearly and conspicuously that your message is an advertisement." La ley deja libertad en la forma de hacerlo.
4. Poner una dirección postal física válida: "Your message must include your valid physical postal address." Puede ser un apartado registrado con el USPS o un buzón privado de una agencia comercial de correo.
5. Explicar cómo darse de baja, sin cobrar y sin pedir más datos que el correo: "You can't charge a fee, require the recipient to give you any personally identifying information beyond an email address…"
6. Respetar las bajas en 10 días hábiles. El mecanismo de baja debe funcionar al menos 30 días después del envío: "You must honor a recipient's opt-out request within 10 business days."; "Any opt-out mechanism you offer must be able to process opt-out requests for at least 30 days".
7. Vigilar a quien envíe por ti: "you can't contract away your legal responsibility to comply with the law."

**Multa:** la guía habla de "up to $53,088" por correo. Esa es la cifra vigente para la sección 5(m)(1)(A) de la FTC Act, que es la vía de sanción de CAN-SPAM ([16 CFR 1.98, 90 FR 5581, 17 de enero de 2025](https://www.law.cornell.edu/cfr/text/16/1.98)). Según una búsqueda, el memorándum M-26-11 de la OMB (17 de abril de 2026) canceló los ajustes por inflación de 2026, así que la cifra de 2025 seguiría vigente. Es dato de segunda mano: no encontré el aviso de la FTC.

**Correos de login (magic link) y transaccionales:** están casi exentos. Solo no pueden tener información de ruteo falsa: "but is otherwise exempt from most provisions of the CAN-SPAM Act" ([guía FTC](https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business)). Si se mezcla publicidad en el correo de login, se aplica la prueba del "primary purpose" y puede volverse comercial.

**Lo mínimo para un remitente pequeño en EE. UU.:**
- Una dirección postal física en el pie de cada correo comercial. Un buzón virtual o un apartado sirve y evita publicar el domicilio personal. **Esto sí hay que tenerlo antes del 17-dic.**
- Una línea simple de baja ("Reply 'no' or click here to stop"), una lista de supresión y ejecución de bajas en menos de 10 días hábiles (mejor el mismo día).
- Un asunto honesto, sin "Re:" falso. Dominio y remitente reales.
- Una línea que identifique el correo como promoción. Un enunciado claro basta.

### Unión Europea: GDPR + ePrivacy

**Dos capas.** La Directiva ePrivacy decide si se puede mandar el correo. El GDPR regula los datos personales: un correo nombre.apellido@empresa es dato personal.

**ePrivacy deja a cada país las reglas para empresas.** El art. 13(5) aplica el opt-in a "subscribers who are natural persons" y pide a cada Estado proteger "the legitimate interests of subscribers other than natural persons" ([Directiva 2002/58/CE, art. 13, copia en legislation.gov.uk](https://www.legislation.gov.uk/eudr/2002/58/article/13); texto visto en un resultado de búsqueda, no en EUR-Lex). Por eso las reglas cambian de un país a otro:

- **Francia (CNIL), más flexible:** la prospección B2B puede basarse en el interés legítimo "lorsque l'objet de la sollicitation est en rapport avec la profession de la personne démarchée (par exemple, un appel présentant les mérites d'un logiciel au directeur informatique d'une entreprise)". Las personas deben ser informadas y poder oponerse: "pouvoir s'y opposer s'il s'agit de professionnels" ([CNIL, La prospection commerciale par courrier électronique…](https://www.cnil.fr/fr/la-prospection-commerciale-par-courrier-electronique-sms-mms-et-automate-dappel), página con fechas de 2026).
- **Francia, adivinar correos (nombre.apellido@):** la CNIL publicó una ficha el **16 de octubre de 2026**. Adivinar un correo profesional puede basarse en el interés legítimo solo si la persona "pouvait raisonnablement s'attendre" a ello. Recomienda conservar la dirección solo si hay un primer contacto real y excluir de inmediato a quien se oponga ([CNIL, Reconstitution d'adresses électroniques professionnelles](https://www.cnil.fr/fr/reconstitution-adresses-professionnelles-quel-cadre)). Esto afecta a herramientas tipo "email finder".
- **Alemania, la más estricta:** el §7(2) Nr. 2 UWG considera acoso inaceptable toda publicidad "unter Verwendung … elektronischer Post, ohne dass eine vorherige ausdrückliche Einwilligung des Adressaten vorliegt". No distingue entre consumidores y empresas ([§ 7 UWG, gesetze-im-internet.de](https://www.gesetze-im-internet.de/uwg_2004/__7.html)). **En la práctica: no mandar correo en frío a Alemania.**

**GDPR, lo que aplica aunque el país permita B2B:**
- Base legal: el considerando 47 dice que "The processing of personal data for direct marketing purposes may be regarded as carried out for a legitimate interest", pero pide evaluar con cuidado si la persona "can reasonably expect" ese uso ([considerando 47](https://gdpr-info.eu/recitals/no-47/)). Hay que hacer y guardar por escrito una evaluación de interés legítimo (LIA).
- Informar al destinatario en el primer correo. Cuando los datos no los dio la persona, el art. 14 obliga a informar "at the latest at the time of the first communication", incluyendo "from which source the personal data originate" ([art. 14](https://gdpr-info.eu/art-14-gdpr/)). En la práctica: una línea en el primer correo con quién eres, de dónde sacaste el correo y un enlace al aviso de privacidad.
- El derecho de oposición al marketing es absoluto: "the personal data shall no longer be processed for such purposes". Hay que mencionarlo "explicitly … clearly and separately" a más tardar en el primer contacto ([art. 21](https://gdpr-info.eu/art-21-gdpr/)).
- **Alcance territorial y representante:** el GDPR aplica a un responsable fuera de la UE que ofrece servicios a personas en la UE ([art. 3(2)](https://gdpr-info.eu/art-3-gdpr/)). En ese caso hay que nombrar un representante en la UE, salvo que el tratamiento sea "occasional" y de bajo riesgo ([art. 27](https://gdpr-info.eu/art-27-gdpr/)). Un fundador en México que hace prospección sistemática en la UE podría no entrar en la excepción. **Pregunta para abogado.**

### Reino Unido: PECR + UK GDPR

- **Empresas ("corporate subscribers"):** no hace falta consentimiento. Basta con identificarse y dar una dirección válida para darse de baja ([ICO, Business-to-business marketing](https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/business-to-business-marketing/); el ICO bloquea el acceso automático y lo vi en el extracto del buscador. Lo confirma [Harper James, 8 de septiembre de 2023](https://harperjames.co.uk/article/b2b-marketing-and-gdpr-the-basics/): "you can email corporate subscribers without obtaining their consent").
- **Trabajadores independientes y algunas sociedades** cuentan como personas y sí requieren consentimiento ("sole traders and simple partnerships are classed as individuals", [Harper James](https://harperjames.co.uk/article/b2b-marketing-and-gdpr-the-basics/)). Muchas agencias pequeñas de SEO son trabajadores independientes, así que cuidado.
- El UK GDPR sigue aplicando a los correos con nombre de persona, con interés legítimo y derecho de oposición (mismas fuentes).
- **Multas más altas desde el 5 de febrero de 2026:** la Data (Use and Access) Act 2025 subió las multas de PECR a "maximum £17.5 million or 4% of global annual turnover, whichever is higher" ([Lewis Silkin, 9 de febrero de 2026](https://www.lewissilkin.com/insights/2026/02/09/uk-data-reform-becomes-reality-what-this-means-for-you-and-what-you-need-to-do-n-102mh5x)).

### Los términos de los proveedores también tocan el outbound

- Política de uso de Anthropic (vigente desde el 12 de noviembre de 2026): prohíbe "Promote or facilitate the generation or distribution of spam" y "Utilize automation … to engage in spammy behavior" ([Usage Policy](https://www.anthropic.com/legal/aup)). Generar con Claude correos personalizados en volumen bajo y conforme a la ley no es spam, pero un envío masivo que no cumple las reglas sí arriesga la cuenta.
- AUP de Perplexity: prohíbe usar el servicio para "create, compile or distribute … unsolicited advertising or promotional materials" ([AUP vigente, actualizada el 8 de julio de 2025](https://www.perplexity.ai/hub/legal/aup-prior-2025-07-08)). La nueva versión, que entra en vigor el **1 de enero de 2027**, mantiene la prohibición y agrega "store" ([AUP nueva](https://www.perplexity.ai/hub/legal/aup)). **Si la mini-auditoría personalizada del outbound sale de Perplexity y se manda sin que nadie la pidiera, choca con la letra de esta cláusula.** Con Claude no hay una prohibición igual de explícita.

### Evidencia contra nuestras suposiciones (correo en frío)

- La idea de que "el correo en frío B2B es legal en todos lados" es falsa para Alemania, que pide consentimiento previo expreso también entre empresas ([§7 UWG](https://www.gesetze-im-internet.de/uwg_2004/__7.html)).
- La idea de que "si el correo es público o deducible, se puede usar" no es automática en Francia, según la CNIL del 16 de octubre de 2026 ([CNIL](https://www.cnil.fr/fr/reconstitution-adresses-professionnelles-quel-cadre)).
- La idea de que "solo importa CAN-SPAM" falla en cuanto se escribe a europeos: un remitente fuera de la UE puede necesitar un representante ([art. 27](https://gdpr-info.eu/art-27-gdpr/)).

**Recomendación práctica:** del 17 de diciembre al 31 de enero, enviar solo a empresas de EE. UU. (y Canadá solo después de revisar su ley CASL, que este reporte no cubre). Si después se abre Reino Unido o Francia, hacerlo con aviso art. 14 en el primer correo y LIA escrita. Alemania, nunca en frío.

---

## (b) Difamación, descrédito comercial y uso de marcas ajenas en los estudios

### Qué tendría que probar una marca molesta (EE. UU.)

- **Descrédito comercial (trade libel) en California:** según las fuentes de la instrucción CACI 1731, la declaración "must be false". Las opiniones no cuentan ("Published statements of opinion do not constitute trade libel"). La jurisprudencia citada exige "actual malice", es decir, saber que era falso o desdén temerario por la verdad. También exige probar pérdida económica real, porque el daño no se presume ([CACI No. 1731, Justia](https://justia.com/trials-litigation/docs/caci/1700/1731); visto en extractos de búsqueda, no en el PDF oficial). La declaración también tiene que llegar a un tercero, así que **una auditoría privada enviada a la propia marca tiene mucho menos riesgo que un estudio público**. Riesgo intermedio: mandarle a la empresa A un análisis que critica a su competidor B.
- **Una opinión no protege si implica un hecho falso comprobable:** el caso *Milkovich v. Lorain Journal* (1990) rechazó un privilegio aparte para las opiniones. Lo que cuenta es si la frase es "sufficiently factual to be susceptible of being proved true or false" ([497 U.S. 1, Justia](https://supreme.justia.com/cases/federal/us/497/1/)). Decir "en nuestra opinión X es frágil" no salva la frase si el lector entiende un hecho falso.
- **Antecedente favorable, Consumer Reports:** en *Bose v. Consumers Union* (1984) la Corte Suprema mantuvo el estándar de "actual malice" para el descrédito de productos con implicaciones de la Primera Enmienda. Consumer Reports ganó aunque había descrito mal un detalle técnico de las bocinas ([466 U.S. 485, Justia](https://supreme.justia.com/cases/federal/us/466/485/)). Publicar evaluaciones con nombre de marca es una práctica protegida si se hace de buena fe.
- **Antecedente favorable, conclusiones científicas:** en *ONY v. Cornerstone* (2.º Circuito, 26 de junio de 2013), las conclusiones de un estudio sacadas de datos "non-fraudulent", "based on accurate descriptions of the data and methodology", sobre temas con "legitimate ongoing scientific disagreement", no dan base para una demanda por publicidad falsa ([opinión en RCFP](https://www.rcfp.org/wp-content/uploads/imported/20130628_162824_ony_opinion.pdf); citas tomadas del [blog de R. Tushnet, 27 de junio de 2013](https://tushnet.blogspot.com/2013/06/disputed-scientific-conclusions-not.html)). La protección tiene un límite: citar mal o recortar el estudio en material promocional sí puede ser publicidad falsa. Esto apoya la idea de un paper en arXiv con método y datos completos, pero **los anuncios y correos que resumen el estudio son el punto débil**.

### Reino Unido

- Una empresa solo tiene "serious harm" si sufrió o probablemente sufrirá "serious financial loss" ([Defamation Act 2013, s.1(2)](https://www.legislation.gov.uk/ukpga/2013/26/section/1); visto en búsqueda, porque legislation.gov.uk bloquea el acceso automático. Comentario de [CMS](https://cms.law/en/gbr/legal-updates/have-companies-lost-the-ability-to-sue-for-defamation)). Las defensas de la misma ley son verdad (s.2), opinión honesta (s.3) e interés público (s.4). Inglaterra sigue siendo un foro más favorable para el demandante que EE. UU. **Si se publica un estudio que critica a una marca británica, conviene revisión legal.**

### Publicidad comparativa: cuando el estudio habla de competidores (Peec, Profound…)

- Decir que Peec, Profound, Evertune, Otterly, Ahrefs Brand Radar y Graphite son "observacionales" es publicidad comparativa en nuestro propio material. Tiene que ser exacto y estar documentado. La FTC advirtió que exagerar lo que hace un producto de IA puede ser engañoso ("Keep your AI claims in check", febrero de 2023, vía [TechCrunch, 27 de febrero de 2023](https://techcrunch.com/2023/02/27/ftc-warns-tech-keep-your-ai-claims-in-check/)). Afirmaciones como "causal" o "el único que interviene" necesitan evidencia guardada, por ejemplo capturas fechadas de las páginas de producto de cada competidor.

### Los términos de Anthropic también aplican al contenido de los estudios

- La política de uso prohíbe "Create or disseminate deceptive or misleading information about a group, entity, or person" ([Usage Policy, 12 de noviembre de 2026](https://www.anthropic.com/legal/aup)). Un estudio que exagera lo que dicen las salidas de Claude sobre una marca chocaría con el contrato además de con la ley.
- También prohíbe "Plagiarize or submit AI-assisted work without proper permission or attribution" (misma fuente). **Los estudios deben decir que usan salidas de Claude.**

### Evidencia contra la suposición de que nombrar marcas es muy riesgoso

- La industria ya publica rankings de marcas con nombre. Profound publica un índice diario por industria desde junio de 2026 ([Profound Index](https://www.tryprofound.com/profound-index); [comunicado del 29 de junio de 2026](https://www.globenewswire.com/news-release/2026/06/29/3319173/0/en/Profound-Launches-the-Profound-Index-at-Zero-Click-New-York-Creating-the-Definitive-Benchmark-for-AI-Search-Visibility.html)). Semrush publica un "AI Visibility Index" que Search Engine Land resumió como marcas que "están desapareciendo" ([Semrush](https://ai-visibility-index.semrush.com/); [Search Engine Land](https://searchengineland.com/ai-visibility-index-brands-vanishing-from-ai-search-485057)).
- Una búsqueda de cartas de cese o demandas contra rankings de visibilidad en IA no encontró ningún caso. Eso es ausencia de evidencia, no prueba de que no existan.
- Diferencia importante: "frágil" es una palabra más negativa que "baja visibilidad", y nosotros además decimos **qué dominios sostienen** la recomendación. Si un dominio que sostiene a una marca es un listicle pagado o un sitio afiliado, el lector puede entender que la marca manipula. Ese es el punto más delicado.

### Cómo redactar los estudios (práctico)

**Regla:** describir el comportamiento del modelo, que es un hecho verificable con nuestros datos. No juzgar la calidad del producto ni la conducta de la marca.

| Evitar | Usar |
|---|---|
| "Brand X is fragile" | "In our test, Claude's recommendation rate for Brand X fell from 78% to 21% when the 2 most-cited domains were blocked (n=300 runs, 12–14 Dec 2026, model claude-…)." |
| "Brand X's AI visibility is fake / propped up" | "Brand X's recommendation rate was more sensitive to source removal than the category median." |
| "Brand Y is less recommended because it's worse" | "Claude recommended Brand Y in 9% of runs. This measures model output, not product quality." |
| "X depends on paid listicles" | "The domains whose removal most reduced X's rate were A, B and C." (sin calificar a los dominios) |

**Texto sugerido de aviso, en inglés porque los estudios van en inglés:**
> This study measures how one AI model (Claude, via Anthropic's API with web search, on [dates]) answered [N] commercial queries under controlled conditions. "Fragility" is a statistical property of the model's answers in our test, not a statement about any company's products, conduct or marketing practices. Results vary by model, date, prompt wording and search index, and may not reflect what any individual user sees. AI outputs can be wrong; we did not verify factual claims in model answers. Full method, prompts and raw data: [repo link]. Brand names are trademarks of their owners and are used only to identify them; no affiliation or endorsement is implied. To report an error: [email]. We correct errors publicly.

**Proceso mínimo antes de publicar cada estudio:**
1. Publicar método, prompts, fechas, versión del modelo, número de corridas, intervalos de confianza y placebos (la línea de *ONY*: datos y método descritos con exactitud).
2. No elegir solo los resultados convenientes. Si se muestra la marca "más frágil", mostrar toda la tabla.
3. Las frases de los anuncios, posts y correos deben salir literalmente del estudio, sin exagerar (el límite de *ONY*).
4. Canal de corrección y política de correcciones publicada.
5. El primer estudio que nombre marcas: revisión de un abogado de medios o difamación. Sobre todo si incluye marcas del Reino Unido.
6. Opcional: avisar a las marcas antes de publicar y darles derecho de réplica. Es decisión de André, porque esta investigación no contacta a nadie.

### Uso de marcas ajenas (nombres de marcas en estudios)

- **EE. UU., uso nominativo:** se puede usar la marca de otro para referirse a ese otro si (1) el producto no se identifica fácilmente sin la marca, (2) se usa solo lo necesario y (3) no se sugiere patrocinio ni respaldo (*New Kids on the Block v. News America Publishing*, 971 F.2d 302, 308, 9.º Circuito, 1992; [FindLaw](https://caselaw.findlaw.com/us-9th-circuit/1233126.html); [resumen de los tres requisitos](https://www.thefashionlaw.com/new-kids-on-the-block-v-new-america-publishing-inc/)). En la práctica: **nombres en texto sí, logos no**, y ninguna frase tipo "partner" o "trusted by".
- **UE:** el art. 14(1)(c) del Reglamento (UE) 2017/1001 permite usar la marca para identificar o referirse a los productos del titular, siempre que se respeten las prácticas leales en materia industrial y comercial ([EUR-Lex, versión consolidada](https://eur-lex.europa.eu/eli/reg/2017/1001); visto en búsqueda, no en el texto consolidado).
- **Las marcas de Anthropic ("Claude"):** las Trademark Guidelines (vigentes desde el 1 de agosto de 2024) dicen: "You may only use our trademarks as specifically permitted by us and only in materials we approve beforehand" y "You may not use our trademarks in a manner that implies Anthropic's sponsorship or endorsement" ([Anthropic Trademark Guidelines](https://www.anthropic.com/legal/trademark-guidelines)). La sección M.9 de los Commercial Terms enumera los documentos que forman parte del contrato y las Trademark Guidelines no aparecen ([Commercial Terms](https://www.anthropic.com/legal/commercial-terms)). Escribir "we tested Claude" en texto es uso nominativo normal. No usar el logo de Claude ni sellos tipo "Powered by Claude" o "Anthropic partner" sin permiso. Hay otra razón para tener cuidado: las mismas guías prohíben usos que "could diminish or damage the reputation of Anthropic", y un estudio que diga "Claude se manipula fácilmente" podría molestarles. **Pregunta para abogado:** si esas guías obligan a un usuario de la API que solo menciona el nombre en texto.

---

## (c) Qué dicen los términos de Anthropic y Perplexity

### Anthropic: documentos y fechas

| Documento | Vigencia | Enlace |
|---|---|---|
| Commercial Terms of Service | 17 de junio de 2025 | https://www.anthropic.com/legal/commercial-terms |
| Usage Policy (AUP) | 12 de noviembre de 2026 | https://www.anthropic.com/legal/aup |
| Service Specific Terms | 31 de agosto de 2026 | https://www.anthropic.com/legal/service-specific-terms |
| Documentación del web search tool | sin fecha visible | https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool |
| Trademark Guidelines | 1 de agosto de 2024 | https://www.anthropic.com/legal/trademark-guidelines |

**1. Vender un servicio construido sobre la API: permitido.**
- A.1: "Subject to these Terms, Anthropic gives Customer permission to use the Services, including to power products and services Customer makes available to its own customers and end users ("Users")."
- Límites, D.4: "Customer may not and must not attempt to (a) access the Services to build a competing product or service, including to train competing AI models or resell the Services except as expressly approved by Anthropic; (b) reverse engineer or duplicate the Services; or (c) support any third party's attempt at any of the conduct restricted in this sentence." Un auditor de recomendaciones no compite con un modelo de lenguaje ni revende acceso a Claude. Lo que se vende es un reporte.
- AUP: prohíbe "Resell, proxy, or otherwise provide access to Claude through unauthorized means…". El chequeo gratis no debe convertirse en un chat abierto con Claude para cualquiera.
- México está en la lista de países soportados ([Supported countries](https://www.anthropic.com/supported-countries)).

**2. Publicar salidas y resultados de benchmarks: no hay prohibición.**
- **Los Commercial Terms no tienen ninguna cláusula sobre benchmarks ni sobre publicar resultados** (revisé el texto completo del 17 de junio de 2025).
- B: "Customer … (b) owns its Outputs" y "Anthropic hereby assigns to Customer its right, title and interest (if any) in and to Outputs."
- **Obligación concreta, D.3:** "Customer acknowledges, and must notify its Users, that factual assertions in Outputs should not be relied upon without independently checking their accuracy, as they may be false, incomplete, misleading or not reflective of recent events or information." → **El aviso de los reportes y estudios debe incluir esa advertencia** (el texto sugerido arriba ya la tiene).
- **Obligación concreta del web search tool:** "When displaying API outputs directly to end users, citations must be included to the original source. If you are making modifications to API outputs, including by reprocessing or combining them with your own material before displaying them to end users, display citations as appropriate based on consultation with your legal team." ([docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool)). Si un reporte o el repo muestra respuestas textuales de Claude, deben ir con sus URLs citadas.
- AUP, aplicado al contenido publicado: "deceptive or misleading information about a group, entity, or person" y el requisito de atribución que vimos en la sección (b).
- **Cláusula que toca el negocio GEO (AUP del 12 de noviembre de 2026):** "Manipulate the sources from which search engines or AI systems draw answers by seeding them with content that misrepresents its origin, authorship, or independence (e.g., networks of sites posing as unaffiliated sources corroborating the same claims)". Bajo el mismo título también se prohíbe "Market, sell, or solicit funding for any of the above as a product or service". El producto no hace eso, pero **le dice al cliente qué dominios mueven la recomendación**. Si las recomendaciones del reporte o del paquete de agencia sugieren sembrar contenido sin revelar quién lo patrocina, el servicio caería en esta cláusula. Hay que escribir en los términos del servicio y en los reportes que no se recomienda ni se tolera contenido patrocinado sin divulgar. Esto encaja con la regla de la FTC contra reseñas y testimonios falsos ([16 CFR Part 465, publicada el 22 de agosto de 2024](https://www.federalregister.gov/documents/2024/08/22/2024-18519/trade-regulation-rule-on-the-use-of-consumer-reviews-and-testimonials)). No pude confirmar si esta cláusula es nueva en la versión de noviembre: el archivo de Wayback devolvió error 429.
- **Ingeniería inversa:** D.4(b) prohíbe "reverse engineer or duplicate the Services". Medir cómo cambian las respuestas al bloquear dominios es una evaluación de comportamiento con una función documentada (`blocked_domains`), no un intento de extraer código o pesos. Lo veo como riesgo bajo, pero es interpretación mía.

**3. Guardar y redistribuir salidas y resultados de búsqueda en un repo público con CC BY 4.0.**
- **Guardar:** los Commercial Terms no limitan cuánto tiempo se guardan las salidas. E.1 dice "Customer Content is Customer's Confidential Information", o sea que son información confidencial **del cliente** y el cliente puede publicarla.
- **Licenciar las salidas propias:** se puede, porque son nuestras (cláusula B). Matiz: la Oficina de Copyright de EE. UU. sostiene que el material generado solo por IA no tiene protección de copyright ([Copyright and AI, Part 2, 29 de enero de 2025](https://www.copyright.gov/newsnet/2025/1060.html), según resúmenes). La licencia CC BY 4.0 cubre sobre todo la selección, los datos, el código y el texto humano. Para lo demás funciona en la práctica como dominio público.
- **Contenido de terceros (títulos, fragmentos `cited_text`, URLs):** Anthropic solo cede "its right, title and interest (if any)". No puede ceder derechos de los autores de las páginas. Creative Commons pide "Prominently mark or indicate in a notice any rights held by third parties" y advierte que la licencia "may not be revoked" ([CC, Considerations for licensors](https://wiki.creativecommons.org/Considerations_for_licensors_and_licensees), última edición 20 de noviembre de 2013). En EE. UU., los títulos y frases cortas no tienen copyright: "Words and short phrases such as names, titles, and slogans" ([37 CFR 202.1(a)](https://www.law.cornell.edu/cfr/text/37/202.1)). Las URLs son datos. Los fragmentos de texto son citas cortas y tienen poco riesgo, pero conviene no publicarlos completos. **Recomendación:** que el repo diga "Data and code: CC BY 4.0. Third-party page titles, URLs and quoted snippets are not covered by this license and remain the property of their owners."
- **Datos personales en el repo:** algunas URLs citadas pueden ser perfiles de LinkedIn, páginas de autor o reseñas con nombre. Publicarlas en un repo abierto es tratar datos personales bajo el GDPR. Antes de publicar, quitar o anonimizar las URLs de perfiles personales.

### Perplexity: documentos y fechas

| Documento | Fecha | Enlace |
|---|---|---|
| Perplexity API Terms of Service (Sonar y Agentic Research) | actualizados el 23 de enero de 2026 | https://www.perplexity.ai/hub/legal/perplexity-api-terms-of-service |
| API Terms – Search Service (addendum de `/search`) | actualizado el 22 de septiembre de 2025 | https://www.perplexity.ai/hub/legal/perplexity-api-terms-of-service-search |
| AUP vigente | actualizada el 8 de julio de 2025 | https://www.perplexity.ai/hub/legal/aup-prior-2025-07-08 |
| AUP nueva | **vigente desde el 1 de enero de 2027** | https://www.perplexity.ai/hub/legal/aup |

**Lo relevante, citado:**
- **Propiedad, 2.3.1:** "Customer (i) retains all ownership rights in Input and (ii) owns all Output." Y 2.3.3: Perplexity no entrena con el contenido del cliente.
- **Uso permitido, 2.1(ii):** "use the Services and the API Keys solely to submit Input … receive Output … and display such Output, in each case, **solely within the Customer Applications** in accordance with the API Documentation". → **Publicar salidas de Perplexity en un repo público de GitHub o en un paper es mostrarlas fuera de la "Customer Application".** Esta cláusula es la que más pesa contra el repo público.
- **Información de desempeño como confidencial, 5.1:** "any information regarding potential or actual modifications or updates to the Services or API Platform (including features, functionality and performance thereof) constitute Confidential Information of Perplexity". → **Publicar benchmarks del desempeño de Perplexity podría verse como revelar información confidencial suya.** Se puede argumentar que los resultados medidos por nosotros no son información "provided or made available by" Perplexity, pero es zona gris. **Pregunta para abogado.**
- **Suspensión, 2.5:** Perplexity puede cortar la llave si la aplicación es "competitive with Perplexity, or likely to damage Perplexity's reputation or otherwise bring Perplexity into dispute". Un estudio que diga "las recomendaciones de Perplexity dependen de 2 dominios" podría activar esta cláusula. Es un riesgo de negocio, no de demanda.
- **AUP vigente:** prohíbe "Copy, distribute, rent, lease, lend, license, transfer or make derivative works of the Services or any related materials or use any of the foregoing on a service bureau or similar basis". También prohíbe "Create or make available any products or services competitive with, similar to, or that would otherwise be a substitute for the Services … except with Perplexity's express prior written permission". Y prohíbe distribuir "defamatory content" y "unsolicited advertising or promotional materials". La palabra "service bureau" se podría leer contra un servicio que corre consultas por cuenta de clientes y vende el resultado. **Ambiguo.**
- **AUP nueva (1 de enero de 2027):** agrega "sell" a esa lista. También prohíbe "Decompile, distill, jailbreak, subject to prompt injection or other adversarial attacks, reverse engineer … or otherwise attempt to discover the source code, model weights or other algorithmic parameters of the Services". Medir sensibilidad a fuentes no es eso a primera vista, pero el lenguaje es amplio.
- **API `/search` (si se usa):** "Customer does not own, and Perplexity shall not grant it ownership of, the Search API's Output". Además, "Perplexity may retain, copy, distribute and otherwise use Search Data". Y "Customer shall not submit Personal Data … to the Search Services". → **No se pueden licenciar con CC BY resultados de `/search` de Perplexity**, porque no son nuestros.
- **Indemnización, 9.1:** el cliente indemniza a Perplexity por reclamos de terceros relacionados con el "Customer Content" o la "Customer Application". Si una marca demanda por un estudio hecho con Perplexity, el costo es nuestro.

**Conclusión para Perplexity:** se puede vender un servicio que use Sonar y muestre los resultados dentro de nuestra aplicación. **No** conviene meter salidas crudas de Perplexity en el repo público CC BY ni publicar benchmarks de Perplexity sin un permiso por escrito (el contacto legal que dan sus términos es api@perplexity.ai). Pedir ese permiso es decisión de André, porque esta investigación no contacta a nadie. Con Anthropic el camino es mucho más limpio.

---

## (d) Privacidad de la lista de espera y del login por magic link

### Qué leyes aplican

| Ley | ¿Aplica? | Por qué |
|---|---|---|
| **Ley mexicana (LFPDPPP, publicada en el DOF el 20 de marzo de 2025, última reforma el 14 de noviembre de 2025)** | **Sí** | El responsable vive en México ([Cámara de Diputados](https://www.diputados.gob.mx/LeyesBiblio/ref/lfpdppp.htm)). La autoridad ahora es la "Secretaría Anticorrupción y Buen Gobierno" (art. 2, fr. XV del texto vigente). |
| GDPR / UK GDPR | Sí, para usuarios de la UE o el Reino Unido | Ofrecer servicios a personas en la UE ([art. 3(2)](https://gdpr-info.eu/art-3-gdpr/)). |
| CCPA/CPRA (California) | **Muy probablemente no** | Solo aplica a quien supera, entre otros umbrales, US$26,625,000 de ingresos anuales (vigente desde el 1 de enero de 2025) ([CPPA](https://www.cppa.ca.gov/regulations/cpi_adjustment.html)). Los otros umbrales (100,000 consumidores o 50% del ingreso por vender datos) también están lejos. |
| CalOPPA (California) | **Sí** | Cualquier sitio comercial que recolecte datos personales de residentes de California debe publicar un aviso de privacidad, sin umbral de tamaño ([Bus. & Prof. Code §22575, Justia](https://law.justia.com/codes/california/code-bpc/division-8/chapter-22/section-22575/); visto en búsqueda, el sitio bloqueó la lectura). |
| CAN-SPAM | Solo para correos comerciales | Los correos de login son transaccionales ([FTC](https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business)). El correo "ya lanzamos" a la lista de espera es comercial. |

### Bases legales (GDPR)
- **Login por magic link:** es necesario para prestar el servicio, art. 6(1)(b). No requiere consentimiento.
- **Lista de espera y correos de lanzamiento o novedades:** pedir consentimiento con una casilla sin marcar. El art. 7(1) obliga a poder demostrar ese consentimiento: "the controller shall be able to demonstrate that the data subject has consented". Retirarlo debe ser "as easy to withdraw as to give consent" ([art. 7](https://gdpr-info.eu/art-7-gdpr/)). Guardar la fecha, la hora y el texto que aceptó cada persona. El doble opt-in es buena práctica, sobre todo para Alemania.

### Qué debe decir el aviso de privacidad (lista combinada)

Se tomó lo que piden el GDPR art. 13 ([art. 13](https://gdpr-info.eu/art-13-gdpr/)), la LFPDPPP art. 15 (texto vigente de la Cámara de Diputados, consultado en .doc) y CalOPPA:

1. Quién es el responsable y cómo contactarlo (nombre y domicilio; la LFPDPPP pide "identidad y domicilio del responsable").
2. Qué datos se recolectan: correo, dominio o marca que se audita, datos de pago si los hay, IP y registros técnicos.
3. Para qué se usan y con qué base legal. La LFPDPPP pide distinguir las finalidades que requieren consentimiento.
4. A quién se comparten: proveedor de correo, hosting, pagos, Anthropic como procesador de los prompts (que no deben llevar datos personales) y Perplexity si se usa.
5. Transferencias internacionales y la garantía que se usa. Hoy el EU-US Data Privacy Framework sigue vigente: el Tribunal General lo confirmó el 3 de septiembre de 2025 (T-553/23), pero hay una apelación pendiente (C-703/25 P) ([IAPP](https://iapp.org/news/a/european-general-court-dismisses-latombe-challenge-upholds-eu-us-data-privacy-framework); [EUR-Lex OJ C/2025/6610](https://eur-lex.europa.eu/eli/C/2025/6610/oj)). Conviene que los proveedores también tengan cláusulas contractuales tipo (SCC) como respaldo.
6. Cuánto tiempo se guardan los datos.
7. Derechos y cómo ejercerlos: acceso, rectificación, borrado, oposición y portabilidad (GDPR); derechos ARCO (LFPDPPP, art. 15 fr. V).
8. Cómo retirar el consentimiento y darse de baja.
9. Derecho a quejarse ante la autoridad.
10. Cómo se avisará de cambios al aviso (LFPDPPP, art. 15 fr. VI; CalOPPA también lo pide).
11. Si terceros recolectan datos de navegación (analítica, píxeles). CalOPPA pide decirlo.

**Formato mexicano:** si los datos se obtienen por medios electrónicos, hay que mostrar un **aviso simplificado** en el momento de recolectarlos (fracciones I a IV del art. 15) con enlace al aviso completo (LFPDPPP, art. 16 fr. II). En la práctica: una línea bajo el campo de correo con quién es el responsable, para qué se usa el correo y un enlace al aviso completo.

### Otras obligaciones básicas
- **Contrato con cada procesador** (correo, base de datos, hosting) que cumpla el art. 28 GDPR ([art. 28](https://gdpr-info.eu/art-28-gdpr/)). Los proveedores grandes lo ofrecen como DPA en línea. Hay que aceptarlo y guardar una copia.
- **Brechas de seguridad:** avisar a la autoridad "not later than 72 hours" (GDPR, [art. 33](https://gdpr-info.eu/art-33-gdpr/)). La LFPDPPP pide informar a los titulares "de forma inmediata" cuando la brecha afecte sus derechos de forma significativa (art. 19).
- **Cookies:** la cookie de sesión del magic link es estrictamente necesaria. La analítica que no sea esencial necesita consentimiento en la UE. Lo más simple es usar analítica sin cookies.
- **Representante en la UE (art. 27):** ver la sección (a). Para una lista de espera con pocos europeos, la excepción de tratamiento "occasional" podría aplicar, pero **lo tiene que confirmar un abogado.**

---

## (e) Riesgo de marca con "Jenga"

### Hechos (registro oficial de la USPTO, TSDR, consultado el 3 de diciembre de 2026)
- **JENGA, registro 1,377,444**, clase 28 ("EQUIPMENT SOLD AS A UNIT FOR PLAYING A PARLOR GAME"), registrado el 7 de enero de 1986. Estado: "LIVE/REGISTRATION/Issued and Active", **renovado el 11 de junio de 2026**. Titular: Pokonobe Associates ([TSDR rn1377444](https://tsdr.uspto.gov/statusview/rn1377444)).
- **JENGA, registro 5,346,487**, clases 9 y 28: "downloadable internet software applications for gaming…", "Interactive game programs" y máquinas de juego. Registrado el 28 de noviembre de 2017. Declaración de las secciones 8 y 15 aceptada el 3 de junio de 2024, lo que lo hace incontestable para lo reclamado. Titular: Pokonobe Associates, Santa Monica, CA ([TSDR sn85971201](https://tsdr.uspto.gov/statusview/sn85971201)).
- jenga.com es el sitio oficial del juego (consultado el 3 de diciembre de 2026). El dominio fue creado el 29 de agosto de 1995 según whois.
- **Antecedente:** en 2019 la empresa de Singapur JENGA BCG PTE. LTD. intentó registrar en EE. UU. "JENGA" estilizado para servicios de negocios y publicidad, con la exclusión expresa "excluding goods and services pertaining to games and entertainment". Recibió un rechazo no final el 7 de junio de 2019 y la solicitud murió el 13 de febrero de 2020 ([TSDR sn79258816](https://tsdr.uspto.gov/statusview/sn79258816)). No abrí la acción de la oficina, así que no sé el motivo del rechazo.
- **Evidencia en contra (coexistencia):** Finserve, del grupo Equity de Kenia, opera "Jenga API" y "Jenga Payment Gateway" desde 2018 ([Techweez, 20 de agosto de 2018](https://techweez.com/2018/08/20/finserve-jenga-payments-gateway-api/)). "Jenga" significa "construir" en suajili, así que tiene usos legítimos fuera de los juegos. Pero ellos tienen ese motivo lingüístico local y nosotros no.

### Por qué el riesgo es alto en nuestro caso
- **Dilución:** en EE. UU., el titular de una marca famosa puede pedir que se prohíba un uso que diluya su marca "regardless of the presence or absence of actual or likely confusion, of competition, or of actual economic injury". Uno de los factores es "Whether the user of the mark or trade name intended to create an association with the famous mark" ([15 U.S.C. §1125(c)](https://www.law.cornell.edu/uscode/text/15/1125)). **Nuestro producto usa a propósito la metáfora del juego** (quitar bloques hasta que la torre cae). Eso es intención de asociar, y es justo lo que pesa en contra. Que estemos en otra categoría (analítica de marketing contra juegos) protege poco frente a la dilución.
- **Dominios:** cualquier dominio con "jenga" se expone a un UDRP. Basta probar que (i) el dominio es "identical or confusingly similar" a la marca, (ii) no hay "rights or legitimate interests" y (iii) fue "registered and is being used in bad faith" ([UDRP, ICANN](https://www.icann.org/resources/pages/policy-2012-02-25-en)). En EE. UU. también existe la acción por ciberocupación, que exige "bad faith intent to profit" (§1125(d)).
- **Indemnización de Anthropic:** no cubre reclamos de marca por el uso de salidas. Excluye expresamente "(f) an alleged violation of trademark based on use of an Output in trade or commerce" ([Commercial Terms K.3](https://www.anthropic.com/legal/commercial-terms)). No es exactamente nuestro caso, pero confirma que el riesgo de marca es nuestro.

### Recomendación
1. **No usar "Jenga" en nada público:** nombre del producto, dominio, redes, repo de GitHub, título del paper, nombre de la métrica ("Jenga score"). Es la única cosa de este reporte que **sí bloquea** lanzar el 16 con ese nombre.
2. En los textos, describir el método con términos genéricos ("source-removal test", "dose-response to source blocking"). Si se menciona el juego como metáfora, que sea una vez, con ® y sin hacerlo parte de la marca.
3. Para el nombre nuevo, antes del 16: búsqueda en USPTO (TSDR o Trademark Search), EUIPO/TMview, UKIPO e IMPI (México), sobre todo en las clases 9, 35 y 42. Revisar también dominios y redes. **Un abogado de marcas debe hacer al menos una búsqueda rápida de conflictos**, porque el plazo es corto.

---

## Lo que podría bloquear el 16 de diciembre de 2026

1. **Salir con el nombre "Jenga"** en producto, dominio, repo o paper. → Cambiar el nombre antes del 16.
2. **Recolectar correos (lista de espera o login) sin aviso de privacidad ni términos publicados.** Lo exigen CalOPPA, GDPR art. 13 y LFPDPPP art. 16. → Publicar el aviso completo y el simplificado, más los términos, antes de abrir el formulario.
3. **Mandar correos comerciales desde el 17 sin dirección postal ni mecanismo de baja** (CAN-SPAM). → Conseguir un buzón virtual o apartado y una lista de supresión.
4. Riesgo condicional: **publicar salidas o benchmarks de Perplexity en el repo público** sin permiso (cláusulas 2.1 y 5.1). → Dejar Perplexity fuera del repo y de los estudios públicos.

No encontré nada en los términos de Anthropic que impida lanzar, publicar estudios con salidas de Claude, guardar las salidas en un repo público o vender el servicio.

## Dónde se necesita un abogado

1. **Marcas:** búsqueda de conflictos del nombre nuevo (EE. UU., UE, Reino Unido, México) y opinión sobre seguir usando la metáfora del juego.
2. **Difamación y medios:** revisión del primer estudio público que nombre marcas, sobre todo si incluye marcas del Reino Unido o frases tipo "frágil".
3. **Privacidad:** revisión del aviso de privacidad (LFPDPPP + GDPR + CalOPPA). Decidir si hace falta representante en la UE o el Reino Unido (art. 27) y si conviene hacer outbound a Europa.
4. **Perplexity:** cómo leer 2.1 ("solely within the Customer Applications"), 5.1 (desempeño como información confidencial) y "service bureau" en la AUP, si Perplexity entra al producto.
5. **Estructura:** quién vende y quién responde. Hoy el vendedor sería una persona física en México: ¿conviene constituir una entidad antes de publicar estudios que nombran marcas? Es una pregunta, no una afirmación de este reporte.
6. Las Trademark Guidelines de Anthropic: si obligan a quien solo menciona "Claude" en texto.

## Evidencia contra nuestras suposiciones (resumen)

- **"Nombrar marcas es muy peligroso":** la evidencia apunta a lo contrario. Profound y Semrush ya publican rankings con nombres y no encontré demandas. La ley de EE. UU. protege las evaluaciones hechas de buena fe y con método (*Bose*, *ONY*). El riesgo real está en la palabra "frágil", en lo que implica sobre los dominios que sostienen a una marca y en los resúmenes promocionales.
- **"Los términos de los proveedores son el gran riesgo":** con Anthropic no. No hay cláusula de benchmarks, las salidas son nuestras y el uso comercial está permitido. Con Perplexity sí: sus términos son bastante más restrictivos que los de Anthropic.
- **"El correo en frío B2B es legal si cumples CAN-SPAM":** solo en EE. UU. Alemania pide consentimiento, Francia pide informar y permitir oposición, y el GDPR exige aviso art. 14 en el primer correo.
- **"Una auditoría personalizada mandada en frío es inofensiva":** si la genera Perplexity, su AUP prohíbe distribuir "unsolicited advertising or promotional materials". Si se manda a un competidor de la marca analizada, cuenta como publicación ante un tercero.
- **"El repo CC BY 4.0 lo licencia todo":** solo licencia lo propio. Los títulos, fragmentos y resultados de `/search` de Perplexity no son nuestros, y las salidas puras de IA probablemente no tienen copyright en EE. UU.

---

## Verificación

**Confirmado en fuente primaria, con texto leído completo o en la sección relevante, el 3 de diciembre de 2026:**
- Anthropic Commercial Terms (vigentes desde el 17 de junio de 2025): A.1, B, D.3, D.4, E.1, K.2, K.3(f), L.2, M.3 y M.9. Texto completo descargado. Confirmé que no hay cláusula de benchmarks.
- Anthropic Usage Policy (vigente desde el 12 de noviembre de 2026): cláusulas de desinformación, campañas engañosas (incluida "Manipulate the sources…"), spam, plagio y atribución, reventa y proxy, y entrenamiento con salidas.
- Anthropic Service Specific Terms (vigentes desde el 31 de agosto de 2026): no tienen nada específico sobre web search.
- Documentación del web search tool: requisito de mostrar citas.
- Anthropic Trademark Guidelines (vigentes desde el 1 de agosto de 2024). Lista de países soportados (incluye México).
- Perplexity API Terms (23 de enero de 2026), Search Addendum (22 de septiembre de 2025), AUP vigente (8 de julio de 2025) y AUP nueva (vigente desde el 1 de enero de 2027): texto completo descargado.
- Guía CAN-SPAM de la FTC (requisitos, B2B sin excepción, transaccionales casi exentos, multa citada). 16 CFR 1.98 ($53,088, 90 FR 5581).
- GDPR: considerando 47 y arts. 3, 7, 13, 14, 21, 27, 28 y 33 (gdpr-info.eu).
- CNIL: prospección B2B y ficha del 16 de octubre de 2026 sobre adivinar correos profesionales.
- §7 UWG (Alemania), texto oficial.
- LFPDPPP 2025: arts. 2 (fr. XV), 14 a 17 y 19, texto vigente de la Cámara de Diputados (archivo .doc, guardado el 2 de diciembre de 2025).
- Umbral de la CCPA ($26,625,000) en la página de la CPPA.
- USPTO TSDR: JENGA 1,377,444, 5,346,487 y la solicitud muerta 79,258,816. jenga.com es el sitio oficial.
- 15 U.S.C. §1125(c) y (d) (Cornell LII). UDRP 4(a) y 4(c) (ICANN). 37 CFR 202.1(a) (Cornell LII). Creative Commons, "Considerations for licensors".

**De segunda mano (resultados de búsqueda, resúmenes de despachos o blogs; el sitio primario bloqueó el acceso o no lo abrí):**
- Guía del ICO sobre B2B y PECR: el ICO devolvió 403. Uso el extracto del buscador y Harper James (septiembre de 2023).
- Que las multas de PECR subieron a £17.5M o 4% desde el 5 de febrero de 2026: Lewis Silkin y Clifford Chance vía búsqueda. No leí el reglamento de entrada en vigor.
- Texto del art. 13(5) de la Directiva ePrivacy: extracto de legislation.gov.uk en el buscador.
- Defamation Act 2013 s.1(2) a s.4: legislation.gov.uk bloqueó el acceso. Uso el extracto del buscador y el comentario de CMS.
- CACI 1731 (trade libel): extractos de búsqueda, no el PDF oficial del Judicial Council.
- *ONY v. Cornerstone*: citas tomadas del blog de R. Tushnet. No pude extraer el texto del PDF oficial.
- *Milkovich*, *Bose* y *New Kids*: holdings vía resúmenes y extractos de búsqueda. Son casos muy citados y estables.
- Art. 14(1)(c) EUTMR: no leí el texto consolidado en EUR-Lex.
- CalOPPA §22575: Justia bloqueó el acceso. Uso resúmenes.
- Latombe (T-553/23) y la apelación C-703/25 P: IAPP y EUR-Lex vía búsqueda.
- Cancelación de los ajustes de multas de 2026 (OMB M-26-11): un solo resultado de búsqueda, de otra agencia.
- FTC "Keep your AI claims in check": vía TechCrunch.
- Profound Index, Semrush AI Visibility Index y el artículo de Search Engine Land: vía búsqueda. No revisé sus avisos legales.
- "Jenga API" de Finserve: medios kenianos de 2018 vía búsqueda.
- Informe de la Oficina de Copyright de EE. UU. sobre copyrightability (29 de enero de 2025): resúmenes.

**No verificado o abierto:**
- Si la cláusula "Manipulate the sources…" de la AUP de Anthropic es nueva en la versión del 12 de noviembre de 2026 (Wayback devolvió error 429).
- Motivo del rechazo de 2019 a "JENGA" de Jenga BCG (no abrí la acción de la oficina).
- Registros de JENGA en la EUIPO, la UKIPO y el IMPI (la búsqueda no los encontró, pero no consulté las bases oficiales).
- Si existen demandas o cartas de cese contra rankings de visibilidad en IA (la búsqueda no encontró nada, lo que no prueba que no existan).
- Reglas de Canadá (CASL), España (LSSI) y otros países de la UE: no se investigaron.
