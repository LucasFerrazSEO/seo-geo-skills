# Skills de SEO y GEO para Claude Code

[English](README.md) | [Português](README.pt-BR.md) | **Español**

Diez skills de SEO y de Generative Engine Optimization (GEO) para Claude Code y para otros agentes que leen `SKILL.md`. En cada skill un script mide y el modelo informa. El hallazgo sale de código que puedes leer, ejecutar y poner en CI, y el agente lo explica y propone la corrección.

Por [Lucas Ferraz](https://lucasferraz.com), especialista en SEO y GEO en Brasil desde 2007. Código bajo MIT, datos bajo CC BY 4.0. Para citar, consulta [Cómo citar](#cómo-citar).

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
| [`schema-graph`](skills/schema-graph/SKILL.md) | "¿Mi JSON-LD está conectado?" | integridad del `@graph` (`@id`, referencias, nodos aislados), auditoría de `sameAs` con Wikidata, 12 plantillas de JSON-LD para empresas brasileñas |
| [`cannibalization`](skills/cannibalization/SKILL.md) | "¿Estas dos páginas compiten entre sí?" | exportación de Search Console dividida por URL, coincidencia del top 10 entre búsquedas, tipo de página dominante en una página de resultados |
| [`site-structure`](skills/site-structure/SKILL.md) | "¿Qué páginas están huérfanas o duplicadas?" | rastreo de enlaces internos, auditoría de `lastmod` del sitemap, páginas y secciones casi duplicadas sin el texto de la plantilla |
| [`ai-visibility-measure`](skills/ai-visibility-measure/SKILL.md) | "¿ChatGPT y Gemini recomiendan mi marca?" | protocolo abierto de medición, 374 prompts para 25 nichos en tres idiomas, registro y resumen de rondas |
| [`topical-map`](skills/topical-map/SKILL.md) | "¿Qué páginas debe tener este sitio?" | formato abierto de mapa con JSON Schema y CLI validadora (`validate`, `render`, `coverage`, `diff`) |
| [`quality-rater`](skills/quality-rater/SKILL.md) | "Evalúa esta página como un quality rater" | hechos de la página extraídos por código, rúbrica cerrada, reglas de nota de las Search Quality Rater Guidelines de Google, informe en HTML de una página o del sitio entero |
| [`pt-br-prose-lint`](skills/pt-br-prose-lint/SKILL.md) | "Este texto está com cara de genérico?" | seis patrones estructurales en portugués de Brasil, densidad de palabra clave y n-gramas más frecuentes |
| [`brazil-compliance`](skills/brazil-compliance/SKILL.md) | "¿Puede un médico en Brasil publicar fotos de antes y después?" | reglas de publicidad de 11 consejos profesionales y 14 sectores regulados, 39 obligaciones legales de un sitio de empresa, cada una con la norma oficial |

## Cómo funciona

Cada skill es una carpeta con un `SKILL.md`, los scripts que llama y los datos que lee.

1. Pides en lenguaje común. El agente elige la skill por su descripción.
2. El agente ejecuta el script sobre tu archivo, URL o exportación.
3. El script imprime lo que encontró. El agente lo informa en tu idioma y propone el cambio.

El agente recibe la instrucción de no añadir hallazgos propios en nombre de un script, de no inventar números y de no prometer resultados. Todo umbral es un valor por defecto que cambias por parámetro, y ninguno se presenta como número usado por un buscador.

## Qué no hace

- No promete posiciones en Google ni citas de sistemas de IA. Las comprobaciones eliminan obstáculos conocidos y describen lo medido.
- No escribe tu contenido. Las skills revisan, miden y planifican.
- No llama a una API de pago. Un parámetro opcional (`serp_overlap.py --fetch`) usa una clave de API de búsqueda, si la tienes.
- `brazil-compliance` es una comprobación de contenido con la fuente oficial de cada regla. No es asesoría jurídica.

## Idioma

Los archivos `SKILL.md` están en inglés. Los mensajes de los scripts y el informe de quality rater salen en portugués de Brasil, y el agente responde en tu idioma. Las heurísticas de `pt-br-prose-lint` y las listas de muletillas de `geo-lint` son propias del portugués. Los datos de `ai-visibility-measure` y `brazil-compliance` están en inglés, portugués y español.

## De dónde vienen los scripts

Cada script es una copia fijada de una herramienta de código abierto del mismo autor, mantenida en su propio repositorio con documentación completa: [github.com/LucasFerrazSEO](https://github.com/LucasFerrazSEO). Este plugin cambia por versión. Consulta el [CHANGELOG.md](CHANGELOG.md).

## Pruebas

```
python tests/validate.py
```

## Cómo citar

Ferraz, L. (2026). *SEO and GEO skills for Claude Code* (versión 1.0.0). https://github.com/LucasFerrazSEO/seo-geo-skills

Metadatos de cita en [CITATION.cff](CITATION.cff).

## Licencia

Código: [MIT](LICENSE). Archivos de datos (`*.json` en `data/`, `ai_bots.json`, el protocolo de medición y las plantillas de JSON-LD): [CC BY 4.0](LICENSE-DATA).
