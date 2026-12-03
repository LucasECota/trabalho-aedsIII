"""Busca em largura (BFS) e conversão do caminho em setas.

A BFS visita os nós em ordem de distância (número de arestas) a partir da
origem. Como todas as arestas têm peso 1, o primeiro nó verde alcançado
está a uma distância mínima, e o caminho encontrado é um caminho mais curto.
"""

from collections import deque

# Seta correspondente a cada deslocamento (delta_linha, delta_coluna)
SETAS = {
    (-1, 0): "↑",
    (1, 0): "↓",
    (0, -1): "←",
    (0, 1): "→",
}


def bfs(grafo):
    """Busca um caminho da origem (vermelho) até qualquer destino (verde).

    Devolve a lista de ids dos nós do caminho, da origem até o destino,
    ou None se não houver caminho.
    """
    origem = grafo.origem
    if origem is None:
        raise ValueError("A imagem não tem pixel vermelho (equipamento).")
    if not grafo.destinos:
        raise ValueError("A imagem não tem pixel verde (área de manutenção).")

    # pai[v] = nó a partir do qual v foi descoberto (-1 = não visitado)
    pai = [-1] * grafo.num_nos
    pai[origem] = origem

    fila = deque([origem])
    while fila:
        v = fila.popleft()
        if v in grafo.destinos:
            return reconstruir_caminho(pai, origem, v)
        for u in grafo.vizinhos(v):
            if pai[u] == -1:
                pai[u] = v
                fila.append(u)

    return None


def reconstruir_caminho(pai, origem, destino):
    """Volta do destino até a origem seguindo o vetor de pais."""
    caminho = [destino]
    while caminho[-1] != origem:
        caminho.append(pai[caminho[-1]])
    caminho.reverse()
    return caminho


def caminho_para_setas(grafo, caminho):
    """Converte a sequência de nós em uma lista de setas (passos)."""
    setas = []
    for a, b in zip(caminho, caminho[1:]):
        (i1, j1), (i2, j2) = grafo.coordenadas(a), grafo.coordenadas(b)
        setas.append(SETAS[(i2 - i1, j2 - j1)])
    return setas
