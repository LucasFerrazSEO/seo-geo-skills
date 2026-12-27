# Briefing de contenido por página

Un briefing por página, nueva o actualizada. Reúne lo que la página necesita para ser encontrada en la búsqueda, citada por las IA y generar contactos, antes de que alguien escriba la primera línea.

## Cómo usar

- Complételo con datos verificados: volumen con fuente y fecha, SERP leída en el día, hechos con fuente primaria.
- En una página que ya recibe tráfico o citas, el fragmento que posiciona queda como está. El briefing dice qué se agrega, no reescribe lo que funciona.
- Un campo sin datos queda en blanco o como n/d.
- Guarde el briefing junto con la página publicada, para la próxima actualización.

## Página

| Campo | Qué escribir | Respuesta |
|---|---|---|
| **URL o slug propuesto** | Corto, con la palabra clave principal, sin fecha. | |
| **Tipo de página** | Servicio, artículo, glosario, categoría, página local, herramienta. | |
| **Nueva o actualización** | Si es actualización: lo que ya posiciona o es citado, y se queda. | |
| **Responsables y plazo** | Quién escribe, quién revisa, quién aprueba, fecha. | |

## Búsqueda

| Campo | Qué escribir | Respuesta |
|---|---|---|
| **Palabra clave principal** | Con volumen mensual, fuente y fecha de la consulta. | |
| **Palabras clave relacionadas** | Solo las que la misma página puede atender. Vea [serp-overlap](https://github.com/LucasFerrazSEO/serp-overlap). | |
| **Intención de búsqueda** | Informacional, comercial, transaccional o local, con una frase sobre lo que la persona quiere resolver. | |
| **Tipo dominante en el top 10** | Lista, guía, página de servicio, herramienta, video. Leído en la SERP del día. Vea [serp-dominant-type](https://github.com/LucasFerrazSEO/serp-dominant-type). | |
| **Elementos de la SERP** | AI Overview, preguntas relacionadas, paquete local, videos, imágenes. | |
| **Otras páginas del sitio en el mismo término** | Si existen, decidir cuál es la dueña del término antes de escribir. Vea [gsc-cannibalization-finder](https://github.com/LucasFerrazSEO/gsc-cannibalization-finder). | |

## IA y citación

| Campo | Qué escribir | Respuesta |
|---|---|---|
| **Preguntas que la página debe responder en una IA** | Tal como las pregunta el cliente, en lenguaje natural. | |
| **Subpreguntas probables** | Lo que la IA suele buscar para armar la respuesta: precio, plazo, comparación, requisitos, riesgos. | |
| **Quién es citado hoy** | Fuentes y marcas que las IA citan para estas preguntas, con fecha y superficie. | |
| **Lo que ninguna fuente citada responde** | Datos propios, experiencia, ejemplo o criterio que solo esta página tendrá. | |

## Lector

| Campo | Qué escribir | Respuesta |
|---|---|---|
| **Quién lee y en qué momento** | Perfil y etapa de la decisión: entendiendo el problema, comparando, listo para contratar. | |
| **Respuesta directa** | La respuesta en dos frases, que abre la página y se sostiene sola. Vea [chunk-boundary-lint](https://github.com/LucasFerrazSEO/chunk-boundary-lint). | |
| **Objeciones a tratar** | Tomadas del briefing de SEO o del área comercial. | |

## Estructura

| Campo | Qué escribir | Respuesta |
|---|---|---|
| **H1** | Con la palabra clave principal. En una actualización, mantiene la parte que ya posiciona. | |
| **Título SEO** | Medido en píxeles, no en caracteres, para que no se corte. Vea [snippet-pixel-measure](https://github.com/LucasFerrazSEO/snippet-pixel-measure). | |
| **Meta description** | Lo que la persona encuentra en la página y el siguiente paso. | |
| **H2 y H3 propuestos** | Cada H2 responde una subpregunta. Sin saltar niveles de título. Vea [heading-structure-lint](https://github.com/LucasFerrazSEO/heading-structure-lint). | |
| **Formatos** | Tabla, lista, paso a paso, preguntas frecuentes, calculadora. Lo que la SERP y las IA muestran para el término. | |
| **Entidades y términos que deben aparecer** | Nombres, conceptos, normas, lugares y marcas ligados al tema. | |
| **Hechos y fuentes** | Cada número con fuente primaria y año. Sin fuente, lenguaje prudente o el número sale. | |
| **Imágenes y video** | Originales cuando sea posible, con texto alternativo descriptivo. | |

## Enlaces

| Campo | Qué escribir | Respuesta |
|---|---|---|
| **Enlaces entrantes** | Páginas del sitio que enlazarán a esta, con el anclaje de cada una. Vea [internal-link-audit](https://github.com/LucasFerrazSEO/internal-link-audit). | |
| **Enlaces internos salientes** | Un enlace por URL de destino, con anclaje descriptivo. | |
| **Fuentes externas** | Documentación oficial, normas, estudios, con fecha de acceso. | |

## Conversión

| Campo | Qué escribir | Respuesta |
|---|---|---|
| **Acción principal** | Lo que la persona debe hacer después de leer y el texto del botón. | |
| **Prueba cerca de la acción** | Reseña, caso autorizado, matrícula profesional, garantía por escrito. | |
| **Formulario y evento de conversión** | Qué formulario y qué evento clave de GA4 registra el envío. | |
| **Verificación en el móvil** | Botón visible, formulario que funciona, nada que tape el contenido. | |

## Publicación

| Campo | Qué escribir | Respuesta |
|---|---|---|
| **Schema** | Tipos en JSON-LD. Preguntas frecuentes visibles iguales al FAQPage, una por una. Vea [faq-schema-parity-check](https://github.com/LucasFerrazSEO/faq-schema-parity-check). | |
| **Afirmaciones prohibidas** | Promesas de posición o de resultado, números sin fuente, términos vetados por el sector. | |
| **Revisión antes de publicar** | Hechos, enlaces, título, meta, schema, móvil, ortografía. | |
| **Cuándo volver a medir** | Posición y citación de 2 a 4 semanas después de publicar, con la misma herramienta y los mismos prompts. | |

---

Plantilla del repositorio [seo-geo-templates](https://github.com/LucasFerrazSEO/seo-geo-templates), de [Lucas Ferraz](https://lucasferraz.com), con licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Puede adaptarla y usarla con sus clientes, manteniendo el crédito.
