"""
Analisis de resultados de shortest_path

Este programa es la parte de interpretacion y visualizacion del proyecto.
No calcula caminos, toma la salida que genera el programa en C++ (el BFS
o Dijkstra) y la convierte en estadistica y en una grafica.

Tiene dos modos:
1. Un solo archivo -> analiza esa salida: % de pares alcanzables, distancia minima,
   maxima (diametro estimado), media, mediana, moda, % de pares a <= 6 saltos, y
   guarda un histograma de distancias.
2. Dos archivos (BFS y Dijkstra) -> compara las dos salidas par por par, confirma
   que las distancias coinciden y grafica las dos distribuciones juntas.

Comandos a ejecutar:
    python analizar.py salida.txt
    python analizar.py salida_bfs.txt salida_dij.txt
"""

import sys
import statistics
import matplotlib
matplotlib.use("Agg")  # backend sin ventana: solo guarda la imagen a archivo
import matplotlib.pyplot as plt


"""
Recibe como entrada el archivo de salida y separa los pares con camino de los que no

Devuelve:
distancias  -> lista de enteros (saltos de cada par alcanzable)
sin_camino  -> cuantos pares no tenian ruta

"""

def leer_resultados(ruta):
    distancias = []
    sin_camino = 0

    with open(ruta, "r") as f:
        for linea in f:
            if linea.startswith("Distancia:"):
                # "Distancia: 4" -> ["Distancia:", "4"] -> 4
                distancias.append(int(linea.split()[1]))
            elif linea.startswith("No existe ruta"):
                sin_camino += 1

    return distancias, sin_camino

#Calcula las metricas a partir de las distancias y el conteo de sin-camino

def calcular_estadisticas(distancias, sin_camino):
    alcanzables = len(distancias)
    total = alcanzables + sin_camino

    # % de pares alcanzables que estan a <= 6 saltos (el clasico "seis grados")
    a_6_o_menos = sum(1 for d in distancias if d <= 6)
    pct_6 = a_6_o_menos / alcanzables * 100 if alcanzables > 0 else 0.0

    return {
        "total": total,
        "alcanzables": alcanzables,
        "sin_camino": sin_camino,
        "pct_alcanzable": alcanzables / total * 100 if total > 0 else 0.0,
        "min": min(distancias) if distancias else 0,
        "max": max(distancias) if distancias else 0,          # estimacion del diametro
        "media": statistics.mean(distancias) if distancias else 0.0,
        "mediana": statistics.median(distancias) if distancias else 0,
        "moda": statistics.mode(distancias) if distancias else 0,
        "pct_6": pct_6,
    }

#Imprime el reporte en la terminal.

def imprimir_reporte(stats):
    print("=" * 45)
    print("  ANALISIS DE DISTANCIAS (BFS sobre Twitter)")
    print("=" * 45)
    print(f"Pares evaluados:        {stats['total']}")
    print(f"Con camino:             {stats['alcanzables']}  ({stats['pct_alcanzable']:.1f}%)")
    print(f"Sin camino:             {stats['sin_camino']}")
    print("-" * 45)
    print(f"Distancia minima:       {stats['min']} saltos")
    print(f"Distancia maxima:       {stats['max']} saltos   (diametro estimado)")
    print(f"Media:                  {stats['media']:.2f} saltos")
    print(f"Mediana:                {stats['mediana']} saltos")
    print(f"Moda:                   {stats['moda']} saltos")
    print("-" * 45)
    print(f"Pares a <= 6 saltos:    {stats['pct_6']:.1f}%   (seis grados de separacion)")
    print("=" * 45)

#Dibuja y guarda el histograma de distancias

def graficar_histograma(distancias, salida_png="histograma.png"):
    if not distancias:
        print("No hay distancias que graficar.")
        return

# una barra por cada valor entero de distancia
    maximo = max(distancias)
    bins = range(1, maximo + 2)  # +2 para que la ultima barra se cierre bien

    plt.figure(figsize=(9, 5))
    plt.hist(distancias, bins=bins, align="left", edgecolor="black")
    plt.xlabel("Distancia (numero de saltos)")
    plt.ylabel("Numero de pares")
    plt.title("Distribucion de distancias minimas entre usuarios de Twitter")
    plt.xticks(range(1, maximo + 1))
    plt.savefig(salida_png, dpi=120, bbox_inches="tight")
    print(f"Histograma guardado en: {salida_png}")

#Compara par por par las distancias de BFS y Dijkstra y lo imprime

def comparar_algoritmos(dist_bfs, dist_dij):
    n = min(len(dist_bfs), len(dist_dij))
    iguales = sum(1 for i in range(n) if dist_bfs[i] == dist_dij[i])
    pct = iguales / n * 100 if n > 0 else 0.0

    print("=" * 45)
    print("  COMPARACION BFS vs DIJKSTRA")
    print("=" * 45)
    print(f"Pares comparados:       {n}")
    print(f"Distancias que coinciden: {iguales}  ({pct:.1f}%)")
    print(f"Media BFS:              {statistics.mean(dist_bfs):.2f} saltos")
    print(f"Media Dijkstra:         {statistics.mean(dist_dij):.2f} saltos")
    if dist_bfs == dist_dij:
        print("Resultado: las dos salidas son identicas (grafo no ponderado).")
    print("=" * 45)

#Grafica las dos distribuciones (BFS y Dijkstra) una al lado de la otra

def graficar_comparacion(dist_bfs, dist_dij, salida_png="comparacion.png"):
    if not dist_bfs or not dist_dij:
        print("Falta alguna de las dos listas para comparar.")
        return

    maximo = max(max(dist_bfs), max(dist_dij))
    bins = range(1, maximo + 2)

    plt.figure(figsize=(9, 5))
    plt.hist([dist_bfs, dist_dij], bins=bins, align="left",
             edgecolor="black", label=["BFS", "Dijkstra"])
    plt.xlabel("Distancia (numero de saltos)")
    plt.ylabel("Numero de pares")
    plt.title("BFS vs Dijkstra: distribucion de distancias minimas")
    plt.xticks(range(1, maximo + 1))
    plt.legend()
    plt.savefig(salida_png, dpi=120, bbox_inches="tight")
    print(f"Grafica de comparacion guardada en: {salida_png}")


if __name__ == "__main__":
    if len(sys.argv) == 2:
        # Modo 1: analisis de un solo archivo
        ruta = sys.argv[1]
        distancias, sin_camino = leer_resultados(ruta)
        stats = calcular_estadisticas(distancias, sin_camino)
        imprimir_reporte(stats)
        graficar_histograma(distancias)

    elif len(sys.argv) == 3:
        # Modo 2: comparacion BFS vs Dijkstra
        ruta_bfs = sys.argv[1]
        ruta_dij = sys.argv[2]
        dist_bfs, _ = leer_resultados(ruta_bfs)
        dist_dij, _ = leer_resultados(ruta_dij)
        comparar_algoritmos(dist_bfs, dist_dij)
        graficar_comparacion(dist_bfs, dist_dij)

    else:
        print("Uso: python analizar.py <salida.txt>")
        print("   o python analizar.py <salida_bfs.txt> <salida_dij.txt>")
        sys.exit(1)