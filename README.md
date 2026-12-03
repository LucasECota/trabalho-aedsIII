# Trabalho Prático I — Deslocamento de equipamentos com BFS

CSI105 — Algoritmos e Estruturas de Dados III — UFOP/DECSI — 2026/2

**Aluno:** Lucas Emanuel Cota Carneiro — **Matrícula:** 24.1.8980

O programa lê um bitmap com a planta 2D de um projeto BIM, transforma a imagem em um grafo grade e usa **busca em largura (BFS)** para encontrar um caminho do equipamento (pixel **vermelho**) até a área de manutenção (pixel **verde**). A resposta é uma sequência de setas (↑ ↓ ← →). Também há uma **interface gráfica** (ponto extra) que mostra o caminho desenhado sobre a imagem.

---

## 1. Como rodar

### Requisitos

- **Python 3.7 ou mais novo** (testado com Python 3.12 no Linux/WSL e Python 3.14 no Windows).
- **Nenhuma biblioteca externa.** O código usa apenas módulos que já vêm com o Python (`struct`, `collections`, `tkinter`, `threading`...). A leitura do BMP foi implementada manualmente.
- No Windows, o Python do [python.org](https://www.python.org/downloads/) já inclui o Tkinter.
  No Linux, se o Tkinter não estiver instalado: `sudo apt install python3-tk`.

### Versão de terminal (pedida no enunciado)

Dentro da pasta do trabalho:

```bash
python3 main.py
```

No Windows, use `python main.py`. O programa pede o arquivo e mostra o caminho:

```
Informe o arquivo bitmap: Datasets/toy.bmp
Processando...

É possível deslocar o equipamento:
↑ ↑ ↑ ↑ ↑ ↑ → → → ↑ ↑ → → → →

Total de passos: 15
```

O caminho do arquivo é relativo à pasta onde o comando foi executado.

### Interface gráfica (ponto extra)

```bash
python3 interface.py
```

1. Clique em **"Abrir bitmap..."** e escolha um `.bmp`.
2. A imagem aparece com o caminho em **azul**, o equipamento em **vermelho** e a área de manutenção em **verde**. As setas e o total de passos aparecem embaixo.
3. **"Salvar imagem com caminho..."** grava o resultado como `.bmp`.

### Formato esperado da imagem de entrada

- BMP de **24 bits**, sem compressão.
- Obstáculos em preto `(0, 0, 0)`, equipamento em vermelho `(255, 0, 0)`, área de manutenção em verde `(0, 255, 0)`. Qualquer outra cor é considerada espaço livre.
- As cores precisam ser exatas. Ao desenhar no Paint/GIMP, desligue a suavização (antialiasing).

---

## 2. Estrutura do projeto

| Arquivo | Responsabilidade |
|---|---|
| [`bmp.py`](bmp.py) | Leitura (`ler_bmp`) e escrita (`escrever_bmp`) de bitmaps de 24 bits, byte a byte. |
| [`grafo.py`](grafo.py) | Classe `Grafo`: transforma os pixels em nós e arestas (listas de adjacência). |
| [`busca.py`](busca.py) | Busca em largura (`bfs`), reconstrução do caminho e conversão em setas. |
| [`main.py`](main.py) | Interação com o usuário no terminal, conforme o enunciado. |
| [`interface.py`](interface.py) | Interface gráfica com Tkinter (ponto extra). |
| `Datasets/` | Imagens fornecidas pelo professor (`toy.bmp`, `0_floor.bmp`). |
| `testes/toy_sem_caminho.bmp` | Caso de teste criado para o cenário sem caminho. |
| `docs/` | Imagens usadas neste README. |
| `LINK_REPOSITORIO.txt` | Link deste repositório, para a entrega no Moodle. |

---

## 3. Como funciona

### 3.1 Leitura do bitmap (`bmp.py`)

O arquivo é lido como bytes e interpretado manualmente:

- **Cabeçalho:** assinatura `BM`, posição dos pixels (byte 10), largura (byte 18), altura (byte 22) e bits por pixel (byte 28).
- **Pixels:** 3 bytes cada, na ordem **B, G, R** (convertidos para R, G, B).
- **Preenchimento:** cada linha é completada até um múltiplo de 4 bytes; esses bytes são ignorados.
- **Ordem das linhas:** altura positiva significa linhas de baixo para cima; altura negativa, de cima para baixo. Isso foi essencial, porque os dois arquivos fornecidos usam formatos diferentes:
  - `toy.bmp`: 12 × **9** (de baixo para cima)
  - `0_floor.bmp`: 2500 × **−600** (de cima para baixo)

Ao final, `pixels[linha][coluna]` tem a linha 0 no topo, igual à figura do enunciado.

### 3.2 Construção do grafo (`grafo.py`)

Seguindo as regras do enunciado:

- **Cada pixel é um nó**, identificado por `id = linha × largura + coluna`. Os métodos `coordenadas(id)` e `id_no(linha, coluna)` convertem entre os dois formatos.
- **Há aresta** entre dois pixels vizinhos (cima, baixo, esquerda, direita) se **nenhum dos dois for preto**.
- **Todas as arestas têm peso 1**, por isso o peso não é armazenado.
- Representação por **listas de adjacência**: `adj[v]` é a lista de vizinhos de `v`. Nós pretos compartilham uma tupla vazia, para economizar memória na imagem de 1,5 milhão de pixels.

### 3.3 Busca em largura (`busca.py`)

1. A BFS parte do nó vermelho usando uma fila (`deque`).
2. O vetor `pai[v]` guarda de qual nó `v` foi descoberto e também marca os nós já visitados.
3. A busca termina no **primeiro nó verde** retirado da fila. Como todas as arestas têm peso 1, esse caminho é **mínimo** (menor número de passos).
4. O caminho é reconstruído do verde até o vermelho pelo vetor `pai` e depois invertido.
5. Cada par de nós consecutivos vira uma seta, pela diferença de coordenadas: linha −1 → `↑`, linha +1 → `↓`, coluna −1 → `←`, coluna +1 → `→`.
6. Se a fila esvaziar sem achar o verde, o programa informa que **não é possível deslocar o equipamento**.

Complexidade: O(V + E) para montar o grafo e O(V + E) para a BFS, sendo V o número de pixels.

---

## 4. Evidências de funcionamento

Todas as saídas abaixo foram copiadas de execuções reais do programa.

### 4.1 Imagem de exemplo `toy.bmp` (12 × 9)

**Entrada.** A grade cinza separa os pixels, ou seja, os nós do grafo. Ela é idêntica à figura do enunciado, com o equipamento em (8,3) e a área de manutenção em (0,10).

![toy.bmp original](docs/toy_original.png)

**Grafo gerado:** 108 nós e 115 arestas. Algumas verificações manuais:

| Nó | Vizinhos encontrados | Observação |
|---|---|---|
| (8,3) — vermelho | (7,3), (8,2), (8,4) | igual à figura do enunciado |
| (0,0) — canto | (1,0), (0,1) | canto tem só 2 vizinhos |
| (2,8) — branco | nenhum | cercado pela "cruz" preta |
| (1,1) — preto | nenhum | pixels pretos não têm arestas |

**Saída do terminal:**

```
Informe o arquivo bitmap: Datasets/toy.bmp
Processando...

É possível deslocar o equipamento:
↑ ↑ ↑ ↑ ↑ ↑ → → → ↑ ↑ → → → →

Total de passos: 15
```

**Resultado na interface gráfica** (caminho em azul):

![toy.bmp com caminho](docs/toy_resultado.png)

> O enunciado mostra o caminho `↑↑↑↑→→→→→→→↑↑↑↑`, que também tem **15 passos**. Os dois são caminhos mínimos. A BFS encontra um ou outro dependendo da ordem em que os vizinhos são visitados (aqui: cima, baixo, esquerda, direita). O enunciado diz que a saída "poderia ser algo nesse formato".

### 4.2 Caso sem caminho (`testes/toy_sem_caminho.bmp`)

Uma cópia do `toy.bmp` com o equipamento cercado por pixels pretos:

![toy sem caminho](docs/toy_sem_caminho.png)

```
Informe o arquivo bitmap: testes/toy_sem_caminho.bmp
Processando...

Não é possível deslocar o equipamento.
```

### 4.3 Planta real `0_floor.bmp` (2500 × 600)

**Grafo gerado:** 1.500.000 nós e 1.210.232 arestas.

A imagem tem exatamente 1 pixel vermelho e 1 pixel verde. Como são pontos de 1 pixel numa imagem enorme, eles não aparecem num visualizador de imagens comum. Ampliações da região de cada um, tiradas da imagem original:

| Equipamento — (171, 1986) | Área de manutenção — (426, 910) |
|---|---|
| ![zoom origem](docs/floor_zoom_origem.png) | ![zoom destino](docs/floor_zoom_destino.png) |

**Saída do terminal** (a linha de setas foi cortada aqui por ser muito longa):

```
Informe o arquivo bitmap: Datasets/0_floor.bmp
Processando...

É possível deslocar o equipamento:
↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ↓ ...

Total de passos: 1331
```

**Resultado na interface gráfica.** O caminho em azul atravessa a planta da direita para a esquerda; nas imagens grandes, os marcadores são ampliados para ficarem visíveis.

![0_floor.bmp com caminho](docs/floor_resultado.png)

**Verificação de que o caminho é mínimo.** As setas são 1076 `←` e 255 `↓`. A distância entre origem e destino é |426 − 171| = **255** linhas e |910 − 1986| = **1076** colunas. Nenhum caminho em grade pode ter menos passos que 255 + 1076 = **1331**, então o caminho encontrado é ótimo.

**Desempenho** (WSL, Python 3.12): leitura e montagem do grafo em cerca de 2 s, BFS em cerca de 0,25 s.

### 4.4 Tratamento de erros

```
Informe o arquivo bitmap: nada.bmp
Processando...

Arquivo não encontrado: nada.bmp
```

```
Informe o arquivo bitmap: T01 Trabalho1.pdf
Processando...

Erro: O arquivo não é um bitmap (assinatura 'BM' ausente).
```

Na interface gráfica, os mesmos erros aparecem em uma janela de aviso.

### 4.5 Verificações automáticas realizadas

Para cada caminho encontrado, foi conferido que:

- começa no pixel vermelho e termina em um pixel verde;
- nenhum passo cai em um pixel preto;
- cada passo segue uma aresta existente do grafo (pixels vizinhos).

A leitura e a escrita de BMP também foram testadas: uma imagem escrita com `escrever_bmp` e lida de novo com `ler_bmp` fica idêntica à original, nos dois arquivos.

### 4.6 Execução no Windows

O mesmo código foi executado com o Python do Windows, sem nenhuma alteração:

```
Python 3.14.4
Informe o arquivo bitmap: Datasets\toy.bmp
Processando...

É possível deslocar o equipamento:
↑ ↑ ↑ ↑ ↑ ↑ → → → ↑ ↑ → → → →

Total de passos: 15
```

O `main.py` força a saída em UTF-8 (`sys.stdout.reconfigure`), porque o terminal do Windows pode usar a codificação cp1252, que não tem os caracteres das setas.

---

## 5. Observações

- **Vizinhança de 4 direções**, sem diagonais, como na figura do grafo grade do enunciado.
- Se houver vários pixels verdes, a BFS vai até o mais próximo. Se houver vários vermelhos, é usado o último encontrado na leitura (de cima para baixo).
- A imagem salva pela interface usa as mesmas cores da entrada (vermelho e verde puros), então também pode ser aberta pelo programa. Nesse caso, porém, os marcadores ampliados viram áreas maiores de origem e destino. Para avaliar o algoritmo, use as imagens originais.
- Na interface, o tamanho da imagem é ajustado ao tamanho da janela no momento em que o arquivo é aberto.
