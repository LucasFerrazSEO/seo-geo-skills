# Informe mensual de SEO y GEO

Plantilla de informe mensual con tres bloques de números: búsqueda (Google Search Console y Bing), IA (citación en las superficies de IA y tráfico que llega de asistentes) y conversión. Cada métrica indica su fuente. Lo que no se midió aparece como n/d.

## Cómo usar

- Compare períodos con el mismo número de días y que empiecen el mismo día de la semana.
- Los números de conversión solo entran en una decisión con la medición verificada y 28 días de datos después del último cambio de etiquetas, consentimiento o eventos.
- La citación en IA viene de rondas con prompts fijos, con fecha y texto bruto guardado. Una ronda aislada es una foto, no una tendencia.
- El tráfico de IA en GA4 es un piso: parte de las visitas de asistentes llega sin referencia y cae en tráfico directo.
- Una métrica sin datos queda como n/d. Nunca estime para completar la tabla.

## Encabezado

| Campo | Qué escribir | Respuesta |
|---|---|---|
| **Período y comparación** | Fechas de inicio y fin de los dos períodos. | |
| **Estado de la medición** | Borrador, parcial, listo para validación o liberado. Solo "liberado" sostiene decisiones por conversión. | |
| **Cambios de medición en el período** | Etiqueta, consentimiento, evento, tema o formulario, con fecha. | |
| **Resumen en tres frases** | Qué cambió, la causa probable con el dato que la respalda, el siguiente paso. | |

## Búsqueda

| Métrica | Fuente | Este mes | Mes anterior | Variación | Observación |
|---|---|---|---|---|---|
| Clics orgánicos | Search Console, Rendimiento | | | | |
| Impresiones | Search Console, Rendimiento | | | | |
| CTR medio | Search Console, Rendimiento | | | | |
| Posición media | Search Console, Rendimiento (leer junto con las impresiones) | | | | |
| Consultas que más subieron y bajaron | Search Console, comparación de períodos | | | | |
| Páginas que más subieron y bajaron | Search Console, comparación de períodos | | | | |
| Páginas indexadas y no indexadas | Search Console, Indexación de páginas, con el motivo | | | | |
| Posición de las búsquedas prioritarias | Herramienta de posiciones, con fecha y ubicación | | | | |
| Clics en Bing | Bing Webmaster Tools, Rendimiento de búsqueda | | | | |

## Citación en las superficies de IA

Para cada superficie: prompts en los que la marca fue citada o recomendada sobre prompts medidos, en la misma ronda.

Vea [geo-measurement-protocol](https://github.com/LucasFerrazSEO/geo-measurement-protocol). Vea [citation-round-logger](https://github.com/LucasFerrazSEO/citation-round-logger).

| Métrica | Fuente | Este mes | Mes anterior | Variación | Observación |
|---|---|---|---|---|---|
| Google AI Overviews | Ronda de citación, prompts fijos | | | | |
| Google AI Mode | Ronda de citación, prompts fijos | | | | |
| Gemini | Ronda de citación, prompts fijos | | | | |
| ChatGPT | Ronda de citación, prompts fijos | | | | |
| Perplexity | Ronda de citación, prompts fijos | | | | |
| Claude | Ronda de citación, prompts fijos | | | | |
| Share of voice | Citas de la marca sobre citas de todas las marcas en la ronda | | | | |
| Páginas del sitio citadas como fuente | Enlaces en las respuestas de la ronda; informe de IA generativa de Search Console, cuando esté disponible | | | | |
| Errores fácticos sobre la marca | Respuestas de la ronda, con el fragmento y la superficie | | | | |

## Tráfico que llega de IA

Vea [ai-referrer-report](https://github.com/LucasFerrazSEO/ai-referrer-report).

| Métrica | Fuente | Este mes | Mes anterior | Variación | Observación |
|---|---|---|---|---|---|
| Sesiones que llegan de asistentes de IA | GA4, origen o referencia clasificada (piso) | | | | |
| Sesiones por plataforma de IA | GA4, grupo de canales de IA | | | | |
| Páginas de entrada del tráfico de IA | GA4, página de destino filtrada por el canal de IA | | | | |
| Conversiones que llegan de IA | GA4, eventos clave filtrados por el canal de IA | | | | |
| Orígenes ambiguos | Orígenes que pueden ser de IA, sin confirmar | | | | |

## Conversión

| Métrica | Fuente | Este mes | Mes anterior | Variación | Observación |
|---|---|---|---|---|---|
| Conversiones por tipo | GA4, eventos clave (formulario, WhatsApp, llamada) | | | | |
| Conversiones del orgánico | GA4, eventos clave en el canal de búsqueda orgánica | | | | |
| Tasa de conversión del orgánico | GA4, conversiones sobre sesiones del canal | | | | |
| Páginas que más conversiones generaron | GA4, página de destino con eventos clave | | | | |
| Conversión en móvil y en computadora | GA4, categoría de dispositivo | | | | |
| Pedidos calificados | CRM o registro del cliente | | | | |
| Interacciones en el Perfil de Empresa | Perfil de Empresa, Rendimiento (llamadas, cómo llegar, clics al sitio) | | | | |
| Señales de uso en las páginas de conversión | Mapa de calor: desplazamiento, clics muertos, clics de frustración | | | | |

## Trabajo y próximos pasos

| Campo | Qué escribir | Respuesta |
|---|---|---|
| **Qué se hizo** | Cada entrega con enlace y fecha. | |
| **Páginas publicadas y actualizadas** | URL, fecha y qué cambió. | |
| **Pendientes del cliente** | Accesos, aprobaciones e información que frenan el trabajo. | |
| **Plan del próximo mes** | En orden de prioridad, cada ítem ligado a un número de este informe. | |
| **Notas sobre los datos** | Qué quedó como n/d y por qué, muestras pequeñas, cambios de medición. | |

---

Plantilla del repositorio [seo-geo-templates](https://github.com/LucasFerrazSEO/seo-geo-templates), de [Lucas Ferraz](https://lucasferraz.com), con licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Puede adaptarla y usarla con sus clientes, manteniendo el crédito.
