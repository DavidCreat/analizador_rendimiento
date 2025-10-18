# Sistema de Analisis de Rendimiento de Software

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)](#requisitos)
[![Estado](https://img.shields.io/badge/Estado-Activo-brightgreen)](#roadmap)
[![Reporte](https://img.shields.io/badge/Salida-Markdown-blueviolet)](#reporte-markdown)

Herramienta CLI en Python para procesar logs HTTP, calcular metricas de rendimiento, clasificar alertas con umbrales configurables y generar un reporte Markdown listo para compartir.

---

## Tabla de contenidos
- [Destacados](#destacados)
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
- [Roadmap](#roadmap)
- [Contribuir](#contribuir)
- [Licencia](#licencia)

---

## Destacados
- Procesamiento completo de logs con manejo de lineas ruidosas y errores de formato.
- Uso explicito de cinco expresiones lambda en filtros, mapeos, ordenamientos y reducciones.
- Closure `crear_contador_alertas` como ejemplo de estado persistente con `nonlocal`.
- Reporte Markdown con percentiles, distribucion de codigos HTTP, top de endpoints lentos y tasa de error.
- Demostracion incluida sobre mutabilidad en Python (listas vs enteros).
- CLI configurable para ajustar rutas de entrada, plantilla y salida.

---

## Arquitectura del proyecto

```mermaid
graph TD;
    A[logs_ejemplo.txt] -->|cargar_lineas_log| B(filtrar_lineas_relevantes);
    B -->|parsear_log| C[Entradas normalizadas];
    C --> D[analizar_metricas];
    D -->|metricas agregadas| E{generar_reporte};
    D --> F[imprimir_resumen];
    E --> G[reporte_rendimiento.md];
    F --> H[Salida en consola];
    D --> I[crear_contador_alertas];
```

- `analizador_rendimiento.py` actua como modulo principal y CLI.
- Se apoya en modulos de la biblioteca estandar: `statistics`, `functools`, `datetime`, `collections`, `pathlib`.
- La plantilla Markdown (`plantilla_reporte.md`) permanece desacoplada para personalizar el estilo sin tocar el codigo.

---

## Pipeline de datos

1. **Carga**: lectura de todas las lineas del log (`cargar_lineas_log`).
2. **Depuracion**: filtrado de lineas vacias o comentadas con `filter(lambda ...)`.
3. **Parsing**: `parsear_log` genera diccionarios con timestamp, metodo, endpoint y tiempos.
4. **Procesamiento**: lambdas, closures y `statistics` calculan metricas, percentiles y alertas.
5. **Reportes**: resumen en consola y reporte Markdown completo.

```mermaid
sequenceDiagram
    participant CLI
    participant Parser
    participant Metricas
    participant Reporte
    CLI->>Parser: abrir log, limpiar y parsear
    Parser-->>Metricas: entregar entradas validas
    Metricas->>Metricas: lambdas y closure de alertas
    Metricas-->>Reporte: contexto con estadisticas
    Reporte->>CLI: archivo reporte_rendimiento.md
```

---

## Requisitos
- Python 3.8 o superior (probado con 3.12).
- Sin dependencias externas: `argparse`, `statistics`, `datetime`, `functools`, `collections`, `pathlib`.
- Archivos esperados en el mismo directorio:
  - `analizador_rendimiento.py`
  - `logs_ejemplo.txt` (puedes reemplazarlo por tu propio log)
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
python analizador_rendimiento.py ^
  --log datos/mi_log.txt ^
  --template docs/plantilla_personalizada.md ^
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
| `--omitir-demostracion` | Oculta la seccion que compara mutabilidad. | `False` |

Las rutas se interpretan de forma relativa al directorio desde el que ejecutes la CLI.

---

## Funciones y expresiones lambda

| Tipo | Nombre / Uso | Detalle |
|------|---------------|---------|
| Funcion | `cargar_lineas_log` | Lectura segura del archivo con encoding UTF-8. |
| Funcion | `filtrar_lineas_relevantes` | Encadena dos filtros basados en lambda. |
| Funcion | `parsear_log` | Convierte cada linea en un diccionario estructurado. |
| Funcion | `calcular_percentiles` | Emplea interpolacion lineal sobre la lista ordenada. |
| Funcion | `clasificar_rendimiento` | Usa los umbrales globales `UMBRALES`. |
| Closure | `crear_contador_alertas` | Sostiene estado interno con `nonlocal`. |
| Lambda 1 | Filtrar lineas vacias. |
| Lambda 2 | Filtrar lineas comentadas. |
| Lambda 3 | Identificar entradas con errores HTTP (`codigo_estado >= 400`). |
| Lambda 4 | Ordenar por `tiempo_respuesta`. |
| Lambda 5 | Convertir timestamps de datetime a Unix y devolver formato legible. |
| Lambda 6 | Reducir la suma total de tiempos de respuesta. |

---

## Metricas calculadas
- Total de solicitudes.
- Tasa de error (porcentaje de codigos >= 400).
- Percentiles 50, 90, 95, 99 de tiempos exitosos.
- Tiempo promedio, maximo y minimo.
- Distribucion de codigos HTTP (familias 2xx, 3xx, 4xx, 5xx).
- Conteo de alertas por categoria (`rapida`, `normal`, `lenta`, `critica`).
- Top 10 endpoints con mayor tiempo promedio.
- Lista de timestamps legibles para depuracion manual.

```mermaid
pie showData
    title Distribucion HTTP ejemplo
    "2xx Exitosas" : 4
    "5xx Errores" : 1
```

---

## Reporte Markdown
El archivo `reporte_rendimiento.md` se genera a partir de `plantilla_reporte.md`. Los marcadores `[TOTAL]`, `[PROMEDIO]`, `[MAX]`, `[MIN]`, `[DETALLES POR ENDPOINT]` y `[TUS RECOMENDACIONES]` se sustituyen por los valores calculados. Ademas se inserta una seccion con:

- Percentiles calculados.
- Distribucion de codigos HTTP.
- Conteo de alertas.
- Tasa de error global.

---

## Ejemplo de ejecucion

```text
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
|- analizador_rendimiento.py   # Script principal y CLI
|- logs_ejemplo.txt            # Dataset de ejemplo
|- plantilla_reporte.md        # Plantilla del reporte Markdown
`- README.md                   # Este archivo
```

---

## Roadmap
- [ ] Lectura incremental por streaming para logs de gran tamano.
- [ ] Soporte para formatos CSV y JSON Lines.
- [ ] Plantillas Markdown multilenguaje.
- [ ] Exportacion adicional a HTML o PDF.
- [ ] Integracion opcional con librerias de graficos (matplotlib, seaborn).

---

## Contribuir
1. Realiza un fork y crea una rama descriptiva (`feature/nueva-funcion`).
2. Documenta cualquier funcion nueva con docstrings y agrega lambdas solo si aportan claridad.
3. Ejecuta `python analizador_rendimiento.py --omitir-demostracion` para validar el flujo.
4. Actualiza ejemplos y/o la plantilla si tus cambios modifican las metricas.
5. Abre un Pull Request describiendo el objetivo y los resultados obtenidos.

---

## Licencia
Selecciona la licencia que mejor se adapte a tu proyecto (MIT, Apache 2.0, GPL, etc.) y anade el archivo `LICENSE` correspondiente antes de publicar el repositorio.
