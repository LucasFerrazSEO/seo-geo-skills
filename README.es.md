[English](README.md) · [Português (Brasil)](README.pt-BR.md) · **Español**

# Skills de SEO y GEO para Claude Code

[![Code: MIT](https://img.shields.io/badge/Code-MIT-yellow.svg)](LICENSE) [![Data: CC BY 4.0](https://img.shields.io/badge/Data-CC%20BY%204.0-lightgrey.svg)](LICENSE-DATA) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg) [![validate](https://github.com/LucasFerrazSEO/seo-geo-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/LucasFerrazSEO/seo-geo-skills/actions/workflows/validate.yml)

Las **skills de SEO y GEO** son instrucciones y herramientas que enseñan a un agente de IA a hacer bien una tarea de optimización para buscadores. Este plugin de Claude Code tiene dieciséis, para SEO y Generative Engine Optimization (GEO), y también funcionan en otros agentes que leen `SKILL.md`.

Un agente de IA que audita un sitio puede dar una opinión con aspecto de medición. Aquí el hallazgo viene de la evidencia. Once skills ejecutan scripts que puedes leer, ejecutar y poner en CI, y cinco responden a partir de datos verificados, guías y listas de control, con la fuente de cada regla.

Creado y mantenido por Lucas Ferraz, especialista en SEO y Generative Engine Optimization en Brasil, con código bajo licencia MIT y datos bajo CC BY 4.0. Para citarlo, usa **Cite this repository** en GitHub (`CITATION.cff`).

```mermaid
flowchart LR
  A["<b>Planificar</b><br/><br/>topical-map<br/>local-seo<br/>international-seo<br/>backlink-types"]:::item
  B["<b>Escribir y revisar</b><br/><br/>geo-lint<br/>quality-rater<br/>snippet-check<br/>pt-br-prose-lint<br/>brazil-compliance"]:::item
  C["<b>Corregir el sitio</b><br/><br/>ai-readiness<br/>schema-graph<br/>site-structure<br/>cannibalization<br/>website-checklists"]:::item
  D["<b>Medir</b><br/><br/>ai-visibility-measure<br/>ai-traffic"]:::item
  A --> B --> C --> D
  classDef item fill:#dbe7f5,stroke:#1f3a5f,color:#10233b
```

Las skills son independientes. Usa una sola o sigue el orden de un proyecto.

## Contenido

- [Resumen](#resumen)
- [Instalación](#instalación)
- [Skills](#skills)
- [Primeras preguntas para probar](#primeras-preguntas-para-probar)
- [Cómo funciona](#cómo-funciona)
- [Idioma](#idioma)
- [De dónde vienen los scripts y los datos](#de-dónde-vienen-los-scripts-y-los-datos)
- [Preguntas](#preguntas)
- [Limitaciones](#limitaciones)
- [Repositorios relacionados](#repositorios-relacionados)
- [Pruebas](#pruebas)
- [Cómo contribuir](#cómo-contribuir)
- [Cómo citar](#cómo-citar)
- [Autor](#autor)
- [Licencia](#licencia)

## Resumen

| | |
|---|---|
| Qué es | Plugin de Claude Code con 16 skills de SEO y GEO, sus scripts y sus datos |
| Para quién es | Profesionales de SEO y GEO, desarrolladores, equipos de contenido y agencias que trabajan con un agente de IA |
| Problema que resuelve | Auditorías escritas por IA con hallazgos inventados, números sin fuente y resultados que nadie puede repetir |
| Qué incluye | Comprobaciones de línea de comandos, 374 prompts para medir la visibilidad en IA, 326 directorios de empresas, 47 plantillas de JSON-LD, 20 listas de control y las reglas brasileñas de publicidad de las profesiones reguladas |
| Requisitos | Claude Code u otro agente que lea `SKILL.md`. Python 3.9 o posterior para los scripts |
| Costo | Gratis y sin registro. Ninguna API de pago es obligatoria |
| Idiomas | Skills y salida de los scripts en inglés. Datos en hasta tres idiomas, consulta [Idioma](#idioma) |
| Limitaciones | No ejecuta JavaScript, no escribe contenido y no predice posiciones |
| Licencia | Código MIT, datos CC BY 4.0 |
| Autor | Lucas Ferraz |

## Instalación

En Claude Code:

```
/plugin marketplace add LucasFerrazSEO/seo-geo-skills
/plugin install seo-geo-skills@seo-geo-skills
```

En otro agente, copia la carpeta de la skill que quieras de `skills/` al directorio de skills del agente. Cada carpeta funciona por sí sola.

Python 3.9 o posterior. La mayoría de los scripts usa solo la biblioteca estándar. Los que descargan páginas necesitan:

```
pip install -r requirements.txt
```

## Skills

| Skill | Pregunta | Qué se ejecuta |
|---|---|---|
| [`geo-lint`](skills/geo-lint/SKILL.md) | "¿La búsqueda con IA puede citar esta página?" | 5 comprobaciones sin red: longitud de párrafo y aperturas vagas, apertura de sección que se sostiene sola, estructura de encabezados, FAQ visible frente a `FAQPage`, directivas `nosnippet` |
| [`ai-readiness`](skills/ai-readiness/SKILL.md) | "¿GPTBot y ClaudeBot pueden leer mi sitio?" | nota técnica de 0 a 100, robots.txt frente a una lista de bots de IA con fuente, validador de llms.txt, página como texto |
| [`schema-graph`](skills/schema-graph/SKILL.md) | "¿Mi JSON-LD está conectado?" | integridad del `@graph` (`@id`, referencias, nodos aislados), auditoría de `sameAs` con Wikidata, 12 plantillas de JSON-LD para empresas brasileñas y 35 internacionales |
| [`cannibalization`](skills/cannibalization/SKILL.md) | "¿Estas dos páginas compiten entre sí?" | exportación de Search Console dividida por URL, coincidencia del top 10 entre búsquedas, tipo de página dominante en una página de resultados |
| [`site-structure`](skills/site-structure/SKILL.md) | "¿Qué páginas están huérfanas o duplicadas?" | rastreo de enlaces internos, auditoría de `lastmod` del sitemap, páginas y secciones casi duplicadas sin el texto de la plantilla |
| [`ai-visibility-measure`](skills/ai-visibility-measure/SKILL.md) | "¿ChatGPT y Gemini recomiendan mi marca?" | protocolo abierto de medición, 374 prompts para 25 nichos en tres idiomas, registro y resumen de rondas |
| [`ai-traffic`](skills/ai-traffic/SKILL.md) | "¿Los bots de IA visitan mi sitio, y cuántas visitas llegan de ChatGPT?" | accesos de bots de IA en el log del servidor, sesiones y conversiones desde asistentes de IA en una exportación de GA4, regex para un grupo de canales de GA4 |
| [`snippet-check`](skills/snippet-check/SKILL.md) | "¿Google va a cortar mi título?" | ancho estimado en píxeles del título y la descripción en escritorio y móvil, existencia y tamaño real de la `og:image` |
| [`local-seo`](skills/local-seo/SKILL.md) | "¿Dónde registro mi empresa?" | 326 directorios en 14 países, 26 campos del Perfil de Empresa en Google con límites y reglas, políticas de reseñas de 11 plataformas |
| [`international-seo`](skills/international-seo/SKILL.md) | "¿Mi hreflang está bien?" | guía con fuentes oficiales, 16 casos con su tipo de evidencia, estructura de URL de 14 sitios grandes, ejemplos correctos |
| [`backlink-types`](skills/backlink-types/SKILL.md) | "¿Este enlace es seguro?" | 29 tipos de enlace y mención con quién habla, `rel` exigido, efecto en SEO y GEO y riesgo |
| [`website-checklists`](skills/website-checklists/SKILL.md) | "¿Qué reviso antes de lanzar el sitio?" | 20 listas de control, del dominio a la tienda en línea, y plantillas de briefing, onboarding e informe mensual en tres idiomas |
| [`topical-map`](skills/topical-map/SKILL.md) | "¿Qué páginas debe tener este sitio?" | formato abierto de mapa con JSON Schema y CLI validadora (`validate`, `render`, `coverage`, `diff`) |
| [`quality-rater`](skills/quality-rater/SKILL.md) | "Evalúa esta página como un quality rater" | hechos de la página extraídos por código, rúbrica cerrada, reglas de nota de las Search Quality Rater Guidelines de Google, informe en HTML de una página o del sitio entero |
| [`pt-br-prose-lint`](skills/pt-br-prose-lint/SKILL.md) | "Este texto está com cara de genérico?" | seis patrones estructurales en portugués de Brasil, densidad de palabra clave y n-gramas más frecuentes |
| [`brazil-compliance`](skills/brazil-compliance/SKILL.md) | "¿Puede un médico en Brasil publicar fotos de antes y después?" | reglas de publicidad de 11 consejos profesionales y 14 sectores regulados, 39 obligaciones legales de un sitio de empresa, cada una con la norma oficial |

## Primeras preguntas para probar

Después de instalar, pide en lenguaje común e indica qué página, archivo o sitio revisar:

- **Antes de publicar:** "Revisa si la búsqueda con IA puede citar borrador.html";
- **Bots de IA:** "¿GPTBot y ClaudeBot pueden leer example.com?";
- **Search Console:** "Encuentra las consultas divididas entre dos URL en esta exportación";
- **Calidad:** "Evalúa example.com/servicios como un quality rater".

## Cómo funciona

Cada skill es una carpeta con un `SKILL.md` y los scripts que llama o los datos que lee.

1. Pides en lenguaje común. El agente elige la skill por su descripción.
2. El agente ejecuta el script sobre tu archivo, URL o exportación, o consulta la regla en los datos.
3. El agente informa lo encontrado en tu idioma, con la evidencia o la fuente, y propone el cambio.

El agente recibe la instrucción de no añadir hallazgos propios en nombre de un script, de no inventar números y de no prometer resultados. Todo umbral es un valor por defecto que cambias por parámetro, y ninguno se presenta como número usado por un buscador.

También puedes ejecutar cualquier script directamente:

```
python skills/geo-lint/scripts/citability_lint.py pagina.html --strict
python skills/cannibalization/scripts/gsc_cannibalization_finder.py skills/cannibalization/examples/gsc-export-example.csv
cd skills/topical-map && python -m topicalmap validate templates/topical-map.json
```

## Idioma

Los archivos `SKILL.md` están en inglés. Los mensajes de los scripts, el `--help`, los archivos exportados y el informe de quality rater salen en inglés, y el agente responde en tu idioma. Los nombres de opción en portugués de los repositorios de origen también funcionan. Las heurísticas de `pt-br-prose-lint` y las listas de muletillas de `geo-lint` son propias del portugués. Los datos de `ai-visibility-measure`, `brazil-compliance`, `local-seo`, `international-seo` y `backlink-types` están en inglés, portugués y español. Las listas de `website-checklists` están en portugués de Brasil, y sus plantillas, en los tres idiomas.

## De dónde vienen los scripts y los datos

Los scripts y los datos provienen de 39 repositorios abiertos del mismo autor, cada uno con documentación completa: [github.com/LucasFerrazSEO](https://github.com/LucasFerrazSEO). En este plugin, la salida de los scripts está en inglés; las comprobaciones y los umbrales son los mismos de los repositorios de origen. La excepción es `quality-rater`, publicada primero aquí. Este plugin cambia por versión. Consulta el [CHANGELOG.md](CHANGELOG.md).

## Preguntas

### ¿Qué es una skill de Claude Code?

Una skill de Claude Code es una carpeta con un archivo `SKILL.md` que indica al agente cuándo actuar y qué pasos seguir. Puede incluir scripts y datos. El agente lee la descripción de cada skill y carga la que corresponde a tu pedido.

### ¿Cómo saber si ChatGPT y Claude pueden leer mi sitio web?

La skill `ai-readiness` compara el robots.txt con una lista de bots de IA con fuente, valida el llms.txt y muestra la página como texto. Da una nota técnica de 0 a 100. Para saber si los bots visitaron de verdad el sitio, usa `ai-traffic` con el log del servidor.

### ¿Cómo encontrar canibalización de palabras clave con Claude Code?

La skill `cannibalization` lee una exportación de Google Search Console con consulta y página y lista las búsquedas divididas entre URL. Cuando la duda es hacer una página o dos, compara los diez primeros resultados de ambas búsquedas.

### ¿El plugin envía mis datos a algún lugar?

El plugin no tiene servidor ni telemetría. Los scripts que trabajan con URL hacen solicitudes al sitio que indicas, y la auditoría de `sameAs` también lee los perfiles enlazados y Wikidata. Lo que lee el agente lo procesa el proveedor de tu agente, según sus términos.

### ¿Las skills sirven para sitios que no están en portugués?

Sí. Las skills técnicas, de medición y de planificación no dependen del idioma del sitio. Dos partes son propias del portugués de Brasil, `pt-br-prose-lint` y las listas de muletillas de `geo-lint`, y `brazil-compliance` cubre solo reglas brasileñas.

### ¿Estas skills garantizan citas en ChatGPT o en AI Overviews de Google?

No. Ninguna herramienta garantiza una cita ni una posición. Las comprobaciones eliminan obstáculos conocidos, como un bot bloqueado o una directiva `nosnippet`, y `ai-visibility-measure` registra lo que respondieron los asistentes a lo largo del tiempo.

## Limitaciones

- No promete posiciones en Google ni citas de sistemas de IA. Las comprobaciones eliminan obstáculos conocidos y describen lo medido.
- No escribe tu contenido. Las skills revisan, miden y planifican.
- No llama a una API de pago. Un parámetro opcional (`serp_overlap.py --fetch`) usa una clave de API de búsqueda, si la tienes.
- `brazil-compliance` es una comprobación de contenido con la fuente oficial de cada regla. No es asesoría jurídica.
- Los scripts leen el HTML que envía el servidor y no ejecutan JavaScript.
- Los anchos en píxeles son estimaciones, y Google puede reescribir cualquier título o descripción.

## Repositorios relacionados

- [seo-geo-toolkit](https://github.com/LucasFerrazSEO/seo-geo-toolkit): 19 de estas comprobaciones en un paquete de Python, con línea de comandos y servidor MCP;
- [topical-map-seo-geo](https://github.com/LucasFerrazSEO/topical-map-seo-geo): método, formato de archivo y ejemplos de la skill `topical-map`;
- [geo-measurement-protocol](https://github.com/LucasFerrazSEO/geo-measurement-protocol): cómo medir citas de sistemas de IA;
- [ai-recommendation-benchmark-brazil](https://github.com/LucasFerrazSEO/ai-recommendation-benchmark-brazil): datos abiertos sobre a quién recomiendan las IA en Brasil, por segmento y fecha;
- [ai-readiness-check](https://github.com/LucasFerrazSEO/ai-readiness-check): la nota técnica como herramienta independiente;
- [ai-bots-list](https://github.com/LucasFerrazSEO/ai-bots-list): lista versionada de bots de IA con fuentes;
- [gsc-cannibalization-finder](https://github.com/LucasFerrazSEO/gsc-cannibalization-finder): la comprobación de Search Console como herramienta independiente;
- [website-seo-geo-checklists](https://github.com/LucasFerrazSEO/website-seo-geo-checklists): las listas de control de la skill `website-checklists`.

## Pruebas

```
python tests/validate.py
```

Revisa cada `SKILL.md` (frontmatter, nombre, longitud de la descripción), cada ruta de script que menciona una skill y ejecuta los ejemplos sin red.

## Cómo contribuir

Abre un issue con la entrada que produjo un hallazgo erróneo o ausente. Un falso positivo con un archivo reproducible es el informe más útil. Los issues en español son bienvenidos.

## Cómo citar

Ferraz, L. (2026). *SEO and GEO skills for Claude Code* (versión 1.0.1). https://github.com/LucasFerrazSEO/seo-geo-skills

Metadatos de cita en [CITATION.cff](CITATION.cff).

## Autor

[Lucas Ferraz](https://lucasferraz.com) es especialista en SEO, creación de sitios web y Generative Engine Optimization y fundador de [Lucas Ferraz SEO](https://lucasferrazseo.com). ORCID: [0009-0004-1265-7226](https://orcid.org/0009-0004-1265-7226).

## Licencia

Código y plantillas de JSON-LD: [MIT](LICENSE). Datos y textos (`*.json` en `data/`, `ai_bots.json`, el protocolo de medición, la especificación del topical map, la guía internacional, las listas de control y las plantillas de documentos): [CC BY 4.0](LICENSE-DATA).
