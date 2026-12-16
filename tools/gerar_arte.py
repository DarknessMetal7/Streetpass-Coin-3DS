#!/usr/bin/env python3
"""Arte original do Streetpass Coin 3DS, desenhada por codigo (PIL).

Gera 3 opcoes de banner (256x128) e 3 de icone (48x48) pra o Guigo
escolher. A opcao 1 e a instalada no build (banner.png/icon.png).
Banner: nome do app + 'By DarknessMetal7' em fonte gotica negrito,
preto com contorno roxo, um pouco menor (regra da casa).
Nada de asset oficial: moeda, arcos e fundo sao desenho nosso.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOTICA = os.path.expanduser("~/workspace/fonts/UnifrakturCook-Bold.ttf")
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

PRETO = (7, 5, 18)
ROXO = (147, 82, 255)
ROXO_ESC = (60, 25, 110)
VIOLETA = (196, 132, 255)
OURO = (255, 196, 48)
OURO_ESC = (190, 120, 10)
VERDE = (70, 220, 130)
BRANCO = (248, 246, 255)


def fundo(w, h, cor_topo, cor_base):
    img = Image.new("RGB", (w, h), cor_base)
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(h - 1, 1)
        d.line([(0, y), (w, y)],
               fill=tuple(int(cor_topo[i] + (cor_base[i] - cor_topo[i]) * t)
                          for i in range(3)))
    return img


def moeda(d, cx, cy, r, texto="300", cor_texto=(60, 35, 0)):
    d.ellipse([cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3],
              fill=ROXO_ESC)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=OURO_ESC)
    d.ellipse([cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4], fill=OURO)
    d.ellipse([cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10],
              outline=OURO_ESC, width=2)
    if texto:
        f = ImageFont.truetype(SANS_B, max(10, int(r * 0.62)))
        d.text((cx, cy), texto, font=f, fill=cor_texto, anchor="mm")
    # brilho
    d.ellipse([cx - r * 0.62, cy - r * 0.78, cx - r * 0.18, cy - r * 0.42],
              fill=(255, 236, 170))


def arcos(d, cx, cy, cor=VERDE):
    for r in (16, 26, 36):
        d.arc([cx - r, cy - r, cx + r, cy + r], start=-55, end=55,
              fill=cor, width=4)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=cor)


def estrelas(d, w, h, n=40, semente=7):
    import random
    rnd = random.Random(semente)
    for _ in range(n):
        x, y = rnd.randrange(w), rnd.randrange(h)
        b = rnd.randrange(70, 200)
        d.point((x, y), fill=(b, b, min(255, b + 40)))


def autor(d, cx, y, tamanho=17):
    f = ImageFont.truetype(GOTICA, tamanho)
    d.text((cx, y), "By DarknessMetal7", font=f, fill=(0, 0, 0),
           anchor="ma", stroke_width=2, stroke_fill=ROXO)


def titulo(d, cx, y, linhas, tamanho=25):
    f = ImageFont.truetype(SANS_B, tamanho)
    for i, linha in enumerate(linhas):
        d.text((cx, y + i * (tamanho + 3)), linha, font=f, fill=BRANCO,
               anchor="ma", stroke_width=2, stroke_fill=ROXO_ESC)


def banner1():
    img = fundo(256, 128, (26, 12, 54), PRETO)
    d = ImageDraw.Draw(img)
    estrelas(d, 256, 128)
    moeda(d, 52, 64, 40)
    titulo(d, 168, 22, ["Streetpass", "Coin 3DS"], 24)
    autor(d, 168, 88, 17)
    return img


def banner2():
    img = fundo(256, 128, (6, 34, 22), (4, 10, 8))
    d = ImageDraw.Draw(img)
    estrelas(d, 256, 128, 25, 11)
    moeda(d, 44, 78, 30, "")
    moeda(d, 82, 50, 34, "300")
    arcos(d, 118, 34)
    titulo(d, 182, 30, ["Streetpass", "Coin 3DS"], 21)
    autor(d, 182, 90, 16)
    return img


def banner3():
    img = fundo(256, 128, (38, 10, 66), (10, 4, 24))
    d = ImageDraw.Draw(img)
    estrelas(d, 256, 128, 30, 23)
    # anel de cofre roxo atras da moeda
    d.ellipse([8, 14, 108, 114], outline=ROXO, width=5)
    d.ellipse([16, 22, 100, 106], outline=VIOLETA, width=2)
    moeda(d, 58, 64, 34)
    titulo(d, 182, 24, ["Streetpass", "Coin 3DS"], 21)
    f = ImageFont.truetype(SANS_B, 13)
    d.text((182, 78), "300 moedas!", font=f, fill=VERDE, anchor="ma")
    autor(d, 182, 96, 15)
    return img


def icone1():
    img = fundo(48, 48, (26, 12, 54), PRETO)
    d = ImageDraw.Draw(img)
    moeda(d, 24, 24, 18, "300")
    return img


def icone2():
    img = fundo(48, 48, (6, 34, 22), (4, 10, 8))
    d = ImageDraw.Draw(img)
    moeda(d, 19, 29, 14, "")
    arcos(d, 30, 18)
    return img


def icone3():
    img = fundo(48, 48, (38, 10, 66), (10, 4, 24))
    d = ImageDraw.Draw(img)
    d.ellipse([3, 3, 45, 45], outline=ROXO, width=3)
    moeda(d, 24, 24, 15, "300")
    return img


def prancha():
    """Prancha das opcoes (rotulada como opcoes, nao e o resultado)."""
    W, H = 560, 560
    img = Image.new("RGB", (W, H), (16, 12, 30))
    d = ImageDraw.Draw(img)
    f_t = ImageFont.truetype(SANS_B, 22)
    f = ImageFont.truetype(SANS_B, 15)
    d.text((W // 2, 14), "OPCOES de banner e icone (escolher depois)",
           font=f_t, fill=BRANCO, anchor="ma")
    nomes = ["Opcao 1 - Moeda roxa (instalada no build)",
             "Opcao 2 - Verde StreetPass",
             "Opcao 3 - Cofre roxo 300"]
    for i in range(3):
        y = 58 + i * 166
        b = Image.open(os.path.join(RAIZ, "banner-opcoes",
                                    f"banner-{i+1}.png"))
        ic = Image.open(os.path.join(RAIZ, "icon-opcoes",
                                     f"icon-{i+1}.png"))
        d.text((24, y), nomes[i], font=f, fill=VIOLETA)
        img.paste(b, (24, y + 24))
        img.paste(ic.resize((96, 96), Image.NEAREST), (320, y + 24))
        d.text((368, y + 126), "icone 48x48 (ampliado)", font=f,
               fill=(170, 160, 200), anchor="ma")
    img.save(os.path.join(RAIZ, "resultado", "opcoes-banner-icone.png"))


def main():
    os.makedirs(os.path.join(RAIZ, "banner-opcoes"), exist_ok=True)
    os.makedirs(os.path.join(RAIZ, "icon-opcoes"), exist_ok=True)
    os.makedirs(os.path.join(RAIZ, "resultado"), exist_ok=True)
    for i, fn in enumerate([banner1, banner2, banner3], 1):
        fn().save(os.path.join(RAIZ, "banner-opcoes", f"banner-{i}.png"))
    for i, fn in enumerate([icone1, icone2, icone3], 1):
        fn().save(os.path.join(RAIZ, "icon-opcoes", f"icon-{i}.png"))
    # opcao padrao instalada no build: opcao 1
    banner1().save(os.path.join(RAIZ, "banner.png"))
    icone1().save(os.path.join(RAIZ, "icon.png"))
    prancha()
    print("arte ok: 3 banners, 3 icones, prancha, banner.png/icon.png (opcao 1)")


if __name__ == "__main__":
    main()
