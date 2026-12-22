# Requisitos

- Linux con `g++` y `make`.
- `Python 3.15.3` o superior y `pip`.
- Conexion a internet (para instalar dependencias y el dataset).

## Instalar dependencias

Asegurate de tener instalados los paquetes de python necesarios:

```
pip install --no-input matplotlib
```

El resto de paquetes de python deberian de estar ya instalados por defecto.

# Ejecución automática

Puedes ejecutar todo de golpe con un solo comando:

```
sh ejecutar_todo <num>
```

Opcionalmente, sustituye ```<num>``` por el numero de caminos que quieres comprobar. Por defecto se comprobaran **2000 caminos**.

# Ejecución manual

### Paso 1 - Compilar

```
make
```

### Paso 2 - Descargar

```
python descargar-dataset.py
```

### Paso 3 - Ejecutar algoritmo

#### Metodo 1: Origenes y destinos aleatorios

```
./shortest_path -r [num]
```

Esto ejecutara el algoritmo de busqueda BFS para `[num]` pares de nodos.

#### Metodo 2: Con origen y destino seleccionado

```
./shortest_path <origen> <destino>
```

Esto ejecutara el algoritmo de busqueda BFS con origen `<origen>` y destino `<destino>`.

Si se desea usar el algoritmo de Dijkstra en cualquier metodo, se le añade el argumento `-d`. Ejemplo:

```
./shortest_path -r $num -d
```

### Paso 4 - Analizar

Para analizar los datos, le pasamos el output del anterior programa a `analizar.py` de la siguiente forma:

```
python analizar.py out_bfs
```

Devuelve un analisis y crea el archivo `histograma.png` para ver el resultado de forma visual.

Y para comparar BFS con Dijkstra:

```
python analizar.py out_bfs out_dij
```

Devuelve un analisis y crea el archivo `comparacion.png` para ver la comparación del resultado entre las dos (que, evidentemente, deberia ser la misma).

# Estructura

- `Makefile`: compila `shortest_path.cpp`
- `descargar-dataset.py`: descarga el dataset
- `shortest_path.cpp`: carga el grafo, aplica los algoritmos
- `analizar.py`: analiza el resultado del algoritmo
