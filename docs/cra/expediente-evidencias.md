# Expediente de evidencias — ReportAudit 1.0.0

- Repositorio: https://github.com/jmorote-debug/reportaudit-lab
- Versión: v1.0.0
- Fecha: 2026-12-03
- Responsable: Jorge Morote Moreno

> Índice de evidencias frente a la Cyber Resilience Act
> (Reglamento UE 2024/2847).
>
> Este expediente no constituye una declaración UE de conformidad.
> Recoge las medidas implementadas y las evidencias disponibles
> para comprobarlas.

## Matriz de evidencias

| # | Requisito | Referencia | Evidencia en ReportAudit | Enlace | Cómo lo verifica un tercero |
|---|---|---|---|---|---|
| 1 | Sin vulnerabilidades explotables conocidas al publicar | Anexo I, Parte I, 2.a | Análisis SAST y SCA, informes finales de Grype y Trivy y documento VEX | [Pipeline](https://github.com/jmorote-debug/reportaudit-lab/actions/workflows/cadena-suministro.yml), [Grype](https://github.com/jmorote-debug/reportaudit-lab/blob/main/docs/evidencias/grype-despues.txt), [Trivy](https://github.com/jmorote-debug/reportaudit-lab/blob/main/docs/evidencias/trivy-despues.txt), [VEX](https://github.com/jmorote-debug/reportaudit-lab/blob/main/docs/evidencias/reportaudit.openvex.json) | Abrir los informes posteriores a la corrección, comprobar los hallazgos y revisar las justificaciones del VEX. Un escaneo limpio no demuestra ausencia absoluta de vulnerabilidades |
| 2 | Configuración segura por defecto | Anexo I, Parte I, 2.b | PR de auditoría con correcciones de SQL, YAML y credenciales | [PR #20](https://github.com/jmorote-debug/reportaudit-lab/pull/20) | Abrir Files changed y comprobar las consultas parametrizadas, el uso de yaml.safe_load y la retirada de credenciales del código. Revisar también los Security Hotspots en SonarQube |
| 3 | Protección frente a accesos no autorizados | Anexo I, Parte I, 2.d | Credenciales fuera del código, regla de Gitleaks y configuración de seguridad de GitHub | [PR #20](https://github.com/jmorote-debug/reportaudit-lab/pull/20), [Gitleaks](https://github.com/jmorote-debug/reportaudit-lab/blob/main/.gitleaks.toml) | Comprobar el código corregido y la regla de detección. El propietario debe confirmar en Security que push protection está activado |
| 4 | Identificar y documentar los componentes mediante SBOM | Anexo I, Parte II, 1 | SBOM CycloneDX publicado con la versión 1.0.0 y atestación de procedencia | [Release v1.0.0](https://github.com/jmorote-debug/reportaudit-lab/releases/tag/v1.0.0) | Descargar reportaudit-sbom.cdx.json y su archivo .sigstore.json; comprobar que corresponden a la versión publicada |
| 5 | Corregir vulnerabilidades sin demora | Anexo I, Parte II, 2 | Dependabot configurado, dependencias corregidas y puerta SCA | [Dependabot](https://github.com/jmorote-debug/reportaudit-lab/blob/main/.github/dependabot.yml), [PR #21](https://github.com/jmorote-debug/reportaudit-lab/pull/21) | Revisar las versiones cambiadas en el PR y comprobar que el job SCA - pip-audit se ejecuta correctamente |
| 6 | Pruebas y revisiones periódicas | Anexo I, Parte II, 3 | Pipeline en cada PR y análisis OpenSSF Scorecard | [Pipeline](https://github.com/jmorote-debug/reportaudit-lab/blob/main/.github/workflows/cadena-suministro.yml), [Scorecard](https://github.com/jmorote-debug/reportaudit-lab/actions/runs/47136406927) | Revisar los disparadores del workflow y abrir la ejecución correcta de Scorecard |
| 7 | Información sobre vulnerabilidades corregidas | Anexo I, Parte II, 4 | Borrador privado del aviso de seguridad del simulacro de divulgación coordinada | [Borrador privado GHSA-6cwc-727j-68qq](https://github.com/jmorote-debug/reportaudit-lab/security/advisories/GHSA-6cwc-727j-68qq) | Un colaborador autorizado debe comprobar que existe un borrador no publicado con CVSS, CWE-89, versiones afectadas y créditos. La evidencia es privada |
| 8 | Política de divulgación coordinada | Anexo I, Parte II, 5 | Política SECURITY.md y canal de notificación privada | [SECURITY.md](https://github.com/jmorote-debug/reportaudit-lab/blob/main/SECURITY.md) | Leer Reporting a vulnerability y comprobar que GitHub permite iniciar una notificación privada |
| 9 | Dirección de contacto para vulnerabilidades | Anexo I, Parte II, 6 | Canal Report a vulnerability documentado en SECURITY.md | [Canal de reporte](https://github.com/jmorote-debug/reportaudit-lab/security/advisories/new) | Abrir el enlace de notificación y comprobar que se accede al formulario privado, sin crear un Issue público |
| 10 | Distribución segura de actualizaciones | Anexo I, Parte II, 7 | Release con SHA256SUMS, SBOM y procedencia Sigstore | [Release v1.0.0](https://github.com/jmorote-debug/reportaudit-lab/releases/tag/v1.0.0) | Descargar los artefactos, ejecutar sha256sum -c SHA256SUMS y verificar la procedencia mediante gh attestation verify |
| 11 | Período de soporte declarado | Artículo 13.8 | Tabla Supported versions de SECURITY.md | [SECURITY.md](https://github.com/jmorote-debug/reportaudit-lab/blob/main/SECURITY.md) | Comprobar que la versión 1.x está soportada hasta 2031-12-31 y que las anteriores no lo están |
| 12 | Trazabilidad de cambios mediante Issues y PRs revisados | Buena práctica, no requisito literal | Issues enlazados, PRs revisados y protección de main | [PR #14](https://github.com/jmorote-debug/reportaudit-lab/pull/14), [PR #20](https://github.com/jmorote-debug/reportaudit-lab/pull/20), [Milestones](https://github.com/jmorote-debug/reportaudit-lab/milestones) | Revisar las aprobaciones, los Issues enlazados y los checks obligatorios. Comprobar que el milestone alcanza el 100 % al cerrar la práctica |

## Comprobaciones pendientes antes de cerrar el expediente

- [x] Push protection activado, verificado mediante GitHub API.
- [x] Borrador privado GHSA-6cwc-727j-68qq confirmado en estado draft.
- [x] Private Vulnerability Reporting activado y probado.
- [x] Revisados los Issues de SonarQube Cloud: cinco corregidos y dos abiertos. La alerta High sobre CSRF en `app/servicio.py:25` se ha analizado: Flask no desactiva CSRF explícitamente, pero `/convertir` realiza una operación con efectos laterales mediante GET. Su riesgo requiere seguimiento; no se ha descartado como falso positivo. Pendiente comprobar por separado los Security Hotspots que pudiera mostrar SonarQube.
- [x] Enlaces públicos comprobados y GHSA privado confirmado.
- [ ] Revisión externa: el compañero abrirá al menos cinco enlaces y ejecutará un comando de verificación en el PR.
- [x] Cuatro checks obligatorios en main y una aprobación requerida.
- Completar y cerrar el milestone del laboratorio.

## Límites del expediente

Este documento no incluye una evaluación de riesgos completa,
la documentación técnica íntegra del Anexo VII,
una declaración UE de conformidad ni el marcado CE.

La existencia de análisis automáticos, controles y evidencias
no demuestra por sí sola conformidad normativa completa.
