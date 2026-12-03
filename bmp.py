"""Leitura de arquivos bitmap (.bmp) de 24 bits sem bibliotecas externas.

Formato BMP (o que importa aqui):
  - Cabeçalho do arquivo (14 bytes): assinatura 'BM' e, no byte 10,
    o deslocamento onde começam os pixels.
  - Cabeçalho DIB (BITMAPINFOHEADER, 40 bytes): largura (byte 18),
    altura (byte 22), bits por pixel (byte 28) e compressão (byte 30).
  - Pixels: cada pixel ocupa 3 bytes na ordem B, G, R. Cada linha é
    completada com bytes de preenchimento até ter tamanho múltiplo de 4.
  - Se a altura for positiva, as linhas estão gravadas de baixo para cima;
    se for negativa, de cima para baixo.
"""

import struct


def ler_bmp(caminho):
    """Lê um BMP de 24 bits e devolve (largura, altura, pixels).

    pixels[linha][coluna] é uma tupla (R, G, B), com a linha 0 no topo
    da imagem, como na figura do enunciado.
    """
    with open(caminho, "rb") as f:
        dados = f.read()

    if dados[0:2] != b"BM":
        raise ValueError("O arquivo não é um bitmap (assinatura 'BM' ausente).")

    inicio_pixels = struct.unpack_from("<I", dados, 10)[0]
    largura = struct.unpack_from("<i", dados, 18)[0]
    altura = struct.unpack_from("<i", dados, 22)[0]
    bits_por_pixel = struct.unpack_from("<H", dados, 28)[0]
    compressao = struct.unpack_from("<I", dados, 30)[0]

    if bits_por_pixel != 24 or compressao != 0:
        raise ValueError("Apenas bitmaps de 24 bits sem compressão são suportados.")

    de_cima_para_baixo = altura < 0
    altura = abs(altura)

    # Cada linha tem largura*3 bytes, arredondado para múltiplo de 4.
    bytes_por_linha = (largura * 3 + 3) // 4 * 4

    pixels = []
    for i in range(altura):
        # Linha i da imagem (0 = topo) -> linha correspondente no arquivo.
        linha_arquivo = i if de_cima_para_baixo else altura - 1 - i
        base = inicio_pixels + linha_arquivo * bytes_por_linha
        linha = []
        for j in range(largura):
            b, g, r = dados[base + 3 * j: base + 3 * j + 3]
            linha.append((r, g, b))
        pixels.append(linha)

    return largura, altura, pixels


def escrever_bmp(caminho, largura, altura, pixels):
    """Grava pixels[linha][coluna] = (R, G, B) como BMP de 24 bits.

    As linhas são gravadas de baixo para cima (altura positiva), que é o
    formato mais comum e aceito por qualquer visualizador.
    """
    bytes_por_linha = (largura * 3 + 3) // 4 * 4
    preenchimento = b"\0" * (bytes_por_linha - largura * 3)
    tamanho_pixels = bytes_por_linha * altura

    cabecalho_arquivo = struct.pack("<2sIHHI", b"BM", 54 + tamanho_pixels, 0, 0, 54)
    cabecalho_dib = struct.pack(
        "<IiiHHIIiiII",
        40,              # tamanho deste cabeçalho
        largura,
        altura,          # positiva: linhas de baixo para cima
        1,               # planos de cor
        24,              # bits por pixel
        0,               # sem compressão
        tamanho_pixels,
        2835, 2835,      # resolução (72 DPI), não usada aqui
        0, 0,            # paleta: não usada em 24 bits
    )

    with open(caminho, "wb") as f:
        f.write(cabecalho_arquivo)
        f.write(cabecalho_dib)
        for i in range(altura - 1, -1, -1):
            linha = bytearray()
            for r, g, b in pixels[i]:
                linha += bytes((b, g, r))
            f.write(linha)
            f.write(preenchimento)
