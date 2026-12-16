#!/usr/bin/env python3
"""Render fiel das telas do app construido (mesmas coordenadas,
cores e textos do source/main.c), pra mostrar o resultado antes
do teste no 3DS. O numero de moedas e ilustrativo."""
import os
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

BG = (7, 5, 18); PANEL = (18, 13, 38); PANEL2 = (27, 18, 54)
LINE = (91, 55, 160); PURPLE = (147, 82, 255); VIOLET = (196, 132, 255)
WHITE = (248, 246, 255); GRAY = (190, 181, 220); GOLD = (255, 196, 48)
GOLD2 = (214, 144, 16); GREEN = (82, 230, 142); DARK = (8, 6, 18)
HEADER = (13, 8, 31)


def fonte(escala):
    return ImageFont.truetype(SANS, max(9, int(30 * escala)))


def centro(d, s, cx, y, escala, cor):
    d.text((cx, y), s, font=fonte(escala), fill=cor, anchor="ma")


def cabecalho(d, largura, titulo):
    d.rectangle([0, 0, largura, 34], fill=HEADER)
    d.rectangle([0, 34, largura, 36], fill=PURPLE)
    centro(d, titulo, largura / 2, 6, 0.62, WHITE)


def rodape(d, largura, s, cor=GRAY):
    d.rectangle([0, 218, largura, 240], fill=HEADER)
    d.rectangle([0, 218, largura, 219], fill=LINE)
    centro(d, s, largura / 2, 221, 0.42, cor)


def painel(d, x, y, w, h, fill, borda):
    d.rectangle([x, y, x + w, y + h], fill=fill, outline=borda, width=2)


def moeda(d, cx, cy, r):
    for rr, cor in [(r + 4, PURPLE), (r, GOLD2), (r - 5, GOLD),
                    (r - 13, GOLD2), (r - 16, GOLD)]:
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=cor)
    d.text((cx, cy), "300", font=fonte(0.72), fill=DARK, anchor="mm")


def topo(estado, moedas=42):
    img = Image.new("RGB", (400, 240), BG)
    d = ImageDraw.Draw(img)
    cabecalho(d, 400, "Streetpass Coin 3DS")
    moeda(d, 200, 108, 46)
    if estado == "sucesso":
        centro(d, "Pronto! Moedas cheias!", 200, 168, 0.62, GREEN)
        centro(d, "Agora voce tem 300 Play Coins.", 200, 194, 0.48, WHITE)
    else:
        centro(d, f"Moedas atuais: {moedas} de 300", 200, 170, 0.60, WHITE)
        centro(d, "Aperte A pra encher ate 300.", 200, 196, 0.48, GRAY)
    rodape(d, 400, "By DarknessMetal7", VIOLET)
    return img


def botao(d, x, y, w, h, rotulo, destaque):
    painel(d, x, y, w, h, PURPLE if destaque else PANEL2,
           GREEN if destaque else LINE)
    centro(d, rotulo, x + w / 2, y + h / 2 - 10, 0.52, WHITE)


def baixo(estado):
    img = Image.new("RGB", (320, 240), BG)
    d = ImageDraw.Draw(img)
    cabecalho(d, 320, "Play Coins do StreetPass")
    if estado == "sucesso":
        painel(d, 20, 52, 280, 76, PANEL, GREEN)
        centro(d, "300 moedas no bolso!", 160, 66, 0.58, GREEN)
        centro(d, "Gasta com sabedoria, amigao.", 160, 96, 0.44, GRAY)
        botao(d, 20, 142, 280, 48, "B: SAIR", True)
        rodape(d, 320, "X reler  |  B sair")
    else:
        painel(d, 20, 52, 280, 64, PANEL, LINE)
        centro(d, "Enche as Play Coins ate o", 160, 60, 0.46, GRAY)
        centro(d, "maximo do sistema: 300.", 160, 84, 0.46, GRAY)
        botao(d, 20, 130, 280, 52, "A: ENCHER ATE 300", True)
        botao(d, 20, 190, 134, 24, "X: RELER", False)
        botao(d, 166, 190, 134, 24, "B: SAIR", False)
        rodape(d, 320, "A encher  |  X reler  |  B sair")
    return img


def main():
    W, H = 760, 600
    img = Image.new("RGB", (W, H), (16, 12, 30))
    d = ImageDraw.Draw(img)
    d.text((W // 2, 10), "Streetpass Coin 3DS - telas do app (render fiel)",
           font=fonte(0.62), fill=WHITE, anchor="ma")
    d.text((200, 42), "Tela de cima", font=fonte(0.48), fill=VIOLET,
           anchor="ma")
    d.text((560, 42), "Tela de baixo", font=fonte(0.48), fill=VIOLET,
           anchor="ma")
    img.paste(topo("pronto"), (0, 68))
    img.paste(baixo("pronto"), (400, 68))
    d.text((200, 316), "Depois de encher", font=fonte(0.48), fill=GREEN,
           anchor="ma")
    img.paste(topo("sucesso"), (0, 340))
    img.paste(baixo("sucesso"), (400, 340))
    # recorta o excesso de altura
    img = img.crop((0, 0, W, 340 + 240))
    caminho = os.path.join(RAIZ, "resultado", "telas-resultado.png")
    img.save(caminho)
    print("render ok:", caminho, img.size)


if __name__ == "__main__":
    main()
