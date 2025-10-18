"""
Modulo para analizar el rendimiento de aplicaciones web a partir de registros HTTP.

El script demuestra el uso de funciones, lambdas, closures y gestion de alcances en
Python mientras genera un reporte Markdown con metricas clave.
"""

from __future__ import annotations

import argparse
import statistics
import time
from collections import Counter, defaultdict
from datetime import datetime
from functools import reduce
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple


# Umbrales globales utilizados en todo el modulo (pueden ajustarse libremente).
UMBRALES = {"rapido": 0.5, "normal": 1.0, "lento": 2.0}

# Rutas por defecto cuando no se proporcionan argumentos en la CLI.
LOG_FILE_DEFAULT = "logs_ejemplo.txt"
TEMPLATE_DEFAULT = "plantilla_reporte.md"
OUTPUT_DEFAULT = "reporte_rendimiento.md"


def cargar_lineas_log(ruta: Path) -> List[str]:
    """Carga las lineas crudas desde el archivo de log indicado."""
    with ruta.open("r", encoding="utf-8") as archivo:
        return archivo.readlines()


def filtrar_lineas_relevantes(lineas: Iterable[str]) -> List[str]:
    """Elimina lineas vacias y comentarios mediante una tuberia de filtros con lambda."""
    filtro_no_vacio = filter(lambda linea: linea.strip(), lineas)
    filtro_sin_comentarios = filter(lambda linea: not linea.strip().startswith("#"), filtro_no_vacio)
    return list(filtro_sin_comentarios)


def parsear_log(linea: str) -> Optional[Dict[str, object]]:
    """
    Parsea una linea del log extrayendo timestamp, metodo, endpoint, codigo HTTP y tiempo de respuesta.
    """
    partes = linea.split()
    if len(partes) < 6:
        print(f"Advertencia: linea de log con formato inesperado: {linea.strip()}")
        return None

    try:
        marca_tiempo = datetime.strptime(f"{partes[0]} {partes[1]}", "%Y-%m-%d %H:%M:%S")
        metodo = partes[2]
        endpoint = partes[3]
        codigo_estado = int(partes[4])
        tiempo_respuesta = float(partes[5])
    except (ValueError, IndexError) as error:
        print(f"Error al parsear linea de log '{linea.strip()}': {error}")
        return None

    return {
        "timestamp": marca_tiempo,
        "metodo": metodo,
        "endpoint": endpoint,
        "codigo_estado": codigo_estado,
        "tiempo_respuesta": tiempo_respuesta,
    }


def calcular_percentiles(
    tiempos: Sequence[float], percentiles: Sequence[int] = (50, 90, 95, 99)
) -> Dict[int, Optional[float]]:
    """Calcula valores de percentil aplicando interpolacion lineal."""
    if not tiempos:
        return {p: None for p in percentiles}

    tiempos_ordenados = sorted(tiempos)
    resultados: Dict[int, Optional[float]] = {}
    n = len(tiempos_ordenados)

    for p in percentiles:
        posicion = (n - 1) * (p / 100.0)
        indice_base = int(posicion)
        fraccion = posicion - indice_base
        if indice_base >= n - 1:
            resultados[p] = tiempos_ordenados[-1]
        else:
            inicio = tiempos_ordenados[indice_base]
            fin = tiempos_ordenados[indice_base + 1]
            resultados[p] = inicio + (fin - inicio) * fraccion

    return resultados


def clasificar_rendimiento(tiempo: float) -> str:
    """Asigna una etiqueta de rendimiento usando los umbrales globales."""
    if tiempo < UMBRALES["rapido"]:
        return "rapida"
    if tiempo < UMBRALES["normal"]:
        return "normal"
    if tiempo < UMBRALES["lento"]:
        return "lenta"
    return "critica"


def crear_contador_alertas() -> Callable[[str], None]:
    """Crea una closure que cuenta alertas por categoria de rendimiento."""
    conteos = {"rapida": 0, "normal": 0, "lenta": 0, "critica": 0}

    def contar(clasificacion: str) -> None:
        nonlocal conteos
        if clasificacion in conteos:
            conteos[clasificacion] += 1
        else:
            print(f"Advertencia: clasificacion desconocida '{clasificacion}'")

    def obtener_conteos() -> Dict[str, int]:
        return dict(conteos)

    contar.get_counts = obtener_conteos  # type: ignore[attr-defined]
    return contar


def agrupar_por_endpoint(entradas: Iterable[Dict[str, object]]) -> Dict[str, List[float]]:
    """Agrupa los tiempos de respuesta exitosos por endpoint."""
    agrupados: Dict[str, List[float]] = defaultdict(list)
    for entrada in entradas:
        agrupados[entrada["endpoint"]].append(entrada["tiempo_respuesta"])
    return agrupados


def ordenar_endpoints_por_tiempo(agrupados: Dict[str, List[float]]) -> List[Tuple[str, float]]:
    """Devuelve los endpoints ordenados por su tiempo promedio de respuesta (descendente)."""
    promedios = [
        (endpoint, statistics.mean(tiempos))
        for endpoint, tiempos in agrupados.items()
        if tiempos
    ]
    return sorted(promedios, key=lambda item: item[1], reverse=True)


def resumen_codigos_http(codigos: Iterable[int]) -> Dict[str, int]:
    """Cuenta codigos HTTP agrupados por familia (2xx, 3xx, etc.)."""
    clasificador_bucket = lambda codigo: f"{codigo // 100}xx"
    buckets = map(clasificador_bucket, codigos)
    return dict(Counter(buckets))


def transformar_timestamps(entradas: Iterable[Dict[str, object]]) -> List[str]:
    """
    Convierte los timestamps a cadenas legibles mapeando hacia y desde la epoca Unix.
    Sirve para ilustrar el uso de map() incluso con objetos datetime ya parseados.
    """
    marcas_unix = map(lambda entrada: entrada["timestamp"].timestamp(), entradas)
    legibles = map(lambda unix: datetime.fromtimestamp(unix).strftime("%Y-%m-%d %H:%M:%S"), marcas_unix)
    return list(legibles)


def analizar_metricas(entradas: List[Dict[str, object]]) -> Dict[str, object]:
    """Calcula metricas globales, estadisticas por endpoint y conteos de alertas."""
    exitosas = list(filter(lambda e: e["codigo_estado"] < 400, entradas))
    errores = list(filter(lambda e: e["codigo_estado"] >= 400, entradas))
    ordenadas = sorted(exitosas, key=lambda e: e["tiempo_respuesta"])
    tiempos_exitosos = list(map(lambda e: e["tiempo_respuesta"], exitosas))

    contador_alertas = crear_contador_alertas()
    for tiempo in tiempos_exitosos:
        contador_alertas(clasificar_rendimiento(tiempo))
    conteos_alertas = contador_alertas.get_counts()  # type: ignore[attr-defined]

    percentiles = calcular_percentiles(tiempos_exitosos)
    suma_tiempos = reduce(lambda acumulado, valor: acumulado + valor, tiempos_exitosos, 0.0)
    promedio_general = suma_tiempos / len(tiempos_exitosos) if tiempos_exitosos else None

    agrupados = agrupar_por_endpoint(exitosas)
    endpoints_ordenados = ordenar_endpoints_por_tiempo(agrupados)

    codigos_http = [entrada["codigo_estado"] for entrada in entradas]
    distribucion_codigos = resumen_codigos_http(codigos_http)

    tasa_error = (len(errores) / len(entradas)) if entradas else 0.0

    return {
        "total": len(entradas),
        "exitosas": exitosas,
        "errores": errores,
        "tiempos_exitosos": tiempos_exitosos,
        "ordenadas": ordenadas,
        "percentiles": percentiles,
        "promedio_general": promedio_general,
        "maximo": max(tiempos_exitosos) if tiempos_exitosos else None,
        "minimo": min(tiempos_exitosos) if tiempos_exitosos else None,
        "alertas": conteos_alertas,
        "endpoints_ordenados": endpoints_ordenados,
        "distribucion_codigos": distribucion_codigos,
        "tasa_error": tasa_error,
        "timestamps_legibles": transformar_timestamps(entradas),
    }


def generar_reporte(plantilla: Path, destino: Path, contexto: Dict[str, object]) -> None:
    """Llena la plantilla Markdown con las metricas calculadas."""
    with plantilla.open("r", encoding="utf-8") as archivo:
        contenido = archivo.read()

    reemplazos = {
        "[TOTAL]": str(contexto.get("total", 0)),
        "[PROMEDIO]": (
            f"{contexto.get('promedio_general', 'N/A'):.3f}"
            if isinstance(contexto.get("promedio_general"), (int, float))
            else "N/A"
        ),
        "[MAX]": (
            f"{contexto.get('maximo', 'N/A'):.3f}"
            if isinstance(contexto.get("maximo"), (int, float))
            else "N/A"
        ),
        "[MIN]": (
            f"{contexto.get('minimo', 'N/A'):.3f}"
            if isinstance(contexto.get("minimo"), (int, float))
            else "N/A"
        ),
        "[DETALLES POR ENDPOINT]": "\n".join(
            f"- Endpoint: {endpoint}, Tiempo promedio: {promedio:.3f} ms"
            for endpoint, promedio in contexto.get("endpoints_ordenados", [])
        )
        or "No hay datos suficientes para mostrar detalles por endpoint.",
        "[TUS RECOMENDACIONES]": (
            "Revisar los endpoints con mayor tiempo promedio, "
            "optimizar las rutas criticas y validar alertas repetidas."
        ),
    }

    for marcador, valor in reemplazos.items():
        contenido = contenido.replace(marcador, valor)

    percentiles = contexto.get("percentiles", {})
    percentiles_texto = ", ".join(
        f"{p}: {valor:.3f}" for p, valor in sorted(percentiles.items()) if valor is not None
    ) or "N/A"

    distribucion = contexto.get("distribucion_codigos", {})
    distribucion_texto = ", ".join(f"{familia}: {conteo}" for familia, conteo in sorted(distribucion.items())) or "N/A"

    alertas = contexto.get("alertas", {})
    alertas_texto = ", ".join(f"{categoria}: {conteo}" for categoria, conteo in alertas.items()) or "N/A"

    anexos = [
        f"- Percentiles (50/90/95/99): {percentiles_texto}",
        f"- Distribucion de codigos HTTP: {distribucion_texto}",
        f"- Conteo de alertas por categoria: {alertas_texto}",
        f"- Tasa de error: {contexto.get('tasa_error', 0.0):.2%}",
    ]

    marcador_analisis = "## Analisis por Endpoint"
    insercion = "\n".join(anexos) + "\n\n" + marcador_analisis
    if marcador_analisis in contenido:
        contenido = contenido.replace(marcador_analisis, insercion, 1)
    else:
        contenido += "\n\n## Metricas adicionales\n" + "\n".join(anexos)

    with destino.open("w", encoding="utf-8") as archivo:
        archivo.write(contenido)


def mostrar_demostracion_mutabilidad() -> None:
    """Muestra como Python trata argumentos mutables e inmutables."""

    def modificar_numero(valor: int) -> None:
        print(f"Dentro de modificar_numero - antes: {valor}")
        valor += 10
        print(f"Dentro de modificar_numero - despues: {valor}")

    def modificar_lista(items: List[int]) -> None:
        print(f"Dentro de modificar_lista - antes: {items}")
        items.append(100)
        print(f"Dentro de modificar_lista - despues: {items}")

    print("\n--- Demostracion de mutabilidad ---")
    numero = 5
    print(f"Antes de llamar modificar_numero: {numero}")
    modificar_numero(numero)
    print(f"Despues de llamar modificar_numero: {numero}")
    print("-" * 20)
    valores = [1, 2, 3]
    print(f"Antes de llamar modificar_lista: {valores}")
    modificar_lista(valores)
    print(f"Despues de llamar modificar_lista: {valores}")
    print("-" * 20)


def imprimir_resumen(metricas: Dict[str, object]) -> None:
    """Imprime en consola un resumen conciso de las metricas calculadas."""
    print(f"Total de solicitudes procesadas: {metricas.get('total', 0)}")
    print(f"Solicitudes con error: {len(metricas.get('errores', []))}")
    print(f"Tasa de error: {metricas.get('tasa_error', 0.0):.2%}")

    if metricas.get("tiempos_exitosos"):
        print("\n--- Estadisticas de tiempos de respuesta (exitosas) ---")
        print(f"Promedio: {metricas.get('promedio_general', 0.0):.3f} ms")
        print(f"Maximo: {metricas.get('maximo', 0.0):.3f} ms")
        print(f"Minimo: {metricas.get('minimo', 0.0):.3f} ms")
        print(f"Percentiles: {metricas.get('percentiles', {})}")
    else:
        print("\nNo hay solicitudes exitosas para analizar tiempos de respuesta.")

    print("\n--- Distribucion de codigos HTTP ---")
    for familia, conteo in sorted(metricas.get("distribucion_codigos", {}).items()):
        print(f"{familia}: {conteo}")

    print("\n--- Top 10 endpoints mas lentos ---")
    for endpoint, promedio in metricas.get("endpoints_ordenados", [])[:10]:
        print(f"{endpoint}: {promedio:.3f} ms")

    print("\n--- Alertas por categoria ---")
    for categoria, conteo in metricas.get("alertas", {}).items():
        print(f"{categoria}: {conteo}")


def construir_argument_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos para la linea de comandos."""
    parser = argparse.ArgumentParser(
        description="Analiza registros HTTP y genera un reporte de rendimiento."
    )
    parser.add_argument(
        "--log",
        default=LOG_FILE_DEFAULT,
        help="Ruta al archivo de log a procesar.",
    )
    parser.add_argument(
        "--template",
        default=TEMPLATE_DEFAULT,
        help="Ruta al archivo plantilla Markdown.",
    )
    parser.add_argument(
        "--output",
        default=OUTPUT_DEFAULT,
        help="Ruta de salida para el reporte generado.",
    )
    parser.add_argument(
        "--omitir-demostracion",
        action="store_true",
        help="Omitir la demostracion de mutabilidad inicial.",
    )
    return parser


def main() -> None:
    """Punto de entrada que orquesta todo el flujo de trabajo."""
    inicio = time.perf_counter()
    parser = construir_argument_parser()
    args = parser.parse_args()

    if not args.omitir_demostracion:
        mostrar_demostracion_mutabilidad()

    ruta_log = Path(args.log)
    if not ruta_log.exists():
        print(f"Error: el archivo de log '{ruta_log}' no se encontro.")
        return

    try:
        lineas_crudas = cargar_lineas_log(ruta_log)
    except OSError as error:
        print(f"No se pudieron leer los logs: {error}")
        return

    lineas_filtradas = filtrar_lineas_relevantes(lineas_crudas)
    entradas = [parsear_log(linea) for linea in lineas_filtradas]
    entradas_validas = [entrada for entrada in entradas if entrada is not None]

    if not entradas_validas:
        print("No se detectaron entradas validas en el log.")
        return

    metricas = analizar_metricas(entradas_validas)
    imprimir_resumen(metricas)

    ruta_plantilla = Path(args.template)
    ruta_destino = Path(args.output)

    if ruta_plantilla.exists():
        try:
            generar_reporte(ruta_plantilla, ruta_destino, metricas)
            print(f"\nReporte generado en: {ruta_destino.resolve()}")
        except OSError as error:
            print(f"No se pudo escribir el reporte: {error}")
    else:
        print(
            f"\nAdvertencia: la plantilla '{ruta_plantilla}' no se encontro. "
            "Se omite la generacion del reporte Markdown."
        )

    duracion = time.perf_counter() - inicio
    print(f"\nTiempo total de ejecucion: {duracion:.3f} segundos.")


if __name__ == "__main__":
    main()
