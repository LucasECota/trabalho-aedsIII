"""Trabalho Prático I - CSI105 Algoritmos e Estruturas de Dados III.

Lê um bitmap de uma planta 2D, monta o grafo grade correspondente e usa
busca em largura para encontrar um caminho do equipamento (pixel vermelho)
até a área de manutenção (pixel verde).

Uso: python3 main.py
"""

import sys

from bmp import ler_bmp
from grafo import Grafo
from busca import bfs, caminho_para_setas


def main():
    # No Windows a saída pode usar uma codificação antiga (cp1252), que não
    # tem as setas; forçamos UTF-8 para funcionar em qualquer sistema.
    sys.stdout.reconfigure(encoding="utf-8")

    arquivo = input("Informe o arquivo bitmap: ").strip()
    print("Processando...")

    try:
        largura, altura, pixels = ler_bmp(arquivo)
        grafo = Grafo(largura, altura, pixels)
        caminho = bfs(grafo)
    except FileNotFoundError:
        print(f"\nArquivo não encontrado: {arquivo}")
        return
    except ValueError as erro:
        print(f"\nErro: {erro}")
        return

    print()
    if caminho is None:
        print("Não é possível deslocar o equipamento.")
    else:
        setas = caminho_para_setas(grafo, caminho)
        print("É possível deslocar o equipamento:")
        print(" ".join(setas))
        print(f"\nTotal de passos: {len(setas)}")


if __name__ == "__main__":
    main()
