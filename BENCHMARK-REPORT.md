# Benchmark técnico: grafana-k6-plugin vs gatling-ai-extensions

> Nota de alcance: comparación documental de mayo de 2026, conservada como referencia histórica del PR #11. No se ejecutaron pruebas ni se midieron resultados. Las observaciones describen los repositorios de entonces, no su estado actual.

### 1. Resumen Ejecutivo
Referencia A (`grafana-k6-plugin`) y Referencia B (`gatling-ai-extensions`) comparten una base conceptual similar: encapsular conocimiento experto de performance testing en skills declarativas para guiar a un agente IA. La diferencia principal es de alcance arquitectónico: Referencia A está optimizada como “motor de comportamiento determinista” para el flujo plan → build → validate en k6, mientras que Referencia B combina skills + un servidor MCP tipado para operar también sobre Gatling Enterprise (equipos, paquetes, tests y locations).

En términos de filosofía de diseño, Referencia A prioriza consistencia de salida, guardrails y claridad operativa en generación/validación de scripts k6; Referencia B prioriza integración vertical con ecosistema empresarial (bootstrap, conversión desde JMeter/LoadRunner, despliegue y consulta de infraestructura). Tu plugin ya es fuerte en control de calidad de prompts y output contracts; Gatling destaca en extensibilidad sistémica y capacidades operacionales conectadas a APIs reales.

### 2. Valorización de Prácticas y Análisis Comparativo

| Dimensión | Referencia A — `grafana-k6-plugin` | Referencia B — `gatling-ai-extensions` |
|---|---|---|
| **Arquitectura y Patrones de Diseño** | ✅ Muy buen diseño por capacidades separadas (`k6-plan`, `k6-builder`, `k6-validate`) con contratos estrictos e invariantes cruzados. ⚠️ Acoplamiento alto al runtime conversacional (todo en `SKILL.md`, sin capa programática adicional). | ✅ Modularidad más amplia: skills especializadas + MCP server TypeScript con registro de herramientas por dominio (`teams`, `packages`, `tests`, `locations`). ✅ Extensión del “core engine” vía herramientas tipadas (`zod`) y API client desacoplado. |
| **Integración con IA (Prompting y Contexto)** | ✅ Prompting robusto: flujos adaptativos en rondas, fallback portable, determinismo, políticas de seguridad (`__ENV`, no hardcode). ✅ Muy buen control de coherencia SLA multi-entorno. ⚠️ Sin capa externa para enriquecer contexto con estado real de plataformas. | ✅ Combina prompting con contexto vivo vía MCP (consulta recursos reales de Gatling Enterprise antes de decidir configuración). ✅ Mejor acoplamiento entre decisión IA y datos operativos reales. ⚠️ Gestión explícita de budget de tokens poco visible; depende más de segmentación por skill/tool. |
| **Developer Experience (DX) y Documentación** | ✅ README claro, instalación simple (`npx skills add`), ejemplos accionables y política de lenguaje explícita. ✅ Flujo didáctico “First 5 Minutes”. ⚠️ Menor cobertura de casos enterprise (conversores/migración). | ✅ DX más completa para equipos enterprise: instalación plugin + MCP, demos de conversión, guías de config-as-code y operación CI/IDE. ✅ Cobertura de onboarding y migración heredada (JMeter/LoadRunner). ⚠️ Mayor complejidad inicial (más componentes y prerequisitos). |
| **Calidad de Código y Mantenibilidad** | ✅ Alta mantenibilidad documental: reglas explícitas, secciones determinísticas, referencias locales por skill. ✅ Buen enfoque clean-prompt-engineering. ⚠️ Falta validación automatizada del propio repositorio (sin manifests/tests ejecutables en repo). | ✅ Código tipado (TS), separación en módulos (`apiClient`, `mcpServer`, `config`), manejo de errores base y telemetría. ✅ Mayor observabilidad y crecimiento evolutivo. ⚠️ Superficie técnica más amplia implica mayor costo de mantenimiento. |

### 3. Diagnóstico de mi Plugin (Referencia A)

**Aciertos**
1. Arquitectura por ciclo de vida (plan/build/validate) muy clara y alineada a DX real de performance engineering.
2. Guardrails de seguridad y calidad particularmente sólidos (uso de `__ENV`, prohibición de hardcode de secretos/URLs productivas, invariantes obligatorios).
3. Diseño determinista y contratos de salida consistentes, excelente para reducir variabilidad de LLM en escenarios repetibles.
4. Muy buena gobernanza de coherencia SLA entre ambientes (una decisión técnica correcta que evita falsos “verdes” en dev/staging).

**Anti-patrones o Riesgos**
- Riesgo de escalabilidad funcional: al no tener una capa MCP/API, el skill no puede validar ni enriquecer decisiones con estado real de plataformas externas.
- Riesgo de regresión silenciosa: el repo carece de infraestructura de tests/lint/build ejecutable para validar cambios en instrucciones de skills.
- Riesgo de crecimiento monolítico en `SKILL.md`: al aumentar reglas, puede crecer la complejidad cognitiva y subir la probabilidad de conflictos entre directivas.
- Riesgo de onboarding avanzado: muy bueno para greenfield k6, pero con menor soporte para migraciones legacy (JMeter/LoadRunner) frente a la referencia B.

### 4. Hoja de Ruta de Mejoras (Actionables)

**Quick Wins (bajo esfuerzo, alto impacto)**

1. **Agregar “matriz de decisiones” visible por skill (entrada mínima, fallback, salida esperada).**
   - **Por qué:** reduce ambigüedad de uso y acelera adopción por nuevos contributors/usuarios.
   - **Cómo:** añadir en README una tabla corta por skill con `required inputs`, `failure mode`, `output artifact`.

2. **Publicar playbook de migración desde scripts existentes (k6 legacy / JMeter básico).**
   - **Por qué:** incrementa valor de producto para usuarios que ya tienen activos heredados.
   - **Cómo:** crear un flujo guiado en `k6-plan` con checklist de mapeo de conceptos (escenarios, checks, thresholds, datos).

3. **Formalizar una “contract checklist” de regresión manual para cada cambio en SKILL.md.**
   - **Por qué:** mitiga regresiones sin requerir aún una infraestructura compleja de testing automático.
   - **Cómo:** usar una plantilla simple con 8-10 casos canónicos por skill y expected output sections.

**Mejoras Estructurales (requieren refactorización/cambios de arquitectura)**

1. **Introducir capa MCP opcional para contexto operativo (fase 1: read-only).**
   - **Por qué:** acerca la solución a un modelo “context-aware” como Gatling; mejores recomendaciones al usar datos reales (entornos, ejecuciones, metadatos).
   - **Cómo:** crear un MCP server mínimo para exponer herramientas read-only y consumirlas en skills de build/validate.

2. **Externalizar reglas críticas a artefactos versionados y consumibles por validadores automáticos.**
   - **Por qué:** evita drift entre reglas declaradas y comportamiento esperado; facilita gobernanza técnica.
   - **Cómo:** mover invariantes clave (SLA, seguridad, naming) a archivos de políticas estructuradas (YAML/JSON) y referenciarlas desde SKILL.md.

3. **Implementar pipeline de quality gates para skills (lint semántico + snapshot testing de outputs).**
   - **Por qué:** habilita evolución segura del prompt-engineering sin degradar determinismo ni DX.
   - **Cómo:** definir un set de prompts de control por skill, snapshots esperados y validación en CI para cambios en instrucciones.
