# 🚀 Sistema de Analisis de Rendimiento de Software

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)](#requisitos)
[![Status](https://img.shields.io/badge/Estado-Activo-brightgreen)](#roadmap)
[![Reporte](https://img.shields.io/badge/Salida-Markdown-blueviolet)](#reporte-markdown)

Analizador integral para logs HTTP pensado como ejercicio completo de funciones, lambdas y manejo de alcance en Python. El proyecto implementa una herramienta CLI capaz de procesar archivos con miles de lineas, calcular metricas de rendimiento, clasificar alertas por umbrales configurables y producir un reporte Markdown listo para compartir.

---

## Tabla de contenidos
- [Highlights](#highlights)
- [Arquitectura del proyecto](#arquitectura-del-proyecto)
- [Pipeline de datos](#pipeline-de-datos)
- [Requisitos](#requisitos)
- [Guia rapida](#guia-rapida)
- [CLI y opciones disponibles](#cli-y-opciones-disponibles)
- [Funciones y expresiones lambda](#funciones-y-expresiones-lambda)
- [Metricas calculadas](#metricas-calculadas)
- [Reporte Markdown](#reporte-markdown)
- [Ejemplo de ejecucion](#ejemplo-de-ejecucion)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Extensiones sugeridas](#extensiones-sugeridas)
- [Roadmap](#roadmap)
- [Contribuir](#contribuir)
- [Licencia](#licencia)

---

## Highlights
- Procesamiento completo de logs con manejo de errores y lineas ruidosas.
- Uso deliberado de al menos cinco expresiones lambda en filtros, mapeos, ordenamientos y reducciones.
- Closure `crear_contador_alertas` como ejemplo didactico de estado persistente y uso de `nonlocal`.
- Reporte Markdown enriquecido con percentiles, distribucion de codigos HTTP y top de endpoints lentos.
- Demostracion integrada sobre mutabilidad en Python para comparar objetos mutables vs inmutables.
- CLI configurable para personalizar rutas de log, plantilla y salida sin modificar el codigo fuente.

---

## Arquitectura del proyecto

```mermaid
graph TD
    A[logs_ejemplo.txt] -->|cargar_lineas_log| B(filtrar_lineas_relevantes)
    B -->|parsear_log| C[Entradas normalizadas]
    C --> D[analizar_metricas]
    D -->|metricas agregadas| E{generar_reporte}
    D --> F[imprimir_resumen]
    E --> G[reporte_rendimiento.md]
    F --> H[Salida en consola]
    D --> I[crear_contador_alertas]
```

- **analizador_rendimiento.py** actua como modulo principal y CLI.
- Integraciones con `statistics`, `functools.reduce`, `datetime` y colecciones de Python estandar.
- Plantilla Markdown desacoplada en `plantilla_reporte.md` para personalizar estilo sin tocar el codigo.

---

## Pipeline de datos

1. **Carga**: se leen todas las lineas del log (`cargar_lineas_log`).
2. **Depuracion**: se descartan lineas vacias o comentadas via `filter(lambda ...)`.
3. **Parsing**: `parsear_log` crea diccionarios con timestamp, endpoint, metodo y tiempo de respuesta.
4. **Procesamiento**: lambdas y closures calculan metricas, tasas de error y distribuciones.
5. **Reportes**: se imprime un resumen en consola y se rellena la plantilla Markdown.

```mermaid
sequenceDiagram
    participant CLI
    participant Parser
    participant Metricas
    participant Reporte
    CLI->>Parser: abrir log, limpiar, parsear
    Parser-->>Metricas: lista de entradas validas
    Metricas->>Metricas: lambdas + closure de alertas
    Metricas-->>Reporte: contexto con estadisticas
    Reporte->>CLI: archivo reporte_rendimiento.md
```

---

## Requisitos
- Python 3.8 o superior (probado con 3.12).
- Sin dependencias externas: `argparse`, `statistics`, `datetime`, `functools`, `collections`, `pathlib`.
- Archivos presentes en el directorio de trabajo:
  - `analizador_rendimiento.py`
  - `logs_ejemplo.txt` (o tu log equivalente)
  - `plantilla_reporte.md`

---

## Guia rapida

```bash
git clone https://github.com/DavidCreat/analizador_rendimiento.git
cd proyecto
python analizador_rendimiento.py
```

### Personalizar rutas
```bash
python analizador_rendimiento.py \
  --log rutas/mi_log.txt \
  --template docs/plantilla_avanzada.md \
  --output informes/reporte_rendimiento.md
```

### Omitir la demostracion de mutabilidad
```bash
python analizador_rendimiento.py --omitir-demostracion
```

---

## CLI y opciones disponibles

| Opcion | Descripcion | Valor por defecto |
|--------|-------------|-------------------|
| `--log` | Ruta al archivo con los registros HTTP. | `logs_ejemplo.txt` |
| `--template` | Plantilla Markdown que se rellenara con metricas. | `plantilla_reporte.md` |
| `--output` | Destino del reporte generado. | `reporte_rendimiento.md` |
| `--omitir-demostracion` | Desactiva la seccion que explica mutabilidad. | `False` |

Las rutas se resuelven de forma relativa al directorio desde donde se ejecuta el comando. Se recomienda trabajar desde la raiz del repositorio.

---

## Funciones y expresiones lambda

| Tipo | Nombre / Uso | Detalle |
|------|---------------|---------|
| Funcion | `cargar_lineas_log` | Lee el archivo completo con manejo de encoding UTF-8. |
| Funcion | `filtrar_lineas_relevantes` | Encadena `filter(lambda ...)` para limpiar ruido. |
| Funcion | `parsear_log` | Convierte cada linea en un diccionario rico en metadatos. |
| Funcion | `calcular_percentiles` | Aplica interpolacion lineal sobre tiempos ordenados. |
| Funcion | `clasificar_rendimiento` | Usa `UMBRALES` globales para etiquetar tiempos. |
| Closure | `crear_contador_alertas` | Conserva estado via `nonlocal` y expone `get_counts`. |
| Lambda 1 | Filtrado de lineas vacias/comentadas. |
| Lambda 2 | Filtrado de respuestas con error (`filter(lambda e: e["codigo_estado"] >= 400)`). |
| Lambda 3 | Ordenamiento por tiempos (`sorted(..., key=lambda e: e["tiempo_respuesta"])`). |
| Lambda 4 | Mapeo a timestamps legibles (`map(lambda unix: ...)`). |
| Lambda 5 | Reduccion de tiempos (`reduce(lambda acumulado, valor: ...)`). |

Total: 11 funciones documentadas y 5 expresiones lambda representativas.

---

## Metricas calculadas
- Total de solicitudes y tasa de error.
- Percentiles 50/90/95/99 de tiempos exitosos (ms).
- Tiempo promedio, maximo y minimo.
- Distribucion de codigos HTTP (familias 2xx, 3xx, 4xx, 5xx).
- Conteo de alertas por categoria (`rapida`, `normal`, `lenta`, `critica`).
- Top 10 endpoints mas lentos por tiempo promedio.
- Transformacion de timestamps a formato legible.

```mermaid
pie showData
    titulo Distribucion HTTP (ejemplo)
    "2xx Exitosas" : 4
    "5xx Errores" : 1
```

---

## Reporte Markdown
El archivo `reporte_rendimiento.md` se genera a partir de `plantilla_reporte.md`. El motor reemplaza marcadores como `[TOTAL]`, `[PROMEDIO]`, `[DETALLES POR ENDPOINT]` y agrega una seccion adicional con:

- Percentiles calculados.
- Distribucion de codigos HTTP.
- Conteo de alertas.
- Tasa de error global.

El contenido puede integrarse directamente en wikis, correos o sistemas de documentacion.

---

## Ejemplo de ejecucion

```bash
$ python analizador_rendimiento.py --omitir-demostracion
Total de solicitudes procesadas: 5
Solicitudes con error: 1
Tasa de error: 20.00%

--- Estadisticas de tiempos de respuesta (exitosas) ---
Promedio: 0.117 ms
Maximo: 0.234 ms
Minimo: 0.045 ms
Percentiles: {50: 0.095, 90: 0.2007, 95: 0.21735, 99: 0.23067}

--- Distribucion de codigos HTTP ---
2xx: 4
5xx: 1

--- Top 10 endpoints mas lentos ---
/api/users/123: 0.234 ms
/api/login: 0.123 ms
/api/products: 0.067 ms
/api/users: 0.045 ms

--- Alertas por categoria ---
rapida: 4
normal: 0
lenta: 0
critica: 0

Reporte generado en: C:\Users\...\proyecto\reporte_rendimiento.md
Tiempo total de ejecucion: 0.014 segundos.
```

---

## Estructura del repositorio

```
proyecto/
├── analizador_rendimiento.py   # Script principal y CLI
├── logs_ejemplo.txt            # Dataset de ejemplo
├── plantilla_reporte.md        # Plantilla del reporte Markdown
└── README.md                   # Este archivo
```

---

## Contribuir
1. Realiza un fork y crea una rama descriptiva (`feature/nueva-funcion`).
2. Documenta cualquier funcion nueva con docstring y agrega lambdas solo si aportan claridad.
3. Ejecuta `python analizador_rendimiento.py --omitir-demostracion` para verificar que todo siga funcionando.
4. Actualiza ejemplos y/o la plantilla si tus cambios afectan las metricas.
5. Abre un Pull Request describiendo el objetivo y los resultados obtenidos.

---

## Licencia
Define la licencia que mejor se adapte a tu proyecto (por ejemplo, MIT, Apache 2.0 o GPL). Añade el archivo `LICENSE` correspondiente antes de publicar tu repositorio.
