"""Transformação da imagem em um grafo (grafo grade).

Regras do enunciado:
  - Cada pixel é um nó (guardamos suas coordenadas linha/coluna).
  - Há aresta entre dois pixels vizinhos se nenhum dos dois for preto.
  - Todas as arestas têm peso 1 (por isso não guardamos peso).

Vizinhos são os 4 pixels acima, abaixo, à esquerda e à direita, como na
figura do enunciado (sem diagonais).

Cada nó é identificado por um número inteiro: id = linha * largura + coluna.
Assim o grafo cabe em listas simples, o que importa para imagens grandes
(0_floor.bmp tem 1,5 milhão de pixels).
"""

# Tipos de nó
LIVRE = 0
OBSTACULO = 1   # pixel preto
ORIGEM = 2      # pixel vermelho (equipamento)
DESTINO = 3     # pixel verde (área de manutenção)

PRETO = (0, 0, 0)
VERMELHO = (255, 0, 0)
VERDE = (0, 255, 0)

# Deslocamentos dos 4 vizinhos: (delta_linha, delta_coluna)
DIRECOES = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def classificar(cor):
    """Diz o tipo do nó a partir da cor (R, G, B) do pixel."""
    if cor == PRETO:
        return OBSTACULO
    if cor == VERMELHO:
        return ORIGEM
    if cor == VERDE:
        return DESTINO
    return LIVRE


class Grafo:
    """Grafo não direcionado representado por listas de adjacência."""

    def __init__(self, largura, altura, pixels):
        self.largura = largura
        self.altura = altura
        self.num_nos = largura * altura

        # Tipo de cada nó, indexado pelo id
        self.tipo = [classificar(cor) for linha in pixels for cor in linha]

        self.origem = None       # id do nó vermelho
        self.destinos = set()    # ids dos nós verdes
        for v, t in enumerate(self.tipo):
            if t == ORIGEM:
                self.origem = v
            elif t == DESTINO:
                self.destinos.add(v)

        # Listas de adjacência: adj[v] = lista com os ids dos vizinhos de v.
        # Nós pretos não têm arestas; usam uma tupla vazia compartilhada
        # para economizar memória.
        sem_arestas = ()
        self.adj = [sem_arestas] * self.num_nos
        self.num_arestas = 0

        for v in range(self.num_nos):
            if self.tipo[v] == OBSTACULO:
                continue
            i, j = self.coordenadas(v)
            vizinhos = []
            for di, dj in DIRECOES:
                ni, nj = i + di, j + dj
                if 0 <= ni < altura and 0 <= nj < largura:
                    u = self.id_no(ni, nj)
                    if self.tipo[u] != OBSTACULO:
                        vizinhos.append(u)
            self.adj[v] = vizinhos
            self.num_arestas += len(vizinhos)

        # Cada aresta foi contada uma vez em cada ponta
        self.num_arestas //= 2

    def id_no(self, linha, coluna):
        """Converte coordenadas (linha, coluna) no id do nó."""
        return linha * self.largura + coluna

    def coordenadas(self, v):
        """Converte o id do nó em coordenadas (linha, coluna)."""
        return divmod(v, self.largura)

    def vizinhos(self, v):
        return self.adj[v]
