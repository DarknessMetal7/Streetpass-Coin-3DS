#!/usr/bin/env python3
"""Sons originais do Streetpass Coin 3DS, sintetizados por codigo.

- romfs/bgm.wav: metal em loop (PCM16 mono 22050 Hz), riff palm-mute
  em Mi menor com bateria e brilho de moeda no fim do ciclo. O loop
  e exato: 8 compassos a 132 BPM, sem cauda sobrando.
- banner.wav: som do banner do .cia (stereo 44100 Hz 16-bit, 2,8 s):
  arpejo de moedas + acorde de potencia metal.

Nada de sample de terceiros: tudo oscilador + ruido filtrado.
"""
import math
import os
import random
import struct
import wave

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rnd = random.Random(300)


def salvar_wav(caminho, amostras, taxa, canais):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with wave.open(caminho, "wb") as w:
        w.setnchannels(canais)
        w.setsampwidth(2)
        w.setframerate(taxa)
        frames = b"".join(struct.pack("<h", max(-32767, min(32767, int(a))))
                          for a in amostras)
        w.writeframes(frames)


def nota(semitons_de_la4):
    return 440.0 * (2.0 ** (semitons_de_la4 / 12.0))


# Mi menor: E2=-29, G2=-26, A2=-24, B2=-22, D3=-19, E3=-17 (de La4)
E2, G2, A2, B2, D3, E3 = -29, -26, -24, -22, -19, -17


def guitarra(buf, taxa, inicio, dur, freq, ganho=0.5, palm=True):
    """Power chord distorcido (fundamental + quinta + oitava)."""
    n0 = int(inicio * taxa)
    n = int(dur * taxa)
    for i in range(n):
        t = i / taxa
        env = math.exp(-t * (14.0 if palm else 5.0))
        v = 0.0
        for mult, g in ((1.0, 1.0), (1.5, 0.7), (2.0, 0.55), (3.0, 0.25)):
            v += g * math.sin(2 * math.pi * freq * mult * t)
        v = math.tanh(v * 2.6)  # saturacao
        if n0 + i < len(buf):
            buf[n0 + i] += v * env * ganho


def baixo(buf, taxa, inicio, dur, freq, ganho=0.42):
    n0 = int(inicio * taxa)
    n = int(dur * taxa)
    for i in range(n):
        t = i / taxa
        env = math.exp(-t * 6.0)
        v = math.sin(2 * math.pi * freq * t) + \
            0.35 * math.sin(4 * math.pi * freq * t)
        if n0 + i < len(buf):
            buf[n0 + i] += v * env * ganho


def bumbo(buf, taxa, inicio, ganho=0.85):
    n0 = int(inicio * taxa)
    n = int(0.16 * taxa)
    for i in range(n):
        t = i / taxa
        f = 130.0 * math.exp(-t * 22.0) + 42.0
        v = math.sin(2 * math.pi * f * t) * math.exp(-t * 16.0)
        if n0 + i < len(buf):
            buf[n0 + i] += v * ganho


def caixa(buf, taxa, inicio, ganho=0.5):
    n0 = int(inicio * taxa)
    n = int(0.13 * taxa)
    for i in range(n):
        t = i / taxa
        v = (rnd.uniform(-1, 1) * 0.8 +
             0.5 * math.sin(2 * math.pi * 190 * t)) * math.exp(-t * 26.0)
        if n0 + i < len(buf):
            buf[n0 + i] += v * ganho


def chimbal(buf, taxa, inicio, ganho=0.16, aberto=False):
    n0 = int(inicio * taxa)
    n = int((0.22 if aberto else 0.05) * taxa)
    ant = 0.0
    for i in range(n):
        t = i / taxa
        ruido = rnd.uniform(-1, 1)
        v = (ruido - ant) * math.exp(-t * (14.0 if aberto else 60.0))
        ant = ruido
        if n0 + i < len(buf):
            buf[n0 + i] += v * ganho


def moeda_som(buf, taxa, inicio, freq, ganho=0.22, canal=None):
    """Brilho de moeda: dois senos agudos com decay rapido."""
    n0 = int(inicio * taxa)
    n = int(0.35 * taxa)
    for i in range(n):
        t = i / taxa
        v = (math.sin(2 * math.pi * freq * t) +
             0.6 * math.sin(2 * math.pi * freq * 1.51 * t)) * \
            math.exp(-t * 18.0)
        pos = n0 + i
        if canal is None:
            if pos < len(buf):
                buf[pos] += v * ganho
        else:
            if pos * 2 + canal < len(buf):
                buf[pos * 2 + canal] += v * ganho


def gerar_bgm():
    taxa = 22050
    bpm = 132.0
    batida = 60.0 / bpm
    compassos = 8
    dur = compassos * 4 * batida
    buf = [0.0] * int(dur * taxa)

    # Progressao por compasso: Em Em G A / Em Em D B (power chords)
    raizes = [E2, E2, G2, A2, E2, E2, D3 - 12, B2]
    for c in range(compassos):
        base = c * 4 * batida
        raiz = nota(raizes[c])
        # riff palm-mute em colcheias: raiz raiz oitava raiz...
        padrao = [1.0, 1.0, 2.0, 1.0, 1.0, 1.5, 1.0, 2.0]
        for s in range(8):
            t = base + s * batida / 2
            guitarra(buf, taxa, t, batida / 2 * 0.95, raiz * padrao[s],
                     ganho=0.46, palm=True)
            baixo(buf, taxa, t, batida / 2 * 0.9, raiz / 2, ganho=0.34)
            chimbal(buf, taxa, t, ganho=0.13, aberto=(s == 7))
        # acorde aberto no 1, bateria
        guitarra(buf, taxa, base, batida * 1.6, raiz, ganho=0.4,
                 palm=False)
        for b in range(4):
            t = base + b * batida
            if b in (0, 2):
                bumbo(buf, taxa, t)
            if b in (1, 3):
                caixa(buf, taxa, t)
        bumbo(buf, taxa, base + 3.5 * batida, ganho=0.6)

    # brilho de moedas no ultimo compasso (assinatura do app)
    base = 7 * 4 * batida
    for i, semi in enumerate([12, 16, 19, 24]):
        moeda_som(buf, taxa, base + i * batida / 2, nota(semi), ganho=0.16)

    pico = max(abs(v) for v in buf) or 1.0
    amostras = [v / pico * 0.88 * 32767 for v in buf]
    salvar_wav(os.path.join(RAIZ, "romfs", "bgm.wav"), amostras, taxa, 1)
    print(f"bgm.wav: {dur:.2f}s mono {taxa}Hz loop exato {compassos} compassos")


def gerar_banner():
    taxa = 44100
    dur = 2.8
    n = int(dur * taxa)
    buf = [0.0] * (n * 2)
    mono = [0.0] * n
    # acorde de potencia Mi com bateria
    guitarra(mono, taxa, 0.02, 1.4, nota(E2), ganho=0.55, palm=False)
    guitarra(mono, taxa, 0.02, 1.4, nota(E2) * 1.005, ganho=0.4, palm=False)
    baixo(mono, taxa, 0.02, 1.2, nota(E2) / 2, ganho=0.4)
    bumbo(mono, taxa, 0.02)
    caixa(mono, taxa, 0.46)
    bumbo(mono, taxa, 0.90, ganho=0.7)
    for i in range(n):
        buf[i * 2] += mono[i]
        buf[i * 2 + 1] += mono[i]
    # arpejo de moedas subindo, alternando canais
    for i, semi in enumerate([12, 16, 19, 24, 28]):
        moeda_som(buf, taxa, 0.10 + i * 0.16, nota(semi), ganho=0.30,
                  canal=i % 2)
    moeda_som(buf, taxa, 1.05, nota(24), ganho=0.34, canal=0)
    moeda_som(buf, taxa, 1.05, nota(24), ganho=0.34, canal=1)
    # fade-out suave no fim
    for i in range(n):
        t = i / taxa
        if t > dur - 0.4:
            g = (dur - t) / 0.4
            buf[i * 2] *= g
            buf[i * 2 + 1] *= g
    pico = max(abs(v) for v in buf) or 1.0
    amostras = [v / pico * 0.9 * 32767 for v in buf]
    salvar_wav(os.path.join(RAIZ, "banner.wav"), amostras, taxa, 2)
    print(f"banner.wav: {dur}s stereo {taxa}Hz")


if __name__ == "__main__":
    gerar_bgm()
    gerar_banner()
