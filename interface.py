"""Interface gráfica (ponto extra) usando Tkinter, que já vem com o Python.

Permite escolher o bitmap, processa a imagem (grafo + BFS) e mostra a
imagem com o caminho desenhado em azul, além das setas e do total de passos.
A imagem resultante pode ser salva como BMP.

Uso: python3 interface.py
"""

import math
import os
import queue
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

from bmp import ler_bmp, escrever_bmp
from grafo import Grafo
from busca import bfs, caminho_para_setas

COR_CAMINHO = (0, 90, 255)
VERMELHO = (255, 0, 0)
VERDE = (0, 255, 0)  # verde puro, para a imagem salva continuar sendo uma entrada válida


def processar(arquivo, tela_largura, tela_altura):
    """Faz todo o trabalho pesado (roda fora da thread da interface).

    Devolve um dicionário com o resultado para a interface exibir.
    """
    largura, altura, pixels = ler_bmp(arquivo)
    grafo = Grafo(largura, altura, pixels)
    caminho = bfs(grafo)

    # Fator de escala para a imagem caber na área de exibição:
    #   reduzir > 1 -> imagem grande, mostra 1 a cada `reduzir` pixels
    #   ampliar > 1 -> imagem pequena, cada pixel vira um bloco
    reduzir = max(1, math.ceil(max(largura / tela_largura, altura / tela_altura)))
    ampliar = 1
    if reduzir == 1:
        ampliar = max(1, min(tela_largura // largura, tela_altura // altura))

    # Em imagens reduzidas o caminho de 1 pixel sumiria; desenhamos mais grosso.
    raio = reduzir // 2
    resultado = [linha[:] for linha in pixels]  # cópia para não alterar o original

    def pintar(v, cor, r):
        i, j = grafo.coordenadas(v)
        for a in range(max(0, i - r), min(altura, i + r + 1)):
            for b in range(max(0, j - r), min(largura, j + r + 1)):
                resultado[a][b] = cor

    setas = []
    if caminho is not None:
        setas = caminho_para_setas(grafo, caminho)
        for v in caminho[1:-1]:
            pintar(v, COR_CAMINHO, raio)

    # Origem e destinos com marcadores maiores, para aparecerem na tela
    raio_marcador = 3 * reduzir if reduzir > 1 else 0
    for d in grafo.destinos:
        pintar(d, VERDE, raio_marcador)
    pintar(grafo.origem, VERMELHO, raio_marcador)

    # Imagem no formato PPM (P6), que o Tkinter sabe exibir sem bibliotecas extras
    ppm = (f"P6 {largura} {altura} 255\n".encode()
           + bytes(c for linha in resultado for px in linha for c in px))

    return {
        "largura": largura,
        "altura": altura,
        "pixels": resultado,
        "setas": setas,
        "achou": caminho is not None,
        "ppm": ppm,
        "reduzir": reduzir,
        "ampliar": ampliar,
    }


class Aplicacao:
    def __init__(self, raiz):
        self.raiz = raiz
        self.resultado = None
        self.imagem = None  # referência mantida para o Tk não descartar a imagem
        self.fila = queue.Queue()

        raiz.title("Deslocamento de equipamentos - BFS")
        raiz.geometry("1200x800")

        barra = tk.Frame(raiz, padx=8, pady=8)
        barra.pack(fill="x")
        self.botao_abrir = tk.Button(barra, text="Abrir bitmap...", command=self.abrir)
        self.botao_abrir.pack(side="left")
        self.botao_salvar = tk.Button(barra, text="Salvar imagem com caminho...",
                                      command=self.salvar, state="disabled")
        self.botao_salvar.pack(side="left", padx=8)
        self.status = tk.Label(barra, text="Escolha um arquivo .bmp para começar.",
                               anchor="w")
        self.status.pack(side="left", fill="x", expand=True, padx=8)

        legenda = tk.Frame(raiz, padx=8)
        legenda.pack(fill="x")
        for cor, texto in [("#ff0000", "Equipamento"), ("#00ff00", "Área de manutenção"),
                           ("#005aff", "Caminho"), ("#000000", "Obstáculo")]:
            tk.Label(legenda, bg=cor, width=2).pack(side="left")
            tk.Label(legenda, text=texto).pack(side="left", padx=(4, 16))

        self.canvas = tk.Canvas(raiz, bg="#dddddd", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=8, pady=8)

        tk.Label(raiz, text="Passos:", anchor="w", padx=8).pack(fill="x")
        quadro_texto = tk.Frame(raiz, padx=8, pady=4)
        quadro_texto.pack(fill="x")
        self.texto = tk.Text(quadro_texto, height=5, wrap="word", font=("DejaVu Sans", 12))
        rolagem = tk.Scrollbar(quadro_texto, command=self.texto.yview)
        self.texto.configure(yscrollcommand=rolagem.set, state="disabled")
        rolagem.pack(side="right", fill="y")
        self.texto.pack(side="left", fill="x", expand=True)

    def abrir(self):
        arquivo = filedialog.askopenfilename(
            title="Escolha o bitmap",
            filetypes=[("Bitmap", "*.bmp"), ("Todos os arquivos", "*")],
        )
        if not arquivo:
            return

        self.raiz.update_idletasks()
        area_largura = max(100, self.canvas.winfo_width())
        area_altura = max(100, self.canvas.winfo_height())

        self.botao_abrir.configure(state="disabled")
        self.botao_salvar.configure(state="disabled")
        self.status.configure(text=f"Processando {os.path.basename(arquivo)}...")

        # O processamento roda em outra thread para a janela não travar
        def tarefa():
            try:
                self.fila.put(("ok", processar(arquivo, area_largura, area_altura)))
            except Exception as erro:  # mostra qualquer erro na interface
                self.fila.put(("erro", erro))

        threading.Thread(target=tarefa, daemon=True).start()
        self.raiz.after(100, self.verificar_fila)

    def verificar_fila(self):
        try:
            tipo, valor = self.fila.get_nowait()
        except queue.Empty:
            self.raiz.after(100, self.verificar_fila)
            return

        self.botao_abrir.configure(state="normal")
        if tipo == "erro":
            self.status.configure(text="Erro ao processar o arquivo.")
            messagebox.showerror("Erro", str(valor))
            return
        self.exibir(valor)

    def exibir(self, r):
        self.resultado = r
        self.botao_salvar.configure(state="normal")

        imagem = tk.PhotoImage(data=r["ppm"], format="PPM")
        if r["reduzir"] > 1:
            imagem = imagem.subsample(r["reduzir"])
        elif r["ampliar"] > 1:
            imagem = imagem.zoom(r["ampliar"])
        self.imagem = imagem

        self.canvas.delete("all")
        cx = self.canvas.winfo_width() // 2
        cy = self.canvas.winfo_height() // 2
        self.canvas.create_image(cx, cy, image=imagem, anchor="center")

        if r["achou"]:
            msg = f"É possível deslocar o equipamento: {len(r['setas'])} passos."
            texto = " ".join(r["setas"])
        else:
            msg = "Não é possível deslocar o equipamento."
            texto = msg
        self.status.configure(text=f"{msg}  (imagem {r['largura']}x{r['altura']})")

        self.texto.configure(state="normal")
        self.texto.delete("1.0", "end")
        self.texto.insert("1.0", texto)
        self.texto.configure(state="disabled")

    def salvar(self):
        if self.resultado is None:
            return
        arquivo = filedialog.asksaveasfilename(
            title="Salvar imagem com caminho",
            defaultextension=".bmp",
            filetypes=[("Bitmap", "*.bmp")],
        )
        if arquivo:
            r = self.resultado
            escrever_bmp(arquivo, r["largura"], r["altura"], r["pixels"])
            self.status.configure(text=f"Imagem salva em {arquivo}")


def main():
    raiz = tk.Tk()
    Aplicacao(raiz)
    raiz.mainloop()


if __name__ == "__main__":
    main()
