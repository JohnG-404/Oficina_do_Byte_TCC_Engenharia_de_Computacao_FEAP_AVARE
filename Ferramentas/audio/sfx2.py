"""Rodada 2: versões mais suaves e menos 'jogo de celular' (timbres quentes, sem brilho, pouco reverb)."""
import sys, os, json
import numpy as np
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(__file__))
from synth import SR, mtof, write_ogg
from sfx import T, sweep, env, noise, mix, finish, porta_abrir, porta_fechar


def lp(x, f, order=2):
    return sosfilt(butter(order, f, fs=SR, output="sos"), x)


def soft_tone(f, d, atk=0.012, tau=0.25, h2=0.12, h3=0.03):
    """Nota redonda tipo 'mallet de feltro': seno com poucos harmônicos."""
    t = T(d)
    x = np.sin(2 * np.pi * f * t) + h2 * np.sin(4 * np.pi * f * t) * np.exp(-t / (tau * 0.4)) + \
        h3 * np.sin(6 * np.pi * f * t) * np.exp(-t / (tau * 0.2))
    return x * np.minimum(t / atk, 1) * np.exp(-t / tau)


def warm_chord(ms, d, atk=0.25, rel=0.8, vel=0.3):
    t = T(d + rel * 2)
    out = np.zeros(len(t))
    for i, m in enumerate(ms):
        f = mtof(m)
        for det in (-0.003, 0.003):
            fv = f * (1 + det)
            out += (np.sin(2 * np.pi * fv * t) + 0.25 * np.sin(4 * np.pi * fv * t) + 0.06 * np.sin(6 * np.pi * fv * t))
    e = np.minimum(t / atk, 1) * np.where(t > d, np.exp(-(t - d) / rel * 2.5), 1)
    return out * e * vel / len(ms)


def ep_note(f, d, vel=0.5):
    t = T(d + 1.0)
    idx = 0.8 * vel * np.exp(-t / 0.2) + 0.1
    x = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    e = np.minimum(t / 0.006, 1) * np.exp(-t / 1.2) * np.where(t > d, np.exp(-(t - d) / 0.3), 1)
    return x * e * vel


def seq(fn, ms, gap, **kw):
    return mix(*[(i * gap, fn(mtof(m), **kw)) for i, m in enumerate(ms) if m is not None])


# ------------------------------------------------------------------ novos
def encaixe(v):
    if v == 4:  # "toc" de madeira abafado
        x = mix((0, noise(0.03, 300, 2500, seed=201) * env(0.03, 0.0005, 0.006) * 0.5),
                (0, soft_tone(520, 0.12, atk=0.001, tau=0.035, h2=0.3)))
    elif v == 5:  # peça de feltro assentando (grave e curto)
        x = mix((0, soft_tone(330, 0.2, atk=0.002, tau=0.05, h2=0.2)),
                (0, noise(0.04, 150, 900, seed=202) * env(0.04, 0.001, 0.01) * 0.4))
    else:  # desliza e encaixa
        slide = noise(0.12, 800, 2500, seed=203) * env(0.12, 0.05, 0.02) * 0.15
        x = mix((0, slide), (0.1, soft_tone(440, 0.15, atk=0.001, tau=0.04, h2=0.25)),
                (0.1, noise(0.02, 400, 2000, seed=204) * env(0.02, 0.0005, 0.005) * 0.3))
    return finish(lp(x, 3000), -9, room=0.04)


def acerto(v):
    if v == 4:  # uma nota redonda
        x = soft_tone(mtof(76), 0.8, atk=0.01, tau=0.3)
    elif v == 5:  # duas notas subindo uma quarta, bem macias
        x = mix((0, soft_tone(mtof(72), 0.5, atk=0.015, tau=0.2)), (0.1, soft_tone(mtof(77), 0.8, atk=0.015, tau=0.3)))
    else:  # acorde curto de piano elétrico
        x = sum(ep_note(mtof(m), 0.35, 0.35) for m in (60, 64, 67))
    return finish(lp(x, 3500), -9, room=0.1)


def puzzle_resolvido(v):
    if v == 3:  # acorde quente de piano elétrico
        x = sum(ep_note(mtof(m), 1.2, 0.3) for m in (60, 64, 67, 71))
    else:  # três notas calmas com um pad baixo
        x = mix((0, seq(lambda f: soft_tone(f, 0.9, atk=0.02, tau=0.35), [67, 72, 76], 0.18)),
                (0, warm_chord([48, 55], 1.0, atk=0.3, rel=0.6, vel=0.25)))
    return finish(lp(x, 3500), -7, room=0.15)


def fase_completa(v):
    if v == 4:  # pad que abre e resolve
        x = mix((0, warm_chord([55, 62, 67, 71], 0.9, atk=0.35, rel=0.7, vel=0.35)),
                (0.9, warm_chord([48, 55, 64, 72], 1.4, atk=0.3, rel=1.0, vel=0.35)))
    elif v == 5:  # piano elétrico lento
        x = mix((0, seq(lambda f: ep_note(f, 1.2, 0.35), [60, 64, 67, 72], 0.22)),
                (0.2, warm_chord([48, 55, 64], 1.6, atk=0.5, rel=1.0, vel=0.2)))
    else:  # frase grave que "fecha" (5-4-3-1)
        x = mix((0, seq(lambda f: soft_tone(f, 1.0, atk=0.015, tau=0.4), [67, 65, 64, None, 60], 0.24)),
                (0.96, warm_chord([48, 55, 64], 1.4, atk=0.2, rel=1.0, vel=0.25)))
    return finish(lp(x, 3500), -5, room=0.2)


def coletar(v):
    if v == 3:  # "pop" macio
        x = sweep(600, 820, 0.06) * env(0.06, 0.003, 0.02)
    else:  # nota curta de feltro
        x = soft_tone(mtof(79), 0.3, atk=0.004, tau=0.08, h2=0.15)
    return finish(lp(x, 3000), -10, room=0.05)


def alavanca(v):
    if v == 3:  # catraca de metal + trava
        clicks = [(i * 0.045, noise(0.02, 2000, 6000, seed=230 + i) * env(0.02, 0.0005, 0.004) * (0.35 + 0.1 * i))
                  for i in range(3)]
        clunk = mix((0, sweep(160, 90, 0.12) * env(0.12, 0.001, 0.035)),
                    (0, noise(0.05, 500, 3000, seed=235) * env(0.05, 0.0005, 0.01) * 0.7),
                    (0, soft_tone(1150, 0.2, atk=0.001, tau=0.05, h2=0.0, h3=0.0) * 0.12))
        x = mix(*clicks, (0.16, clunk))
    else:  # alavanca pesada: rangido curto e "clac"
        t = T(0.22)
        fr = noise(0.22, 400, 1600, seed=240) * (1 + 0.6 * np.sin(2 * np.pi * 35 * t)) * env(0.22, 0.05, 0.08) * 0.35
        clunk = mix((0, sweep(140, 80, 0.14) * env(0.14, 0.001, 0.04)),
                    (0, noise(0.06, 300, 2500, seed=241) * env(0.06, 0.0005, 0.012) * 0.8))
        x = mix((0, fr), (0.2, clunk))
    return finish(x, -7, room=0.08)


def laser_ligar(v):
    t = T(0.45)
    if v == 3:  # energia subindo com zumbido elétrico
        f = 90 * (8 ** (np.minimum(t / 0.3, 1)))
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.sin(ph + 1.5 * np.sin(2 * ph)) * np.minimum(t / 0.03, 1) * np.where(t > 0.3, np.exp(-(t - 0.3) / 0.05), 1)
        x += noise(0.45, 2000, 6000, seed=250) * 0.08 * (np.random.default_rng(1).random(len(t)) > 0.97)
        x = lp(x, 4000)
    else:  # disparo "pew" curto
        t = T(0.25)
        f = 300 + 1500 * np.exp(-t / 0.05)
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.sin(ph + 0.8 * np.sin(3 * ph)) * np.minimum(t / 0.002, 1) * np.exp(-t / 0.07)
        x = lp(x, 3500)
    return finish(x, -9, room=0.08)


def dano(v):
    if v == 4:  # pancada: baque grave + estalo curto
        x = mix((0, sweep(130, 55, 0.18) * env(0.18, 0.001, 0.06)),
                (0, noise(0.06, 600, 3500, seed=260) * env(0.06, 0.0005, 0.012) * 0.6))
    elif v == 5:  # "uh" (voz sintetizada, formantes)
        t = T(0.28)
        f0 = 190 * (0.75 ** (t / 0.28))
        ph = 2 * np.pi * np.cumsum(f0) / SR
        pulse = sum(np.sin(k * ph) / k for k in range(1, 30))
        x = np.zeros(len(t))
        for fc, bw, g in ((650, 120, 1.0), (1080, 150, 0.5), (2500, 250, 0.15)):
            x += g * sosfilt(butter(2, [fc - bw, fc + bw], btype="band", fs=SR, output="sos"), pulse)
        x *= np.minimum(t / 0.015, 1) * np.exp(-t / 0.1)
        x = mix((0, x), (0, sweep(110, 60, 0.12) * env(0.12, 0.001, 0.04) * 0.6))
    else:  # impacto com recuo
        x = mix((0, noise(0.1, 200, 2000, seed=262) * env(0.1, 0.0005, 0.02)),
                (0, sweep(180, 70, 0.2) * env(0.2, 0.001, 0.06)),
                (0.03, sweep(600, 250, 0.15) * env(0.15, 0.01, 0.05) * 0.25))
    return finish(x, -5, room=0.05)


def game_over(v):
    if v == 3:  # desligando (tech): tom descendo e filtro fechando
        t = T(1.6)
        f = 420 * (60 / 420) ** ((t / 1.6) ** 0.7)
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * np.minimum(t / 0.02, 1) * (1 - t / 1.6) ** 1.5
    elif v == 4:  # piano elétrico descendo em menor
        x = mix((0, seq(lambda f: ep_note(f, 0.9, 0.4), [67, 63, 60], 0.45)),
                (1.35, warm_chord([48, 51, 55], 1.8, atk=0.4, rel=1.2, vel=0.3)))
    else:  # acorde menor grave que some
        x = mix((0, warm_chord([45, 52, 57, 60], 2.0, atk=0.15, rel=1.5, vel=0.4)),
                (0, soft_tone(mtof(45), 2.5, atk=0.01, tau=1.2) * 0.4))
    return finish(lp(x, 3000), -5, room=0.25)


def desbloquear(v):
    if v == 3:  # clique suave + nota grave
        x = mix((0, noise(0.02, 800, 3000, seed=280) * env(0.02, 0.0005, 0.005) * 0.3),
                (0.02, soft_tone(mtof(67), 0.6, atk=0.01, tau=0.2)))
    else:  # só uma nota bem baixinha
        x = soft_tone(mtof(72), 0.8, atk=0.03, tau=0.3)
    return finish(lp(x, 3000), -12, room=0.1)


def porta_abrir_suave(v):
    return finish(lp(porta_abrir(1), 2200), -11, room=0.1)


def porta_fechar_suave(v):
    return finish(lp(porta_fechar(1), 2200), -11, room=0.1)


NEW = [
    ("dano", dano, [4, 5, 6], "Dano", "Jogador"),
    ("game_over", game_over, [3, 4, 5], "Game over", "Jogador"),
    ("encaixe", encaixe, [4, 5, 6], "Encaixe de peça", "Puzzles"),
    ("acerto", acerto, [4, 5, 6], "Acerto / resposta certa", "Puzzles"),
    ("puzzle_resolvido", puzzle_resolvido, [3, 4], "Puzzle resolvido", "Puzzles"),
    ("fase_completa", fase_completa, [4, 5, 6], "Fase completa", "Puzzles"),
    ("coletar", coletar, [3, 4], "Coletar item", "Objetos"),
    ("alavanca", alavanca, [3, 4], "Alavanca", "Objetos"),
    ("laser_ligar", laser_ligar, [3, 4], "Laser", "Objetos"),
    ("desbloquear", desbloquear, [3, 4], "Fase desbloqueada", "Interface"),
]

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    meta = []
    for key, fn, vs, label, cat in NEW:
        for v in vs:
            x = fn(v)
            name = f"sfx_{key}_{v}"
            write_ogg(os.path.join(out, name + ".ogg"), x.astype(np.float32))
            meta.append({"file": name + ".ogg", "label": f"{label} {v}", "cat": cat, "sec": round(len(x) / SR, 2)})
    # portas escolhidas (versão 1), mais baixas e abafadas
    write_ogg(os.path.join(out, "sfx_porta_abrir_1.ogg"), porta_abrir_suave(1).astype(np.float32))
    write_ogg(os.path.join(out, "sfx_porta_fechar_1.ogg"), porta_fechar_suave(1).astype(np.float32))
    json.dump(meta, open(os.path.join(out, "_meta.json"), "w"), ensure_ascii=False)
    print(len(meta), "novos")


def acerto_suave():
    """Acerto 4 mais suave: ataque lento, mais grave-abafado e mais baixo."""
    x = soft_tone(mtof(76), 0.9, atk=0.035, tau=0.28, h2=0.06, h3=0.0)
    return finish(lp(x, 2200), -14, room=0.08)
