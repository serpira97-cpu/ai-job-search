# Preparación entrevista - SCC España, AI Business Consultant & Sales Specialist

- **Fecha:** 27/10/2026 (hora y entrevistador por confirmar)
- **Quién publicó la oferta:** Daniel Allende González, Técnico de RRHH. Si es él, es una primera entrevista de RRHH (motivación, trayectoria, salario, inglés). Si es el Head of AI, pesarán más el descubrimiento, el ROI, la comparativa técnica y la venta.
- **Contexto que falta:** no hay fila en `job_search_tracker.csv` ni copia del CV enviado. Todo sale de `01-candidate-profile.md`. Si enviaste un CV adaptado, repásalo antes: nada en la entrevista que no esté en el papel.

## Qué buscan, en una frase
Un consultor que lidere talleres con directivos para encontrar casos de uso de IA, monte el business case y el ROI, compare tecnologías (Azure OpenAI frente a AWS Bedrock, etc.) y además venda: lleve el ciclo comercial con los Account Managers hasta el cierre. Reporta al Head of AI. Madrid híbrido, viajes por España, fijo + variable por ventas de IA.

## Presentación (1 minuto)
**ES:** Soy ingeniero industrial y llevo cuatro años en Amazon gestionando proveedores de Cocina y Electrodomésticos, una cartera de más de 150 millones de euros al año. Mi trabajo es negociar con esos proveedores: acuerdos comerciales, análisis de su cuenta de resultados y lanzamientos, como una categoría que llevamos a 13,5 millones (+283%). Durante el último año además he sido el responsable de IA de mi categoría. He hecho lo que describe vuestra oferta, pero para clientes internos: sentarme con cada equipo para ver dónde pierde tiempo, diseñar la solución, construirla y llevarla al uso diario. Así salieron 9 agentes de IA para unas 90 personas, que reducen el trabajo manual hasta un 90%, y medí el retorno con datos reales en lugar de encuestas. Ahora quiero hacer esto para clientes externos y con objetivo comercial propio, que es justo este puesto.

**EN:** I'm an industrial engineer, and for four years at Amazon I've managed the vendors behind Kitchen and Appliances, a portfolio of over EUR 150M a year: negotiating commercial deals, analysing vendor P&L and running launches, like a category we scaled to EUR 13.5M (+283%). For the past year I've also been the AI lead for my category. I've done what your posting describes, but for internal clients: sitting with each team to find where time is lost, designing the solution, building it and getting it into daily use. That produced 9 AI agents for about 90 people, cutting manual work by up to 90%, and I measured the return with real usage data instead of surveys. Now I want to do this for external clients, with my own commercial target. That is exactly this role.

## La oferta frente a tu experiencia
| Piden | Lo que puedes contar | Encaje |
|---|---|---|
| Talleres de descubrimiento con directivos | Agente SSCM: entrevistas a 7 supply chain managers para definir sus 9 skills; detectar casos de uso con cada equipo | Medio: clientes internos, no C-level externo |
| Business case y ROI | Telemetría que corrigió un ahorro sobreestimado 3 veces; análisis de P&L de proveedores; modelos financieros en BESS para decisiones de más de 10 M€ | Fuerte |
| Comparar tecnologías | Claude, Kiro, Amazon Quick, AWS Bedrock; certificados AWS Cloud Practitioner y AWS AI Business Strategist | Medio: sin práctica en Azure, Google, NVIDIA |
| Venta B2B compleja, RFP, cierre, pipeline | Negociación con proveedores de principio a fin; Brand Days 5,4 M€ (+446%) | Débil: el hueco principal |
| Formar a la fuerza comercial | AI Buddy Guide; Academy de 226 personas, 95,6% de aprobados | Fuerte |
| Explicar IA a no técnicos | Formas a compañeros no técnicos para que construyan sus agentes | Fuerte |
| 5-8 años en consultoría o venta de soluciones | Unos 4 años en Amazon más prácticas | Débil |

## Respuestas a las preguntas probables

### 1. "Cuéntame cómo detectas casos de uso / un taller de descubrimiento"
- **Situación:** los proveedores pequeños no tienen un supply chain manager dedicado y sus preguntas se quedaban sin atender.
- **Acción:** entrevisté a 7 supply chain managers para saber qué preguntas reciben y cómo las resuelven. Las agrupé en 9 skills (pedidos, disponibilidad, reporting y preguntas del programa). Separé qué información puede ver el proveedor y cuál es interna, validado con la política de datos de la UE, y diseñé una autonomía por fases con supervisión humana.
- **Resultado:** [RELLENA: en qué fase está o cuánto se usa].
- **Lección:** pregunto por el trabajo de cada día, no por "qué IA queréis". El caso de uso sale de ahí.

### 2. "¿Cómo construyes un business case y el ROI?"
- **Historia:** el ahorro de la IA se medía con encuestas. Monté un sistema que mide el uso real de los agentes (Python, AWS S3, informe semanal automático). El ahorro real era unas 3 veces menor que el declarado, y replanificamos con el número real. Uso activo semanal del 30-36% y formación en IA del 63%.
- **Mensaje:** un business case inflado se cae en el primer seguimiento, y con él la confianza del cliente. Prefiero un ROI prudente y medible desde el primer día.
- **Método:** coste actual del proceso (horas x coste por hora x volumen) frente al coste de la solución (licencias, consumo, implantación y mantenimiento). Después, cuándo se recupera la inversión y cómo se va a medir cuando esté en marcha.

### 3. "Azure OpenAI o AWS Bedrock, ¿qué recomendarías?"
"Depende del cliente. Hago cinco preguntas:"
1. **Dónde vive ya el cliente:** si trabaja en Microsoft 365, Copilot y Azure encajan mejor. Si su infraestructura está en AWS, Bedrock.
2. **Qué datos pasan por el modelo y si pueden salir de su casa o del país (soberanía):** si no pueden, modelos abiertos como Mistral en su propio centro de datos, o una plataforma privada con NVIDIA.
3. **Qué modelos necesita:** Bedrock da acceso a modelos de varios proveedores (Anthropic, Meta, Mistral, Amazon). Azure OpenAI se centra en los de OpenAI.
4. **Coste:** precio por uso y volumen esperado.
5. **Quién lo mantiene después.**

Cierre honesto: "Mi experiencia práctica es en AWS. Azure lo conozco a nivel de criterio, no de proyecto, y es lo primero que reforzaría." SCC ofrece las dos nubes, Copilot y "AI Factories" privadas, así que esta neutralidad es un argumento a favor.

### 4. "No tienes experiencia en venta B2B ni en consultoría IT"
- **Reconoce:** es verdad, no he cerrado contratos de TI ni respondido a una RFP.
- **Conecta:** llevo cuatro años al otro lado de la mesa, negociando con grandes marcas de electrodomésticos. Sé cómo decide un comprador, qué le hace desconfiar y qué le convence. Y he vendido dentro: para que 90 personas usaran los agentes tuve que convencer equipo por equipo, cada uno con su caso de uso.
- **Encaje con el modelo overlay:** el Account Manager aporta la relación con el cliente. Yo aporto el criterio de negocio y la credibilidad de haberlo construido y medido.
- **Cómo lo cubro:** los primeros meses me apoyaría en los Account Managers para aprender el proceso de RFP y de licitación pública.

### 5. "¿Por qué quieres dejar Amazon?"
Estoy bien en Amazon. Lo que más me ha gustado este año ha sido llevar la IA a equipos que no sabían por dónde empezar. Quiero hacerlo para muchas empresas y sectores, y con un objetivo comercial propio. En Amazon lo hago solo para mi categoría. Sin críticas a Amazon.

### 6. "¿Por qué SCC?"
- **Neutral entre tecnologías:** su web ofrece IA en Azure y en AWS, servicios de Copilot y "AI Factories" privadas. El puesto pide comparar de forma objetiva, y eso solo es creíble en una empresa que no vende un único fabricante.
- **Demanda real en España:** en marzo de 2026 SCC Spain ganó el contrato del Congreso de los Diputados (2,3 M€), que incluye crear una plataforma de IA (Europa Press, 30/03/2026).
- **Práctica que se está construyendo:** hay un Head of AI y un modelo overlay. Quieres ayudar a construirla y ser responsable de resultados, que es como mejor trabajas.
- **Datos de la empresa:** SCC España tiene más de 200 empleados y 6 oficinas. Pertenece a un grupo británico privado con 50 años de historia.

### 7. Salario (fijo + variable)
- Antes de la entrevista decide un **fijo mínimo** y un **total objetivo** (fijo + variable al 100%). Tu perfil marca 50-60 K€ de fijo mínimo. Si tu fijo actual en Amazon es más alto, usa ese como referencia, y cuenta también las acciones de Amazon (RSU).
- Si puedes, deja que den la cifra primero y pregunta cómo se reparte entre fijo y variable y qué parte del variable se cobra de media.

### 8. Si piden una demo
Describe un agente (por ejemplo, el informe semanal automático: qué entra, qué hace y qué sale). **No enseñes pantallas ni datos internos de Amazon.**

## Lo que tienes en el papel y te van a preguntar
- 9 agentes, unas 90 personas, hasta un 90% menos de trabajo manual: ten a mano un ejemplo concreto de antes y después.
- Ahorro corregido 3 veces: explica cómo se medía antes y cómo se mide ahora.
- 13,5 M€ (+283%) y Brand Days 5,4 M€ (+446%): cuál fue tu papel personal frente al del equipo.
- 150 M€ de cartera: es la facturación de los proveedores que gestionas, no tu objetivo de ventas.

## Preguntas para hacerles
1. En el modelo overlay, ¿cómo se reparten con el Account Manager el cliente y el objetivo? ¿El variable cuenta solo la venta de IA que yo origino o también la que ayudo a cerrar?
2. ¿Qué proyectos de IA estáis vendiendo hoy en España: más infraestructura (plataformas privadas, GPU) o servicios y casos de uso? ¿En qué sectores?
3. ¿Qué tendría que haber conseguido a los 6 y a los 12 meses para que digáis que ha funcionado?
4. ¿Cómo es el equipo del Head of AI en España y cuánto os apoyáis en el resto del grupo?
5. ¿Con qué fabricantes trabajáis más en IA? ¿El catálogo pesa más hacia Microsoft o está equilibrado?
6. (Opcional) Tenéis oficina en Sevilla: ¿el puesto podría tener base allí?

## Fuentes verificadas
- Oferta: LinkedIn, 4467711126 (copia en `job_posting.md`).
- SCC España: https://www.es.scc.com/localizaciones/espana/
- Catálogo de IA de SCC (Azure, AWS, Copilot, AI Factories): menú de https://www.scc.com/solutions/data-automation-ai/
- Contrato del Congreso: https://www.europapress.es/economia/noticia-scc-spain-renovara-infraestructura-virtualizacion-congreso-diputados-23-millones-20260330113905.html
