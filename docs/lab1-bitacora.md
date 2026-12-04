# Laboratorio 1 — Bitácora de auditoría de la cadena de suministro

- **Autor/a:** Jorge Morote Moreno
- **Repositorio:** https://github.com/jmorote-debug/reportaudit-lab
- **Sistema operativo:** Ubuntu 24.04 sobre WSL2
- **Versión de Python:** Python 3.12.3

> La bitácora se ha ido completando durante la realización del laboratorio para conservar evidencia de las decisiones, resultados y comprobaciones realizadas.

---

# Parte C — Auditoría manual

Antes de utilizar herramientas automáticas se revisó manualmente el código de ReportAudit siguiendo el recorrido de los datos desde su entrada (*source*) hasta operaciones potencialmente peligrosas (*sink*).

| # | Función / elemento | Línea relevante | Qué sospechas | Dato de entrada (*source*) | Destino peligroso (*sink*) |
|---|---|---:|---|---|---|
| 1 | `buscar_reportes_cliente` | 42 | Posible inyección SQL por concatenar directamente el nombre del cliente en la consulta | `request.args.get("cliente", "")` | `cursor.execute(query)` |
| 2 | `convertir_a_pdf` | 51 | Posible inyección de comandos al construir un comando del sistema con un nombre de archivo controlado por el usuario | `request.args.get("archivo", "")` | `os.system(comando)` |
| 3 | `cargar_configuracion` | 33 | Deserialización YAML insegura mediante `yaml.Loader` | contenido de `config.yaml` | `yaml.load(f, Loader=yaml.Loader)` |
| 4 | `hash_password_legacy` | 57 | Uso de MD5 para generar hashes de contraseñas | `password` | `hashlib.md5(...).hexdigest()` |
| 5 | `NOTIFICATION_API_KEY` / `SMTP_PASSWORD` | 21–22 | Credenciales sensibles escritas directamente en el código fuente | constantes incluidas en el código | repositorio / código fuente |

## Impacto en el negocio

1. **Inyección SQL:** podría permitir acceder a reportes pertenecientes a otros clientes o alterar la consulta realizada sobre la base de datos.

2. **Inyección de comandos:** un atacante podría conseguir que el servidor ejecutase órdenes no previstas con los permisos del proceso.

3. **YAML inseguro:** un archivo de configuración manipulado podría provocar comportamientos no previstos durante su deserialización.

4. **MD5:** las contraseñas protegidas mediante MD5 serían más fáciles de recuperar mediante ataques de diccionario o fuerza bruta, ya que no es un algoritmo adecuado para almacenar contraseñas.

5. **Credenciales en código:** cualquier persona con acceso al repositorio podría obtener las credenciales y utilizarlas contra los servicios asociados.

## Evidencia manual de la inyección SQL

Se realizó una prueba utilizando como cliente:

`o'brien_ltd`

El servicio respondió con:

`HTTP 500 — Internal Server Error`

y en la terminal apareció:

`sqlite3.OperationalError: near "brien_ltd": syntax error`

El apóstrofo introducido por el usuario modifica la sintaxis de la consulta SQL construida mediante concatenación.

Esto demuestra que el dato de entrada alcanza directamente la consulta ejecutada mediante `cursor.execute()` sin parametrización y confirma la sospecha de inyección SQL.

---

# Matriz de detección

Se utiliza ✓ cuando una herramienta detecta el hallazgo y ✗ cuando no lo detecta.

| Hallazgo | Manual (C) | SonarQube for IDE sin conexión (E) | SonarQube for IDE Connected Mode (F) | SonarQube Cloud (G) | CodeQL (G) | Semgrep (H) | Trivy (L) |
|---|---|---|---|---|---|---|---|
| H1 Inyección SQL en `buscar_reportes_cliente` | ✓ | ✗ | ✓ | Detectado | ✓ | ✗ | ✗ |
| H2 Inyección de comandos en `convertir_a_pdf` | ✓ | ✗ | ✓ | Detectado | ✓ | ✗ | ✗ |
| H3 Deserialización YAML insegura en `cargar_configuracion` | ✓ | ✗ | ✗ | ✗ No registrado en los Issues revisados | ✗ | ✓ `python.lang.security.deserialization.avoid-pyyaml-load.avoid-pyyaml-load` | ✗ |
| H4 Hash MD5 en `hash_password_legacy` | ✓ | ✓ `python:S4790` | ✓ `python:S4790` | Detectado | ✓ | ✓ `python.lang.security.insecure-hash-algorithms-md5.insecure-hash-algorithm-md5` / `python.lang.security.audit.md5-used-as-password.md5-used-as-password` | ✗ |
| H5 Clave de API escrita en el código | ✓ | ✗ | ✗ | ✗ No registrado en los Issues revisados | ✗ | ✗ | ✗ |
| H6 Contraseña SMTP escrita en el código | ✓ | ✓ `python:S2068` | ✓ `python:S2068` / `secrets:S7552` | Detectado | ✗ | ✗ | ✗ |

## SonarQube Cloud

- **Organization Key:** `jmorote-debug`
- **Project Key:** `jmorote-debug_reportaudit-lab`

## Conclusión de la matriz

Ninguna herramienta lo encontró todo. La auditoría manual identificó las cinco familias de problemas (H1–H6); cada herramienta cubrió solo una parte:

- CodeQL y SonarQube (Connected Mode / Cloud) encontraron las inyecciones (H1, H2) porque siguen el flujo de datos *source → sink*.
- Semgrep, con sus reglas por patrón, encontró el YAML inseguro (H3) y MD5 (H4), pero no las inyecciones.
- La contraseña SMTP (H6) la detectó SonarQube por el nombre de la variable (`PASSWORD`); la clave de API (H5) solo la detectó la revisión manual.
- Trivy no detectó ningún hallazgo de código ni ningún secreto: no hace SAST, y las dos credenciales no siguen el formato de ningún proveedor conocido (AWS, GitHub, Stripe…). Un escaneo de secretos limpio no demuestra que no haya secretos.

Las herramientas no encontraron nada que no se hubiera visto en la Parte C, pero sí aportaron la regla, la severidad y la línea exacta de cada hallazgo. La conclusión es que se necesitan varias capas (manual + SAST de flujo + SAST de patrones + SCA + secretos).

Hasta este punto ya se observa que ninguna herramienta aislada detecta todos los problemas.

La auditoría manual, SonarQube, CodeQL y Semgrep encuentran conjuntos diferentes de hallazgos, por lo que utilizar varias capas de análisis ofrece una cobertura mayor que depender de una única herramienta.

---

# Backlog del laboratorio

| Issue | Título | PR o evidencia |
|---|---|---|
| #1 | Adopt an international pull request template | PR #14 — cerrado |
| #2 | Run SAST (SonarQube Cloud and CodeQL) on every pull request | PR #15 — cerrado |
| #3 | Block insecure commits with a Semgrep pre-commit hook | PR #16 — cerrado |
| #4 | Enable Dependabot alerts and security updates | PR #17 — configuración realizada; no se observaron alertas abiertas |
| #5 | Remediate the findings of the security audit | PR #20 — fusionado |
| #6 | Upgrade the vulnerable dependencies | PR #21 — fusionado (el PR #22 de Dependabot quedó obsoleto y se cerró) |
| #7 | Publish the audit log and the before/after evidence | [PR #23](https://github.com/jmorote-debug/reportaudit-lab/pull/23) — fusionado; bitácora y evidencias publicadas |
| #8 | Detect ReportAudit credentials in the whole Git history | [PR #24](https://github.com/jmorote-debug/reportaudit-lab/pull/24) — fusionado; regla Gitleaks e historial documentados |
| #9 | Make SCA and secret scanning required checks on main | [PR #25](https://github.com/jmorote-debug/reportaudit-lab/pull/25) — fusionado; cuatro checks obligatorios en main verificados |
| #10 | Publish a security policy and a private vulnerability reporting channel | [SECURITY.md](https://github.com/jmorote-debug/reportaudit-lab/blob/main/SECURITY.md) y GHSA-6cwc-727j-68qq privado — Issue cerrado |
| #11 | Release v1.0.0 with an SBOM and signed provenance | [PR #31](https://github.com/jmorote-debug/reportaudit-lab/pull/31) y [Release v1.0.0](https://github.com/jmorote-debug/reportaudit-lab/releases/tag/v1.0.0) — completado |
| #12 | Measure supply-chain maturity with OpenSSF Scorecard | [PR #32](https://github.com/jmorote-debug/reportaudit-lab/pull/32) y [Scorecard](https://github.com/jmorote-debug/reportaudit-lab/actions/runs/47136406927) — 7,1/10 |
| #13 | Build the CRA evidence index | En curso — expediente CRA y bitácora preparados; pendiente PR, revisión y aprobación |

---

# Parte G — Pipeline de seguridad

Se creó el workflow:

`.github/workflows/cadena-suministro.yml`

El pipeline ejecuta:

- SonarQube Cloud
- CodeQL

en cada Pull Request hacia `main` y en cada `push` a `main`.

Se añadieron además como checks requeridos de la rama `main`:

- `SAST - SonarQube Cloud`
- `SAST - CodeQL`

La configuración se incorporó mediante:

**PR #15 — Run SAST (SonarQube Cloud and CodeQL) on every pull request**

El Pull Request fue revisado y aprobado antes de fusionarse.

---

# Parte H — Semgrep y pre-commit

Se instaló `pre-commit` y se configuró Semgrep como control previo a cada commit.

Se ejecutó:

`pre-commit run --all-files`

Resultado:

`Failed`

Semgrep detectó tres hallazgos bloqueantes.

## Hallazgos

### YAML inseguro

`python.lang.security.deserialization.avoid-pyyaml-load.avoid-pyyaml-load`

### Uso de MD5

`python.lang.security.insecure-hash-algorithms-md5.insecure-hash-algorithm-md5`

### MD5 utilizado para contraseña

`python.lang.security.audit.md5-used-as-password.md5-used-as-password`

Semgrep no detectó en esta configuración:

- inyección SQL;
- inyección de comandos;
- clave de API hardcodeada;
- contraseña SMTP hardcodeada.

## Prueba del guardián

Se realizó una modificación de prueba en:

`app/reporte_auditoria.py`

y se intentó crear un commit.

El hook respondió:

`Failed`

`hook id: semgrep`

`exit code: 1`

El commit no llegó a crearse.

Después de capturar la evidencia se restauró el archivo para no conservar el cambio de prueba.

La configuración de Semgrep fue incorporada mediante:

**PR #16**

---

# Parte I — Dependabot

Se configuró Dependabot mediante:

`.github/dependabot.yml`

La configuración fue incorporada mediante:

**PR #17 — ci: configure Dependabot for pip and github-actions**

Se activaron en GitHub:

- Dependency graph
- Dependabot alerts
- Dependabot security updates
- Grouped security updates

Dependabot está activo y ha reconocido el repositorio y sus dependencias.

También generó actividad automática para GitHub Actions, apareciendo ramas como:

`dependabot/github_actions/actions/checkout-7`

y:

`dependabot/github_actions/SonarSource/sonarqube-scan-action-8`

## Vulnerabilidades

Al comprobar:

`Security → Dependabot → Vulnerabilities`

no aparecieron alertas abiertas.

Resultado observado:

`No open alerts`

No se considera un fallo de configuración, ya que Dependabot está funcionando y reconoce correctamente el repositorio.

La diferencia respecto a Grype se documenta posteriormente en la Parte K.

---

# Parte J — Instalación verificada de herramientas

Se instalaron Syft, Grype y Trivy mediante el script proporcionado en el laboratorio.

Durante la instalación se comparó el hash SHA-256 publicado con el calculado localmente.

En todos los casos se obtuvo:

`OK: integridad verificada`

## Versiones

| Herramienta | Versión instalada |
|---|---:|
| Syft | 1.52.0 |
| Grype | 0.119.0 |
| Trivy | 0.74.0 |

Se comprobó además que la carpeta:

`tools/`

está ignorada por Git y no aparece en `git status`, por lo que los binarios utilizados localmente no se incorporan al repositorio.

---

# Parte K — SBOM y análisis de dependencias

## K.1 — Generación del SBOM

Se ejecutó Syft sobre el proyecto excluyendo:

- `venv/`
- `tools/`

Se generó:

`docs/evidencias/sbom.cyclonedx.json`

Resultado:

- Componentes totales: **13**
- Paquetes Python: **9**
- GitHub Actions: **4**
- Dependencias directas: **2**
- Dependencias Python transitivas/adicionales: **7**

## Dependencias directas

`requirements.in` contiene:

`flask==3.0.0`

`pyyaml==6.0.3`

## Inventario

| Dato | Valor |
|---|---|
| Dependencias directas (`requirements.in`) | 2 |
| Componentes Python en el SBOM | 9 |
| Otros componentes | 4 GitHub Actions |
| Componentes totales | 13 |
| Formato del SBOM | CycloneDX |
| `specVersion` | `1.7` |

## Efecto iceberg

El proyecto declara únicamente dos dependencias directas, pero Syft identifica nueve paquetes Python.

Por tanto existen siete dependencias adicionales o transitivas que no fueron seleccionadas directamente por el equipo.

Esto demuestra el efecto iceberg de dependencias: la superficie de ataque real de un proyecto es mayor que la lista de dependencias declaradas directamente.

---

# K.2 — Análisis del SBOM con Grype

Se ejecutó:

`./tools/grype sbom:docs/evidencias/sbom.cyclonedx.json`

La salida se guardó en:

`docs/evidencias/grype-antes.txt`

Resultado:

- **13 vulnerabilidades**
- **0 Critical**
- **1 High**
- **11 Medium**
- **1 Low**
- **13 fixed**
- **0 not-fixed**
- **0 ignored**

Los paquetes afectados fueron:

- Werkzeug
- Jinja2
- Flask

Esto vuelve a demostrar el efecto iceberg, ya que Werkzeug y Jinja2 son dependencias transitivas de Flask.

---

# K.3 — Triage de vulnerabilidades

A partir de `requirements.txt` se determinó:

- `flask==3.0.0` → dependencia **directa**
- `jinja2==3.1.2` → dependencia **transitiva** (`# via flask`)
- `werkzeug==3.0.1` → dependencia **transitiva** (`# via flask`)

Se revisaron las condiciones de explotación de cada hallazgo y se compararon con el uso real realizado por ReportAudit.

| Paquete | Versión | ¿Directa o transitiva? | CVE / GHSA | Severidad | Corregida en | ¿Explotable en ReportAudit? ¿Por qué? | Decisión |
|---|---:|---|---|---|---:|---|---|
| werkzeug | 3.0.1 | Transitiva (`# via flask`) | CVE-2024-34069 / GHSA-2g68-c3qc-8985 | High | 3.0.3 | No en la configuración actual. Afecta al debugger interactivo de Werkzeug y ReportAudit arranca expresamente con `debug=False`. | Actualizar y documentar mediante VEX |
| werkzeug | 3.0.1 | Transitiva (`# via flask`) | GHSA-q34m-jh98-gwm2 | Medium | 3.0.6 | No en el uso actual. Está relacionado con el procesamiento de `multipart/form-data`; ReportAudit solo expone endpoints GET y no procesa formularios multipart. | Actualizar |
| jinja2 | 3.1.2 | Transitiva (`# via flask`) | CVE-2024-34064 / GHSA-h75v-3vvj-5mfj | Medium | 3.1.4 | No. Afecta al filtro `xmlattr`. ReportAudit no renderiza plantillas Jinja y responde mediante `jsonify()`. | Actualizar |
| jinja2 | 3.1.2 | Transitiva (`# via flask`) | CVE-2024-22195 / GHSA-h5c8-rqwp-cp95 | Medium | 3.1.3 | No. Está relacionado con el uso de `xmlattr` en plantillas. ReportAudit no renderiza plantillas. | Actualizar |
| werkzeug | 3.0.1 | Transitiva (`# via flask`) | CVE-2024-49766 / GHSA-f9vj-2wh5-fj8j | Medium | 3.0.6 | No. Afecta a `safe_join()` en determinadas condiciones. ReportAudit no utiliza `safe_join()` y el laboratorio se ejecuta en Ubuntu/WSL. | Actualizar |
| werkzeug | 3.0.1 | Transitiva (`# via flask`) | CVE-2026-27199 / GHSA-29vq-49wr-vm6x | Medium | 3.1.6 | No en el contexto actual. Afecta a funciones como `safe_join()` / `send_from_directory()`. ReportAudit no las utiliza. | Actualizar |
| jinja2 | 3.1.2 | Transitiva (`# via flask`) | CVE-2024-56326 / GHSA-q2x7-8rv6-6q7h | Medium | 3.1.5 | No. Requiere ejecutar plantillas no confiables en el sandbox de Jinja. ReportAudit no renderiza plantillas y responde mediante `jsonify()`. | Actualizar |
| werkzeug | 3.0.1 | Transitiva (`# via flask`) | CVE-2025-66221 / GHSA-hgf8-39gv-g3f2 | Medium | 3.1.4 | No. Está relacionada con `safe_join()` / `send_from_directory()`, funciones no utilizadas por ReportAudit. | Actualizar |
| jinja2 | 3.1.2 | Transitiva (`# via flask`) | CVE-2025-27516 / GHSA-cpwx-vrp4-4pq7 | Medium | 3.1.6 | No. Requiere controlar contenido de plantillas y utilizar determinadas funciones del sandbox. ReportAudit no ejecuta plantillas controladas por usuarios. | Actualizar |
| werkzeug | 3.0.1 | Transitiva (`# via flask`) | CVE-2026-21860 / GHSA-87hc-h4r5-73f7 | Medium | 3.1.5 | No en el contexto actual. Está relacionada con funciones de gestión de rutas que ReportAudit no utiliza. | Actualizar |
| werkzeug | 3.0.1 | Transitiva (`# via flask`) | GHSA-g6x2-hccm-hh4m | Medium | 3.1.9 | No. Afecta a `safe_join()` en determinadas condiciones. ReportAudit no utiliza esta función. | Actualizar |
| jinja2 | 3.1.2 | Transitiva (`# via flask`) | CVE-2024-56201 / GHSA-gmj6-6f8f-6699 | Medium | 3.1.5 | No. Requiere controlar plantillas Jinja. ReportAudit no permite subir ni ejecutar plantillas Jinja. | Actualizar |
| flask | 3.0.0 | Directa (`# via -r requirements.in`) | CVE-2026-27205 / GHSA-68rp-wp8r-4726 | Low | 3.1.3 | No en la configuración actual. Está relacionada con funciones de sesión y caché. ReportAudit no utiliza `session` ni autenticación mediante cookies. | Actualizar |

## Conclusión del triage

Las 13 vulnerabilidades detectadas por Grype tienen una versión corregida disponible.

Tras revisar las condiciones necesarias para explotar cada una y compararlas con el código de ReportAudit, no se ha identificado ninguna como explotable mediante las rutas de ejecución utilizadas actualmente.

Entre las principales razones se encuentran:

- el debugger interactivo de Werkzeug está desactivado mediante `debug=False`;
- ReportAudit no utiliza `safe_join()` ni `send_from_directory()`;
- no procesa formularios `multipart/form-data`;
- no renderiza plantillas Jinja;
- no acepta plantillas controladas por usuarios;
- las respuestas se construyen mediante `jsonify()`;
- no utiliza sesiones de Flask.

A pesar de ello, se decide actualizar las dependencias vulnerables.

El hecho de que una vulnerabilidad no sea explotable actualmente no significa que siga sin serlo si en el futuro cambia el código o la configuración del servicio.

Además, al existir versiones corregidas y tener un coste de actualización bajo, la actualización continúa siendo la opción recomendable.

---

# Comparación Grype — Dependabot

Grype detectó **13 vulnerabilidades** al analizar el SBOM.

En cambio, al comprobar Dependabot en GitHub no aparecieron alertas abiertas:

`No open alerts`

Esto no significa necesariamente que una de las herramientas funcione incorrectamente.

Cada herramienta puede utilizar distintas fuentes, criterios de correspondencia, bases de datos y momentos de actualización.

El resultado demuestra que utilizar más de una herramienta proporciona mayor visibilidad sobre la cadena de suministro que depender exclusivamente de un único escáner.

---

# K.4 — Documento VEX

Se creó:

`docs/evidencias/reportaudit.openvex.json`

Se seleccionó para documentar:

**CVE-2024-34069 / GHSA-2g68-c3qc-8985**

Componente afectado:

`werkzeug==3.0.1`

PURL:

`pkg:pypi/werkzeug@3.0.1`

Estado:

`not_affected`

Justificación:

`vulnerable_code_not_in_execute_path`

## Justificación

La vulnerabilidad afecta al debugger interactivo de Werkzeug.

ReportAudit inicia Flask mediante:

`debug=False`

en:

`app/servicio.py`

Por tanto, esa ruta vulnerable no está habilitada en la configuración actual de ReportAudit.

A pesar de declararse `not_affected`, se mantiene la decisión de actualizar Werkzeug a una versión corregida porque una futura modificación podría cambiar las condiciones de explotación.

## Validación del VEX

Se ejecutó:

`python -m json.tool docs/evidencias/reportaudit.openvex.json > /dev/null && echo "JSON válido"`

Resultado:

`JSON válido`

Esto confirma que el documento OpenVEX es JSON sintácticamente válido.

---

# Estado actual del laboratorio

Hasta este punto se han completado:

- Auditoría manual
- SonarQube for IDE
- SonarQube Connected Mode
- SonarQube Cloud
- CodeQL
- Protección de `main`
- Pull Request template
- Semgrep mediante pre-commit
- Dependabot
- Instalación verificada de Syft, Grype y Trivy
- Generación del SBOM
- Análisis SCA mediante Grype
- Triage de las 13 vulnerabilidades
- Documento VEX

Completado posteriormente:

- Gitleaks / análisis de secretos: PR #24 y análisis del historial.
- Controles SCA adicionales: PR #25, con pip-audit obligatorio.
- Política de seguridad: SECURITY.md y canal privado de avisos.
- Release y attestations: versión v1.0.0 publicada y verificada.
- OpenSSF Scorecard: ejecución correcta y puntuación de 7,1/10.

En curso:

- Índice final de evidencias CRA: documento preparado en la rama
  `docs/expediente-evidencias`, pendiente de revisión y fusión.

# Parte L — Trivy (dependencias y secretos)

Se ejecutó:

`./tools/trivy fs --scanners vuln,secret --skip-dirs venv --skip-dirs tools .`

La salida se guardó en `docs/evidencias/trivy-antes.txt`.

| Dato | Resultado |
|---|---|
| Archivos analizados | `requirements.txt` (pip) |
| Vulnerabilidades | 13 (0 Critical, 1 High, 11 Medium, 1 Low), todas con versión corregida |
| Secretos | Ninguno detectado |

**Comparación con Grype:** coinciden exactamente: los mismos 13 avisos en los mismos paquetes (werkzeug 3.0.1, jinja2 3.1.2 y flask 3.0.0) y con las mismas versiones corregidas. Grype los muestra con identificador GHSA y Trivy con CVE.

**Secretos:** Trivy no encontró `NOTIFICATION_API_KEY` ni `SMTP_PASSWORD` en `app/reporte_auditoria.py`. Sus detectores buscan formatos de proveedores conocidos y estas credenciales no siguen ninguno. SonarQube sí detectó la contraseña porque se fija en el nombre de la variable.

---

# Parte M — Corrección

## M.1 / M.2 — Correcciones en `app/reporte_auditoria.py` (PR #20)

| Hallazgo | Categoría | Antes | Después |
|---|---|---|---|
| H1 Inyección SQL | SAST | Concatenación de `nombre_cliente` en el SQL | Consulta parametrizada con `?` |
| H2 Inyección de comandos | SAST | `os.system("wkhtmltopdf " + archivo …)` | `subprocess.run([...])` sin shell + lista blanca con `fullmatch` |
| H3 YAML inseguro | SAST | `yaml.load(f, Loader=yaml.Loader)` | `yaml.safe_load(f)` |
| H4 Hash débil | SAST | `hashlib.md5(...)` sin sal | PBKDF2-HMAC-SHA256, sal aleatoria de 16 bytes, 600 000 iteraciones |
| H5/H6 Secretos | Secreto | Constantes en el código + 6 caracteres de la clave en el log | Variables de entorno `REPORTAUDIT_*`; el log solo indica si la clave está configurada. Credenciales declaradas para rotar |

La lista blanca se aplica al valor completo (`fullmatch`) y no solo a `Path(nombre).name`, porque eso aceptaría `../../x.html`.

**Verificación (M.2)** con el servicio arrancado y el navegador:

| Dirección | Antes | Después |
|---|---|---|
| `/reportes?cliente=acme_corp` | 2 reportes | 200 — 2 reportes |
| `/reportes?cliente=o'brien_ltd` | Error 500 | 200 — 1 reporte |
| `/convertir?archivo=informe.html` | 200 | 200 |
| `/convertir?archivo=informe final.html` | 200 | 400 (fuera de la lista blanca) |

`pre-commit run --all-files` → **Passed**, y el commit se aceptó sin `--no-verify`.

## M.3 / M.4 — Pull Request y pipeline

- PR #20 aprobado por el compañero revisor y fusionado.
- Los checks obligatorios `SAST - SonarQube Cloud` y `SAST - CodeQL` pasaron en verde.
- El token `SONAR_TOKEN` había caducado (HTTP 403 en el escáner). Se generó uno nuevo y se guardó en los secretos de Actions y de Dependabot.
- El check "SonarCloud Code Analysis" (Quality Gate) falló por **0 % de cobertura en código nuevo (mínimo 80 %)**: el proyecto no tiene tests. No es un hallazgo de seguridad y no es un check obligatorio de `main`.

## M.5 — Dependencias (PR #21)

La actualización se hizo con un PR propio (#21): Dependabot llegó a abrir después el PR #22 (grupo `parches-de-seguridad`), que se cerró sin fusionar porque #21 ya había subido esas versiones. Cambio aplicado: `flask==3.1.3` en `requirements.in` y `pip-compile --upgrade`. Versiones resultantes: werkzeug 3.1.9, jinja2 3.1.6, flask 3.1.3, blinker 1.9.0, itsdangerous 2.2.0, click 8.5.1 y markupsafe 3.0.4.

---

## Parte N — Antes y después

**Evidencias del después** en `docs/evidencias/`: `sbom-despues.cyclonedx.json`, `grype-despues.txt` (0 vulnerabilidades) y `trivy-despues.txt` (0 vulnerabilidades, 0 secretos).


| Medida | Antes | Después |
|---|---|---|
| Hallazgos de Semgrep en `app/` | 3 | 0 (`pre-commit run --all-files` → Passed) |
| Alertas abiertas de CodeQL (Security → Code scanning) | 4 | 0 (4 cerradas como *Fixed*) |
| Vulnerabilidades en SonarQube Cloud (rama main) | 6 | 1 |
| Security Hotspots por revisar en SonarQube Cloud | ver panel | 0 |
| Vulnerabilidades de Trivy (`requirements.txt`) | 13 | 0 |
| Vulnerabilidades de Grype sobre el SBOM | 13 | 0 |
| Alertas abiertas de Dependabot | 0 (`No open alerts`) | 0 |

---

## Preguntas de comprobación (Sección 7 de la guía)

1. **Windows / Ubuntu / GitHub.** En Windows viven VS Code (el programa), el navegador, la descarga del zip y el Word de capturas. En Ubuntu (WSL2) vive todo el proyecto: `~/reportaudit-lab`, Python y su `venv`, Git, pre-commit/Semgrep, Syft, Grype y Trivy. En GitHub viven el repositorio remoto, los PRs, la protección de `main`, los secretos, GitHub Actions, CodeQL y Dependabot. Se trabaja en Ubuntu porque las herramientas y los runners de GitHub Actions son Linux: lo que funciona en mi terminal funciona igual en el pipeline.

2. **Directa vs transitiva.** Una directa la elige el equipo (`requirements.in`: `flask` y `pyyaml`, marcadas `# via -r requirements.in`). Una transitiva llega arrastrada por otra: `werkzeug` aparece en `requirements.txt` con `# via flask` y en `sbom.cyclonedx.json` como `pkg:pypi/werkzeug@3.0.1` sin que nadie la pidiera. Con 2 directas hay 9 paquetes Python en el SBOM, y la vulnerabilidad High estaba en una transitiva.

3. **Source y sink.** El *source* es el punto por donde entra un dato controlado por el usuario y el *sink* la operación peligrosa a la que llega. Ejemplo: `request.args.get("cliente")` en `app/servicio.py:41` (source) → `buscar_reportes_cliente(cliente)` → `cursor.execute(query)` en `app/reporte_auditoria.py:42` (sink), sin pasar por ningún filtro.

4. **o'brien_ltd.** El apóstrofo cerraba el literal de texto que abría la consulta concatenada, y el resto (`brien_ltd'`) quedaba como SQL inválido → `sqlite3.OperationalError: near "brien_ltd"` y HTTP 500. Si un carácter del usuario cambia la sintaxis de la consulta, el usuario puede escribir SQL: eso es una inyección SQL. Con la consulta parametrizada devuelve 1 reporte.

5. **Semgrep.** Actúa en mi máquina antes del commit, así que el código inseguro ni siquiera llega al repositorio ni al PR, con un ciclo de respuesta de segundos. SonarQube Cloud y CodeQL actúan después, en el pipeline. Pero solo no basta: se puede saltar con `--no-verify` o no tenerlo instalado, solo corre donde alguien lo activó, y sus reglas por patrón no siguieron el flujo de datos (no detectó las inyecciones). Por eso los checks obligatorios del pipeline son la barrera real.

6. **Distintos resultados.** No es un error: cada motor usa una técnica distinta. CodeQL y SonarQube hacen análisis de flujo (*taint*) y encontraron H1/H2; Semgrep usa reglas por patrón y encontró YAML y MD5; SonarQube detecta secretos por el nombre de la variable (H6); Trivy hace SCA y secretos por formato de proveedor, y no vio ni el código ni las credenciales. La matriz demuestra que ninguna cubre todo y que se necesitan varias capas.

7. **Alertas que no se cierran entre sí.** Cada alerta se cierra cuando desaparece la causa que analiza su propia herramienta. CodeQL analiza el código fuente: mi PR #20 cambió el código y sus alertas pasaron a *Fixed*. Dependabot analiza el manifiesto de dependencias: solo se resuelve cambiando versiones en `requirements.txt` (PR #21). Son categorías distintas (SAST vs SCA) con correcciones distintas. En este repositorio Dependabot no mostró alertas; la parte SCA se verificó con Grype y Trivy.

8. **Borrar vs corregir un secreto.** Borrarlo del código solo lo quita de la versión actual: sigue en el historial de Git, en los clones y en los forks, así que cualquiera puede recuperarlo. Corregirlo de verdad es **rotar** la credencial en el proveedor (la antigua deja de servir) y sacar la nueva del código, a una variable de entorno o un gestor de secretos.

9. **VEX.** Ignorar una alerta no deja rastro: nadie sabe quién la descartó, cuándo ni por qué, y vuelve a aparecer. Un VEX es un documento estándar y legible por máquinas que registra la decisión (qué CVE, qué componente exacto por su purl, estado, justificación, quién y cuándo), y que un revisor o un escáner puede comprobar. El mío declara `CVE-2024-34069` en `pkg:pypi/werkzeug@3.0.1` como `not_affected` / `vulnerable_code_not_in_execute_path`, porque solo afecta al depurador de Werkzeug y `app/servicio.py:64` arranca con `debug=False`. Aun así se actualizó Werkzeug.

10. **Instalador de herramientas.** Descarga una versión fija y revisada de cada herramienta, calcula su SHA-256 y lo compara con el archivo oficial de sumas; si no coinciden, no instala nada. Eso detecta una descarga corrupta o alterada por el camino. No puede garantizar que la publicación oficial sea legítima: en el caso Trivy de 2026 los atacantes controlaban las etiquetas de la publicación, y una suma publicada por el atacante coincidiría con el binario malicioso. Para eso hacen falta firmas y procedencia verificables (Sigstore / attestations) y fijar versiones revisadas.

11. **Código limpio, historial no.** `gitleaks dir app` analiza los archivos tal como están hoy, y la Parte M ya sacó las credenciales. `gitleaks git .` recorre los 11 commits, y en el de importación (`946d9e4`) siguen escritas. Lo que cierra el riesgo de verdad es **rotarlas** en sus proveedores, porque así los valores del historial ya no sirven. Reescribir el historial no basta en un repositorio público: ya puede haber clones y forks.
12. **Ratchet.** Si en la Parte G se hubiera exigido pip-audit, ningún PR (ni el de Semgrep ni el de Dependabot) se habría podido fusionar, porque las dependencias tenían 13 vulnerabilidades. Primero se lleva el sistema al nivel deseado (PRs #20 y #21: 0 vulnerabilidades) y solo después se prohíbe retroceder (PR #25 + protección de `main`). El PR de prueba con werkzeug 3.0.1 demostró que ya no se puede volver atrás.
13. **Alerta de Dependabot vs check obligatorio.** Una alerta de Dependabot informa y propone un PR de corrección, pero no impide fusionar nada. `SCA - pip-audit` es un check obligatorio de `main`: si un PR introduce una dependencia vulnerable, ese PR no se puede fusionar.
14. **Huellas vs firma.** `sha256sum -c` solo demuestra que el archivo coincide con `SHA256SUMS`, pero quien pueda cambiar el paquete en la Release también puede cambiar ese archivo. `gh attestation verify` comprueba una firma Sigstore emitida a la identidad OIDC de mi workflow (`publicar-version.yml`, en `jmorote-debug/reportaudit-lab`, desde `refs/tags/v1.0.0`) y registrada en un log público de transparencia. Un atacante no puede generarla, así que `alterado.tar.gz` no verifica aunque recalcule las huellas.
15. **Divulgación privada y SECURITY.md.** Un investigador debe utilizar el canal privado porque un Issue público expondría los detalles de la vulnerabilidad antes de que el responsable pudiera investigarla o corregirla. `SECURITY.md` indica las versiones soportadas y el procedimiento para notificar problemas de seguridad. En mi repositorio se activó Private Vulnerability Reporting y `santiloc` notificó la antigua inyección SQL de `/reportes`. Acepté el informe `GHSA-6cwc-727j-68qq`, documenté las versiones afectadas y corregidas, la severidad y CWE-89, y agradecí el aviso. El GHSA permanece como borrador privado, sin publicar ni solicitar un CVE.
16. **Interpretación de Maintained.** Un 0 en `Maintained` no demuestra que ReportAudit tenga una vulnerabilidad. Scorecard intenta valorar la continuidad del mantenimiento a partir de la actividad histórica, pero mi repositorio es demasiado reciente para disponer de los 90 días de historial que utiliza esta comprobación. Por tanto, esa puntuación refleja una limitación del contexto y de los datos disponibles, no necesariamente una falta de seguridad. He aprendido que las métricas deben interpretarse junto con su explicación: una nota alta no garantiza que el código sea seguro y una baja no siempre identifica un riesgo explotable. El workflow de Scorecard se ejecutó correctamente, pero eso tampoco significa que todos sus checks obtuvieran buena nota.
17. **De la teoría de la Práctica 2 a la evidencia real.** En la pregunta B5 de la Práctica 2 relacionábamos los requisitos del Anexo I de la CRA con prácticas y herramientas de seguridad. En este laboratorio ya puedo aportar pruebas verificables: análisis SAST y SCA en GitHub Actions, correcciones revisadas mediante Pull Requests, SBOM CycloneDX, resultados de Grype y Trivy, documento VEX, política `SECURITY.md`, canal privado de vulnerabilidades y Release v1.0.0 con huellas y atestaciones Sigstore. El expediente CRA reúne doce filas con enlaces y procedimientos de comprobación para terceros. Sin embargo, este trabajo todavía no incluye una evaluación de riesgos formal, la documentación técnica completa del Anexo VII, una declaración UE de conformidad ni el marcado CE. Por eso el expediente reúne evidencias técnicas, pero no equivale a una declaración de conformidad con la CRA.

## Estado del backlog

El estado de los trece Issues y sus evidencias se encuentra en la tabla «Backlog del laboratorio» al inicio de esta bitácora.

---

## Bloque final — Publicar y demostrar (Partes O–T)

### O. Secretos en el historial (Gitleaks)

Gitleaks 8.30.1 se instaló a mano comprobando su SHA-256 contra la lista oficial (`gitleaks_8.30.1_linux_x64.tar.gz: OK`).

| Escaneo | Comando | N.º de hallazgos | Commit(s) donde aparecen |
|---|---|---|---|
| Código actual, reglas por defecto | `gitleaks dir app` | 0 | — |
| Historial, reglas por defecto | `gitleaks git .` | 1 (`generic-api-key`, solo `NOTIFICATION_API_KEY`) | `946d9e4` (importación), línea 21 |
| Historial, con regla propia | `gitleaks git . -c .gitleaks.toml` | 2 (`reportaudit-hardcoded-credential`) | `946d9e4`, líneas 21 y 22 |
| Historial, tras .gitleaksignore | `gitleaks git . -c .gitleaks.toml` | 0 | — |

**¿Por qué el código actual está limpio y el historial no?** La Parte M creó un commit nuevo en el que las credenciales ya no están, pero el commit de importación `946d9e4` sigue existiendo en GitHub, en cada clon y en cada fork, y cualquiera puede verlo con `git log -p`. Las reglas por defecto solo vieron la clave de API (por su entropía); la contraseña SMTP no sigue ningún formato conocido, por eso hizo falta una regla propia.

**¿Qué medida de la Parte M cierra el riesgo?** La **rotación** de las credenciales: los valores del historial dejan de servir. Mover los valores a variables de entorno evita que vuelvan a entrar, pero no cierra el riesgo de los que ya se publicaron. Borrar la línea no basta.

**`.gitleaksignore` frente a desactivar la regla:** cada línea apunta a un hallazgo concreto (`commit:archivo:regla:línea`) de una credencial ya rotada, y el motivo queda revisado en el PR #24. La regla sigue activa: cualquier secreto nuevo, incluso en el mismo archivo, hace fallar el análisis.

### P. Puertas obligatorias en main

| Check | ¿Exigido en main? | Resultado en el PR de prueba (test/puerta-sca) |
|---|---|---|
| SAST - SonarQube Cloud | Sí | ✓ verde |
| SAST - CodeQL | Sí | ✓ verde |
| SCA - pip-audit | Sí | ✗ rojo (werkzeug 3.1.3: 7 vulnerabilidades) |
| Secretos - Gitleaks | Sí | ✓ verde |

- Los dos jobs nuevos se añadieron en el PR #25, con permisos de solo lectura y versiones fijadas (`pypa/gh-action-pip-audit@v1.1.0` y Gitleaks `8.30.1`).
- **Secret scanning** y **push protection** activados (`enabled`).
- PR #26: no llegó a ejecutar el pipeline por una caída de GitHub.
- PR #27 (werkzeug 3.0.1): `SCA - pip-audit` salió en rojo, pero **por un motivo equivocado**: la entrada `disable-pip` no existe en `gh-action-pip-audit@v1.1.0` (*Unexpected input(s) 'disable-pip'*), así que la acción intentó instalar las dependencias y pip falló porque flask 3.1.3 exige werkzeug ≥ 3.1. Un check en rojo no demuestra nada si no se lee por qué falla.
- PR #29 (werkzeug 3.1.3, compatible con flask pero vulnerable): `SCA - pip-audit` → **Found 7 known vulnerabilities in 1 package** (PYSEC-2026-2046, PYSEC-2026-2044, PYSEC-2026-2320, PYSEC-2026-4312…, corregidas entre 3.1.4 y 3.1.9). La puerta funciona. Se cerró sin fusionar.
- PR #28: quita la entrada `disable-pip` no soportada del workflow.
- El check "SonarCloud Code Analysis" (Quality Gate) sigue fallando por falta de cobertura de tests; no es un check obligatorio.

### Q. Divulgación coordinada (simulacro)

- Informe recibido de (usuario de GitHub):
- Identificador del borrador de aviso (GHSA-…):
- Severidad y vector CVSS:
- CWE:
- Versiones afectadas / versión corregida:

### R. Versión 1.0.0 verificable

| Comprobación | Comando | Resultado |
|---|---|---|
| Huellas SHA-256 | `sha256sum -c SHA256SUMS` | OK — `reportaudit-1.0.0.tar.gz: OK`, `reportaudit-sbom.cdx.json: OK` |
| Procedencia (SLSA) | `gh attestation verify reportaudit-1.0.0.tar.gz --repo jmorote-debug/reportaudit-lab` | Verification succeeded! (workflow `publicar-version.yml`, `refs/tags/v1.0.0`) |
| SBOM atestado | `gh attestation verify … --predicate-type https://cyclonedx.org/bom` | Verification succeeded! (predicado CycloneDX) |
| Archivo alterado | `gh attestation verify alterado.tar.gz --repo jmorote-debug/reportaudit-lab` | Falla: la huella es completamente distinta y ninguna atestación corresponde a ese archivo |


Release: https://github.com/jmorote-debug/reportaudit-lab/releases/tag/v1.0.0 — `reportaudit-1.0.0.tar.gz`, `reportaudit-sbom.cdx.json`, `SHA256SUMS`, `reportaudit-provenance.sigstore.json`, `reportaudit-sbom.sigstore.json`. Salida completa en `docs/evidencias/verificacion-v1.0.0.txt`.

**Qué detecta cada comprobación:**
- **Huellas SHA-256:** una descarga incompleta o corrupta. Si un atacante cambia el paquete **y** también `SHA256SUMS`, no lo detecta.
- **Procedencia (SLSA):** un paquete sustituido o modificado aunque se hayan cambiado las huellas, porque el atacante no puede falsificar la firma Sigstore de mi workflow. Demuestra qué workflow, qué repositorio y qué etiqueta lo construyeron.
- **SBOM atestado:** un SBOM cambiado o que no corresponde a ese paquete exacto.
- **Lo que ninguna detecta:** que el código del propio commit etiquetado sea malicioso o vulnerable, o que alguien haya comprometido el workflow o el repositorio. En ese caso la procedencia es "correcta": dice la verdad sobre un build malo. Eso solo lo frenan los checks de cada PR, la revisión humana y la protección de `main`.

### S. Madurez (OpenSSF Scorecard)

| Check | Puntuación (0–10) | Qué la explica |
|---|---|---|
| Puntuación global | **7,1** | Resultado de OpenSSF Scorecard v5.5.0, ejecución del 03/12/2026 |
| Pinned-Dependencies | 0 | Las acciones de GitHub usan etiquetas en lugar de hashes de commit |
| Maintained | 0 | El repositorio tiene menos de 90 días de antigüedad |
| License | 0 | Scorecard no detecta un archivo de licencia |
| Fuzzing | 0 | No se han integrado herramientas de fuzzing |
| CII-Best-Practices | 0 | No se ha solicitado una insignia OpenSSF Best Practices |


**Observaciones:** `Contributors` también obtiene 0, por no detectarse organizaciones contribuyentes. `Signed-Releases` obtiene 8/10, al reconocer un artefacto firmado de la versión 1.0.0. `Branch-Protection` y `Packaging` figuran como no evaluables (-1), no como puntuaciones de seguridad. La ejecución puede comprobarse en [GitHub Actions](https://github.com/jmorote-debug/reportaudit-lab/actions/runs/47136406927).


### T. Expediente de evidencias

Ver `docs/cra/expediente-evidencias.md`.

Compara el expediente con tu respuesta B5 de la Práctica 2: ¿qué evidencia imaginaste que ahora
existe de verdad, y cuál sigue sin existir?
