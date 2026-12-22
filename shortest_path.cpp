/*

Cómo compilarlo: 
g++ -O3 -std=c++17 shortest_path.cpp -o shortest_path

Al programa compilado se le pueden pasar argumentos. 
Ejecuta el programa sin argumentos para ver su uso.

*/


#include <iostream>
#include <fstream>
#include <sstream>
#include <vector>
#include <queue>
#include <unordered_map>
#include <unordered_set>
#include <algorithm>
#include <string>
#include <random>

using namespace std;

using NodeId = int;
using Graph = unordered_map<NodeId, vector<NodeId>>; // A cada nodeId se le asigna una lista (vector) de nodos a los que esta conectado.

const string DATA_PATH = "./data/twitter_combined.txt";
const int NO_RVALUE = -1;

void print_usage(const char* progname) {
    cerr << "Uso: " << progname << " -r <numero>" << endl 
        << "   o " << progname << " <sourceNodeId> <targetNodeId>" << endl
        << "Añade -d para usar el algoritmo de Dijkstra. Se utiliza busqueda en anchura por defecto." << endl;
}

void print_path_info(const vector<NodeId>& path, NodeId& source, NodeId& target) {
    if (path.empty()) {
        cout << "No existe ruta entre "
             << source << " y " << target << endl;
        return;
    }

    cout << "Distancia: " << path.size() - 1 << endl;

    cout << "Ruta: ";

    for (size_t i = 0; i < path.size(); ++i) {
        if (i > 0)
        {
            cout << " -> ";
        }
        cout << path[i];
    }

    cout << endl;
}

// Cargar grafo desde archivo
//allSources y allTargets sirven para devolver una lista (vector) de todos los sources y todos los targets posibles hallados en el dataset.
Graph loadGraph(const string& filename, vector<NodeId>& allSources, vector<NodeId>& allTargets) {
    Graph graph;

    ifstream file(filename);

    if (!file.is_open()) {
        throw runtime_error("No se puede abrir: " + filename + ". (¿Se ha descargado correctamente?)");
    }

    NodeId source, target;

    // Se lee linea por linea el fichero pasado
    while (file >> source >> target) {
        graph[source].push_back(target);
        allSources.push_back(source);
        allTargets.push_back(target);
    }

    return graph;
}


// Encontrar ruta mas corta mediante BFS
vector<NodeId> shortestPath(const Graph& graph, NodeId source, NodeId target) {
    if (source == target) {
        return {source};
    }

    queue<NodeId> q;

    unordered_set<NodeId> visited;
    unordered_map<NodeId, NodeId> parent;

    q.push(source);
    visited.insert(source);

    while (!q.empty()) {

        NodeId current = q.front();
        q.pop();

        auto it = graph.find(current);

        if (it == graph.end()) {
            continue;
        }

        for (NodeId neighbor : it->second) {

            if (visited.count(neighbor)) {
                continue;
            }

            visited.insert(neighbor);
            parent[neighbor] = current;

            // Hemos encontrado el destino
            if (neighbor == target) {

                vector<NodeId> path;

                NodeId node = target;

                while (node != source) {
                    path.push_back(node);
                    node = parent[node];
                }

                path.push_back(source);

                reverse(path.begin(), path.end());

                return path;
            }

            q.push(neighbor);
        }
    }

    // No existe ruta
    return {};
}

// Encontrar ruta mas corta mediante Dijkstra (peso 1 por arista)
vector<NodeId> shortestPathDijkstra(const Graph& graph, NodeId source, NodeId target) {
    if (source == target) {
        return {source};
    }

    // Min-heap con pares (distancia_acumulada, nodo)
    using State = pair<int, NodeId>;
    priority_queue<State, vector<State>, greater<State>> pq;

    unordered_map<NodeId, int> dist;
    unordered_map<NodeId, NodeId> parent;

    dist[source] = 0;
    pq.push({0, source});

    while (!pq.empty()) {
        // Copia por valor para poder hacer pop() de forma segura (C++17)
        auto [currentDist, current] = pq.top();
        pq.pop();

        // Ignorar entradas obsoletas si ya se encontro un camino mas corto a este nodo
        auto distIt = dist.find(current);
        if (distIt != dist.end() && currentDist > distIt->second) {
            continue;
        }

        // Al extraer target de la cola de prioridad, su distancia ya es la minima garantizada
        if (current == target) {
            vector<NodeId> path;
            NodeId node = target;

            while (node != source) {
                path.push_back(node);
                node = parent[node];
            }

            path.push_back(source);
            reverse(path.begin(), path.end());
            return path;
        }

        auto adjIt = graph.find(current);
        if (adjIt == graph.end()) {
            continue;
        }

        for (NodeId neighbor : adjIt->second) {
            const int weight = 1; // Sin pesos en el dataset, cada arista cuesta 1
            int newDist = currentDist + weight;

            auto nIt = dist.find(neighbor);
            if (nIt == dist.end() || newDist < nIt->second) {
                dist[neighbor] = newDist;
                parent[neighbor] = current;
                pq.push({newDist, neighbor});
            }
        }
    }

    // No existe ruta
    return {};
}


int main(int argc, char* argv[]) {

    // Obtener semilla aleatoria
    const unsigned int SEMILLA = 42;
    mt19937 gen(SEMILLA);

    // Leer argumentos
    int rValue = NO_RVALUE;
    vector<NodeId> nodos;
    bool use_dijkstra_arg = false;

    try {
        for (int i = 1; i < argc; ++i) {
            string arg = argv[i];

            if (arg == "-h" || arg == "--help") {
                print_usage(argv[0]);
                return 0;
            }
            else if (arg == "-r") {
                if (++i >= argc) {
                    throw runtime_error("Falta el valor para -r.");
                }
                rValue = stoi(argv[i]);
                if (rValue <= 0) {
                    throw runtime_error("El valor de -r debe ser positivo.");
                }
            }
            else if (arg == "-d") {
                // Arg: Usar el algoritmo Dijkstra en vez de BFS
                use_dijkstra_arg = true;
            }
            else if (!arg.empty() && arg[0] == '-') {
                throw runtime_error("Opcion desconocida: " + arg);
            }
            else {
                nodos.push_back(stoi(arg));
            }
        }

        if (rValue != NO_RVALUE && !nodos.empty()) {
            throw runtime_error("No puedes combinar -r con nodeId manuales.");
        }
        if (rValue == NO_RVALUE && nodos.size() != 2) {
            throw runtime_error("Debes pasar -r <numero> o exactamente 2 nodeId.");
        }
    }
    catch (const exception& e) {
        cerr << "Error: " << e.what() << "\n";
        print_usage(argv[0]);
        return 1;
    }

    // Cargar grafo en memoria
    cout << "Cargando grafo..." << endl;

    Graph graph;
    vector<NodeId> allSources, allTargets;

    try {
        graph = loadGraph(DATA_PATH, allSources, allTargets);
    }
    catch (const exception& e) {
        cerr << e.what() << endl;
        return 1;
    }

    // Si se ha usado el argumento -r...
    if (rValue != NO_RVALUE) {
        uniform_int_distribution<int> distSources(0, allSources.size() - 1);
        uniform_int_distribution<int> distTargets(0, allTargets.size() - 1);

        int64_t total_distancia = 0;
        int caminos_encontrados = 0;

        for (int i = 0; i < rValue; i++) {
            NodeId source = allSources[distSources(gen)];
            NodeId target = allTargets[distTargets(gen)];

            vector<NodeId> path = (!use_dijkstra_arg) 
                ? shortestPath(graph, source, target)
                : shortestPathDijkstra(graph, source, target);

            print_path_info(path, source, target);

            if (!path.empty()) {
                caminos_encontrados++;
                total_distancia += path.size() - 1;
            }
        }

        cout << "###################" << endl;

        // Este cambio fue para identificar el escenario en donde
        // si no se encontró ningún camino, evitamos dividir entre 0 (daría nan/inf)
        double media_distancia = (caminos_encontrados > 0)
            ? total_distancia / static_cast<double>(caminos_encontrados)
            : 0.0;

        cout << endl << "Nº de caminos encontrados: " << caminos_encontrados << endl
             << "Distancia total recorrida: " << total_distancia << endl
             << "Media de la distancia: " << media_distancia << endl;
    } else {
        NodeId source_arg = nodos[0];
        NodeId target_arg = nodos[1];

        cout << "Buscando ruta mas corta entre " << source_arg << " y " << target_arg << "..." << endl;

        vector<NodeId> path = (!use_dijkstra_arg) 
                ? shortestPath(graph, source_arg, target_arg)
                : shortestPathDijkstra(graph, source_arg, target_arg);

        print_path_info(path, source_arg, target_arg);
    }

    return 0;
}