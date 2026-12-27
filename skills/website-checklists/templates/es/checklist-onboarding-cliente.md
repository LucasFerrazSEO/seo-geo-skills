# Checklist de onboarding de cliente de SEO y GEO

Lo que debe estar listo en las primeras semanas de un proyecto: accesos, Google Search Console, GA4, Perfil de Empresa de Google, datos de entidad y la línea base de la medición. Sin línea base, ningún informe futuro tiene con qué comparar.

## Cómo usar

- Prioridad 1: primera semana. Prioridad 2: primer mes. Prioridad 3: cuando haya tiempo.
- Responsable indica quién lo ejecuta: cliente, agencia o ambos.
- El acceso siempre es por invitación de usuario en la cuenta del cliente. Las contraseñas no circulan por correo ni por chat.
- Un ítem que no aplica se marca como "no aplica", con el motivo.

## Accesos

- [ ] **Acceso al registro del dominio** (P1, cliente). Registro.br para dominios .br. Confirma quién es el titular y cuándo vence el dominio.
- [ ] **Acceso al DNS** (P1, cliente). Cloudflare o el proveedor de DNS. Necesario para verificar propiedades y hacer redirecciones.
- [ ] **Acceso al hosting o a la plataforma** (P1, cliente). Incluye copias de seguridad, logs del servidor y configuración de caché.
- [ ] **Usuario propio en el CMS** (P1, cliente). Con el rol mínimo que el trabajo requiere. Nunca el usuario de otra persona.
- [ ] **Usuario en Google Search Console** (P1, cliente). En la propiedad de dominio, cuando exista.
- [ ] **Usuario en GA4** (P1, cliente). Rol de editor para configurar eventos; analista basta para solo leer.
- [ ] **Acceso a Google Tag Manager** (P2, cliente). Cuando las etiquetas pasan por GTM.
- [ ] **Administrador en el Perfil de Empresa de Google** (P1, cliente). Para negocios con dirección o área de atención.
- [ ] **Bing Webmaster Tools** (P2, agencia). Puede importar el sitio desde Search Console. El índice de Bing alimenta Copilot.
- [ ] **Bing Places y Apple Business Connect** (P3, ambos). Para negocios locales. Vea [diretorios-seo-local](https://github.com/LucasFerrazSEO/diretorios-seo-local).
- [ ] **Mapa de calor y grabación de sesiones** (P3, agencia). Solo después del consentimiento, donde la ley lo exige.
- [ ] **Dónde llegan los pedidos** (P2, cliente). CRM, correo o WhatsApp. Sirve para cruzar conversiones con origen y calidad.
- [ ] **Contraseñas en un gestor de contraseñas** (P1, ambos). Cuando una cuenta no acepta invitaciones, la contraseña va por un gestor compartido, con autenticación en dos pasos.

## Google Search Console

- [ ] **Propiedad de dominio verificada por DNS** (P1, agencia). Cubre http, https, www y subdominios en una sola propiedad.
- [ ] **Sitemap enviado y leído sin errores** (P1, agencia). Solo URLs canónicas, con estado 200 y lastmod real.
- [ ] **Informe de indexación revisado** (P1, agencia). Páginas indexadas y no indexadas, con el motivo de cada grupo.
- [ ] **Acciones manuales y problemas de seguridad** (P1, agencia). Verificar que no haya pendientes. Si los hay, van antes de cualquier otro trabajo.
- [ ] **Exportación de consultas y páginas** (P1, agencia). Search Console guarda 16 meses. Guarde la exportación como parte de la línea base.

## GA4

- [ ] **Etiqueta en todas las páginas, sin duplicados** (P1, agencia). Dos etiquetas en la misma página duplican las sesiones.
- [ ] **Consentimiento configurado** (P1, ambos). Medición solo después de la aceptación, donde la ley lo exige. Verificar con el área legal del cliente.
- [ ] **Conversiones como eventos clave** (P1, agencia). Formulario enviado con éxito (no solo pulsado), clic en WhatsApp, clic para llamar.
- [ ] **Conversión de prueba verificada en Tiempo real** (P1, agencia). Un envío de prueba por tipo de conversión, que luego se excluye del análisis.
- [ ] **Retención de datos en 14 meses** (P1, agencia). El valor por defecto de GA4 es 2 meses, lo que limita las exploraciones.
- [ ] **Grupo de canales para asistentes de IA** (P2, agencia). Separa ChatGPT, Perplexity, Gemini, Claude y otros del canal genérico de referencia. Vea [ai-referrer-report](https://github.com/LucasFerrazSEO/ai-referrer-report).
- [ ] **Tráfico interno y de desarrollo excluido** (P2, agencia). Equipo, agencia y entornos de prueba.
- [ ] **Registro de cambios de medición** (P2, agencia). Fecha de cada cambio en etiquetas, consentimiento o eventos. Comparar solo con 28 días de datos después del último cambio.

## Perfil de Empresa de Google

- [ ] **Cliente como propietario principal** (P1, cliente). El perfil es de la empresa, no de quien presta el servicio.
- [ ] **Categoría principal y secundarias** (P1, agencia). La categoría principal pesa más que cualquier texto del perfil.
- [ ] **Nombre, dirección y teléfono coherentes** (P1, agencia). Iguales en el sitio, el perfil, el registro oficial y los directorios. Vea [diretorios-seo-local](https://github.com/LucasFerrazSEO/diretorios-seo-local).
- [ ] **Servicios, horarios, área y fotos reales** (P2, ambos). Una foto de banco de imágenes no cuenta como prueba.
- [ ] **Proceso de reseñas** (P2, cliente). Pedir a todo cliente atendido y responder todas, sin ofrecer nada a cambio.
- [ ] **Perfiles duplicados o antiguos** (P2, agencia). Dirección antigua, nombre antiguo, perfil creado por un tercero.

## Datos de entidad

- [ ] **Nombre oficial de la marca** (P1, cliente). Una sola grafía, usada en el sitio, el schema, los perfiles y los directorios.
- [ ] **Hechos verificables de la empresa** (P1, cliente). Razón social, registro, fecha de fundación, dirección, teléfono, correo, cada uno con documento o fuente pública.
- [ ] **Personas responsables** (P2, cliente). Fundadores y responsables técnicos, con biografía, matrícula profesional cuando exista y perfil público.
- [ ] **Logo e imágenes oficiales** (P2, cliente). En alta resolución, en una URL estable del propio sitio.
- [ ] **Perfiles oficiales para sameAs** (P1, agencia). Solo perfiles que existen, responden y son de la marca. Vea [entity-sameas-check](https://github.com/LucasFerrazSEO/entity-sameas-check).
- [ ] **Organization o LocalBusiness en JSON-LD** (P2, agencia). Con @id estable y los mismos hechos de la lista anterior. Vea [schema-org-templates-br](https://github.com/LucasFerrazSEO/schema-org-templates-br).
- [ ] **Cómo describen hoy las IA a la marca** (P1, agencia). Pregunte en cada superficie quién es la empresa y anote errores de nombre, ciudad, servicio y fechas.

## Línea base

- [ ] **Posición de las búsquedas prioritarias** (P1, agencia). Con fecha, herramienta y ubicación de la consulta.
- [ ] **Ronda inicial de citación en IA** (P1, agencia). Prompts fijos en las superficies de IA, con fecha y texto bruto guardado. Vea [geo-measurement-protocol](https://github.com/LucasFerrazSEO/geo-measurement-protocol).
- [ ] **Tráfico orgánico y conversiones** (P1, agencia). De los últimos 3 a 12 meses, según los datos disponibles.
- [ ] **Auditoría técnica inicial** (P1, agencia). Indexación, velocidad, móvil, schema, robots.txt y redirecciones. Vea [website-seo-geo-checklists](https://github.com/LucasFerrazSEO/website-seo-geo-checklists).
- [ ] **La medida que no existe queda como n/d** (P1, agencia). Nunca estimar un número para completar la línea base.

## Acuerdos de trabajo

- [ ] **Flujo de aprobación** (P1, ambos). Para textos y para cambios técnicos, con plazo.
- [ ] **Canal y frecuencia de contacto** (P2, ambos). Un canal oficial, para que las decisiones no se pierdan en conversaciones paralelas.
- [ ] **Fecha del informe mensual y quién lo recibe** (P2, ambos). Use la plantilla de informe mensual de este repositorio.
- [ ] **Salida del proyecto** (P2, ambos). Cómo se retiran los accesos y se devuelven los datos al final del contrato.

---

Plantilla del repositorio [seo-geo-templates](https://github.com/LucasFerrazSEO/seo-geo-templates), de [Lucas Ferraz](https://lucasferraz.com), con licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Puede adaptarla y usarla con sus clientes, manteniendo el crédito.
