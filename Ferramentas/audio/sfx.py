"""Efeitos sonoros suaves (mono, 44.1 kHz) com variações."""
import sys, os, json
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
sys.path.insert(0, os.path.dirname(__file__))
from synth import SR, mtof, bell, kalimba, marimba, pluck, epiano, write_ogg

rng = np.random.default_rng(2026)


def T(d):
    return np.arange(int(d * SR)) / SR


def sweep(f0, f1, d, curve="exp", wave="sine", harm=None):
    t = T(d)
    if curve == "exp":
        f = f0 * (f1 / f0) ** (t / d)
    else:
        f = f0 + (f1 - f0) * (t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    if harm:
        return sum(a * np.sin(k * ph) for k, a in harm)
    return np.sin(ph)


def env(d, a=0.005, tau=0.1, hold=0.0):
    t = T(d)
    e = np.minimum(t / max(a, 1e-4), 1.0)
    return e * np.where(t > a + hold, np.exp(-(t - a - hold) / tau), 1.0)


def noise(d, lo=None, hi=None, seed=None):
    r = np.random.default_rng(seed) if seed is not None else rng
    x = r.standard_normal(int(d * SR))
    if lo and hi:
        x = sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
    elif hi:
        x = sosfilt(butter(2, hi, fs=SR, output="sos"), x)
    elif lo:
        x = sosfilt(butter(2, lo, btype="high", fs=SR, output="sos"), x)
    return x


def mix(*parts):
    n = max(len(p[1]) + int(p[0] * SR) for p in parts)
    out = np.zeros(n)
    for off, sig in parts:
        s = int(off * SR)
        out[s:s + len(sig)] += sig
    return out


def small_room(x, amount=0.15, secs=0.6, seed=3):
    r = np.random.default_rng(seed)
    t = T(secs)
    ir = sosfilt(butter(2, 4000, fs=SR, output="sos"), r.standard_normal(len(t))) * np.exp(-t / (secs * 0.2))
    ir /= np.sqrt((ir ** 2).sum())
    wet = fftconvolve(x, ir)
    dry = np.pad(x, (0, len(wet) - len(x)))
    return dry + amount * wet
    dry = np.pad(x, (0, len(t)))
    return dry + amount * wet


def finish(x, peak_db=-4.0, room=0.12, lp=10000, tail_trim=True):
    x = np.asarray(x, dtype=float)
    if room:
        x = small_room(x, room)
    x = sosfilt(butter(2, 40, btype="high", fs=SR, output="sos"), x)
    x = sosfilt(butter(2, lp, fs=SR, output="sos"), x)
    if tail_trim:
        thr = np.abs(x).max() * 10 ** (-60 / 20)
        idx = np.nonzero(np.abs(x) > thr)[0]
        x = x[: idx[-1] + int(0.02 * SR)] if len(idx) else x
    f = min(int(0.03 * SR), len(x) // 4)
    x[-f:] *= np.linspace(1, 0, f)
    x[: 16] *= np.linspace(0, 1, 16)
    return x * (10 ** (peak_db / 20) / np.abs(x).max())


def notes(inst, seq, gap, vel=0.7):
    """seq: lista de midi (ou None = pausa), tocados a cada `gap` segundos."""
    parts = []
    for i, m in enumerate(seq):
        if m is None:
            continue
        parts.append((i * gap, inst(mtof(m), 0.3, vel)))
    return mix(*parts)


# ------------------------------------------------------------------ efeitos
def pulo(v):
    if v == 1:  # "bloop" que sobe
        x = sweep(260, 620, 0.16, harm=[(1, 1), (2, 0.15)]) * env(0.16, 0.004, 0.06)
        x = mix((0, x), (0, noise(0.12, 800, 4000) * env(0.12, 0.01, 0.03) * 0.08))
    elif v == 2:  # sopro de ar suave
        x = noise(0.22, 600, 3000) * env(0.22, 0.03, 0.06) * 0.6
        x = mix((0, x), (0, sweep(330, 520, 0.12) * env(0.12, 0.003, 0.04) * 0.5))
    else:  # chirp curtinho e agudo
        x = sweep(500, 900, 0.09, harm=[(1, 1), (3, 0.08)]) * env(0.09, 0.002, 0.035)
    return finish(x, -5, room=0.08)


def aterrissar(v):
    if v == 1:
        x = sweep(140, 60, 0.12) * env(0.12, 0.002, 0.04)
        x = mix((0, x), (0, noise(0.1, 300, 2500, seed=4) * env(0.1, 0.002, 0.025) * 0.25))
    else:
        x = noise(0.15, 150, 1200, seed=5) * env(0.15, 0.003, 0.035)
        x = mix((0, x), (0, sweep(110, 70, 0.1) * env(0.1, 0.002, 0.03) * 0.6))
    return finish(x, -8, room=0.05)


def passo(v):
    r = np.random.default_rng(v)
    lo = r.uniform(250, 400)
    x = noise(0.08, lo, lo * 5, seed=10 + v) * env(0.08, 0.002, 0.015)
    x = mix((0, x), (0, sweep(lo * 0.45, lo * 0.3, 0.06) * env(0.06, 0.001, 0.02) * 0.4))
    return finish(x, -12, room=0.03)


def encaixe(v):
    click = noise(0.03, 1500, 6000, seed=20 + v) * env(0.03, 0.0005, 0.006)
    if v == 1:  # clique de madeira + terça maior
        x = mix((0, click * 0.6), (0.01, notes(marimba, [72, 76], 0.07, 0.6)))
    elif v == 2:  # "tuc" com nota de kalimba
        x = mix((0, click * 0.5), (0, sweep(420, 250, 0.05) * env(0.05, 0.001, 0.015) * 0.5),
                (0.02, kalimba(mtof(79), None, 0.5)[: int(0.8 * SR)]))
    else:  # magnético/digital
        x = mix((0, click * 0.4), (0, sweep(900, 1320, 0.05) * env(0.05, 0.001, 0.02) * 0.4),
                (0.03, bell(mtof(84), None, 0.35)[: int(0.9 * SR)]))
    return finish(x, -5, room=0.12)


def erro(v):
    if v == 1:  # duas notas descendo, bem macias
        x = notes(marimba, [64, 60], 0.12, 0.6)
    elif v == 2:  # "hmm" grave e curto
        x = sweep(220, 180, 0.28, harm=[(1, 1), (2, 0.2), (3, 0.06)]) * env(0.28, 0.02, 0.1)
        x *= 1 + 0.25 * np.sin(2 * np.pi * 12 * T(0.28))
    else:  # bip duplo abafado
        b = sweep(330, 330, 0.07, harm=[(1, 1), (2, 0.1)]) * env(0.07, 0.003, 0.03)
        x = mix((0, b), (0.11, b * 0.85))
        x = sosfilt(butter(2, 1500, fs=SR, output="sos"), x)
    return finish(x, -7, room=0.1)


def acerto(v):
    if v == 1:
        x = notes(bell, [76, 83], 0.09, 0.5)
    elif v == 2:
        x = notes(kalimba, [72, 76, 79], 0.07, 0.6)
    else:
        x = notes(marimba, [79, 84], 0.08, 0.6)
    return finish(x[: int(1.2 * SR)], -5, room=0.18)


def fase_completa(v):
    if v == 1:  # arpejo de kalimba + acorde de piano
        a = notes(kalimba, [72, 76, 79, 84, 88], 0.11, 0.6)
        chd = sum(epiano(mtof(m), 1.4, 0.4) for m in (60, 67, 72, 76))
        x = mix((0, a), (0.55, chd))
    elif v == 2:  # sinos subindo
        x = notes(bell, [67, 72, 76, 79, 84], 0.12, 0.45)
    else:  # marimba alegre
        a = notes(marimba, [67, 71, 74, 79, None, 74, 79], 0.1, 0.6)
        x = mix((0, a), (0.72, sum(epiano(mtof(m), 1.3, 0.35) for m in (55, 62, 67, 71))))
    return finish(x, -3, room=0.3)


def puzzle_resolvido(v):
    if v == 1:
        x = mix((0, notes(marimba, [72, 79], 0.1, 0.6)), (0.22, bell(mtof(84), None, 0.4)))
    else:
        x = notes(kalimba, [67, 72, 74, 79], 0.08, 0.6)
    return finish(x[: int(2.0 * SR)], -4, room=0.25)


def dano(v):
    if v == 1:  # "tump" macio descendo
        x = sweep(420, 180, 0.2, harm=[(1, 1), (2, 0.25)]) * env(0.2, 0.003, 0.08)
        x = mix((0, x), (0, noise(0.08, 500, 3000, seed=31) * env(0.08, 0.001, 0.02) * 0.25))
    elif v == 2:  # tremido curto
        x = sweep(360, 240, 0.25, harm=[(1, 1), (3, 0.1)]) * env(0.25, 0.003, 0.09)
        x *= 0.75 + 0.25 * np.sin(2 * np.pi * 28 * T(0.25))
    else:  # batidinha abafada
        x = mix((0, noise(0.12, 200, 1500, seed=32) * env(0.12, 0.001, 0.03)),
                (0, sweep(200, 90, 0.15) * env(0.15, 0.002, 0.05)))
    return finish(x, -5, room=0.08)


def cura(v):
    if v == 1:  # brilho subindo
        x = notes(bell, [79, 84, 88, 91], 0.06, 0.35)
        x = mix((0, x), (0, sweep(400, 1200, 0.5) * env(0.5, 0.15, 0.15) * 0.12))
    elif v == 2:  # acorde que abre
        x = sum(np.pad(pad_note(m, 0.6), (int(i * 0.05 * SR), 0)) [: int(1.4 * SR)]
                for i, m in enumerate((72, 76, 79, 84)))
    else:
        x = notes(kalimba, [72, 79, 84, 88], 0.06, 0.5)
    return finish(x, -5, room=0.3)


def pad_note(m, dur):
    t = T(dur + 0.8)
    f = mtof(m)
    x = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.1 * np.sin(6 * np.pi * f * t)
    e = np.minimum(t / 0.12, 1) * np.where(t > dur, np.exp(-(t - dur) / 0.25), 1)
    return x * e * 0.4


def game_over(v):
    if v == 1:
        x = notes(epiano_q, [72, 67, 63, 60], 0.28, 0.45)
    else:
        x = notes(kalimba, [76, 72, 69, 64], 0.25, 0.55)
    return finish(x, -4, room=0.35)


def epiano_q(f, d, v):
    return epiano(f, 0.9, v)


def chave(v):
    if v == 1:
        x = notes(bell, [84, 88, 91, 96], 0.05, 0.35)
    else:
        x = mix((0, noise(0.05, 4000, 9000, seed=41) * env(0.05, 0.001, 0.01) * 0.3),
                (0.02, notes(bell, [88, 93], 0.08, 0.4)))
    return finish(x[: int(1.6 * SR)], -5, room=0.25)


def cartao(v):
    b = lambda f: sweep(f, f, 0.07, harm=[(1, 1), (2, 0.08)]) * env(0.07, 0.003, 0.03)
    if v == 1:  # bip-bip de acesso liberado
        x = mix((0, b(880)), (0.1, b(1320)))
    else:
        x = mix((0, b(660)), (0.08, b(880)), (0.16, b(1320) * 0.8))
    x = sosfilt(butter(2, 3500, fs=SR, output="sos"), x)
    return finish(x, -8, room=0.1)


def coletar(v):
    if v == 1:
        x = notes(kalimba, [84, 91], 0.06, 0.5)
    else:
        x = notes(marimba, [81, 88], 0.05, 0.5)
    return finish(x[: int(0.9 * SR)], -6, room=0.15)


def alavanca(v):
    c1 = noise(0.04, 800, 4000, seed=50 + v) * env(0.04, 0.001, 0.008)
    thunk = sweep(180, 110, 0.1) * env(0.1, 0.001, 0.03)
    if v == 1:
        x = mix((0, c1 * 0.7), (0.09, noise(0.05, 400, 2500, seed=52) * env(0.05, 0.001, 0.012) * 0.8), (0.09, thunk * 0.6))
    else:
        creak = sweep(300, 200, 0.12, harm=[(1, 1), (2, 0.4), (3, 0.2)]) * env(0.12, 0.02, 0.05) * 0.2
        x = mix((0, creak), (0.1, c1), (0.1, thunk * 0.7))
    return finish(x, -6, room=0.1)


def porta_abrir(v):
    if v == 1:  # porta tech deslizando
        w = noise(0.55, 300, 2500, seed=60) * env(0.55, 0.12, 0.15, hold=0.1) * 0.5
        hum = sweep(90, 140, 0.55, harm=[(1, 1), (2, 0.3)]) * env(0.55, 0.05, 0.2, hold=0.15) * 0.4
        x = mix((0, w), (0, hum), (0.5, noise(0.05, 300, 1500, seed=61) * env(0.05, 0.001, 0.015) * 0.5))
    else:  # abre com um "chime"
        w = noise(0.45, 400, 2000, seed=62) * env(0.45, 0.08, 0.12, hold=0.1) * 0.4
        x = mix((0, notes(bell, [72, 79], 0.1, 0.3)), (0.05, w))
    return finish(x, -6, room=0.15)


def porta_fechar(v):
    w = noise(0.35, 300, 2000, seed=70 + v) * env(0.35, 0.06, 0.08, hold=0.05) * 0.4
    thud = sweep(120, 70, 0.15) * env(0.15, 0.002, 0.05)
    x = mix((0, w), (0.28, thud * (0.7 if v == 1 else 0.5)))
    if v == 2:
        x = mix((0, x), (0.3, notes(bell, [67], 0.1, 0.2)))
    return finish(x, -6, room=0.12)


def jumppad(v):
    t = T(0.35)
    if v == 1:  # mola "boing"
        f = 220 * (1 + 0.8 * np.exp(-t / 0.1)) * (1 + 0.15 * np.sin(2 * np.pi * 18 * t) * np.exp(-t / 0.15))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.35, 0.002, 0.12)
    else:  # sobe rápido e brilhante
        x = sweep(300, 900, 0.25, harm=[(1, 1), (2, 0.2)]) * env(0.25, 0.003, 0.09)
        x *= 1 + 0.2 * np.sin(2 * np.pi * 22 * T(0.25))
    return finish(x, -5, room=0.1)


def laser_ligar(v):
    x = sweep(200 if v == 1 else 300, 600 if v == 1 else 800, 0.3, harm=[(1, 1), (2, 0.3), (3, 0.1)]) * env(0.3, 0.05, 0.12)
    return finish(sosfilt(butter(2, 2500, fs=SR, output="sos"), x), -8, room=0.1)


def laser_zumbido_loop(v):
    """Zumbido contínuo: 2 s com número inteiro de ciclos, fecha o loop sem clique."""
    d = 2.0
    t = T(d)
    base = 110 if v == 1 else 147  # 220 ciclos / 294 ciclos em 2 s
    x = np.sin(2 * np.pi * base * t) + 0.3 * np.sin(2 * np.pi * base * 2 * t) + 0.12 * np.sin(2 * np.pi * base * 3 * t)
    x *= 1 + 0.15 * np.sin(2 * np.pi * 3 * t)  # 6 ciclos de tremolo no loop
    # ruído circular filtrado
    nz = np.random.default_rng(80 + v).standard_normal(len(t))
    F = np.fft.rfft(nz)
    fr = np.fft.rfftfreq(len(t), 1 / SR)
    F *= np.exp(-((fr - 900) / 400) ** 2)
    x += 0.4 * np.fft.irfft(F, len(t)) / np.abs(np.fft.irfft(F, len(t))).max()
    return x * (10 ** (-14 / 20) / np.abs(x).max())


def checkpoint(v):
    if v == 1:
        x = notes(bell, [79, 84], 0.12, 0.4)
    else:
        x = mix((0, notes(kalimba, [72, 76, 79], 0.08, 0.5)), (0.25, bell(mtof(84), None, 0.25)))
    return finish(x[: int(2.0 * SR)], -5, room=0.3)


def desbloquear(v):
    if v == 1:
        x = mix((0, noise(0.04, 1500, 6000, seed=90) * env(0.04, 0.001, 0.008) * 0.4),
                (0.05, notes(bell, [72, 79, 84], 0.09, 0.4)))
    else:
        x = notes(marimba, [67, 72, 79, 84], 0.07, 0.55)
    return finish(x[: int(1.8 * SR)], -5, room=0.25)


def ui_clique(v):
    if v == 1:
        x = sweep(1200, 900, 0.03) * env(0.03, 0.0005, 0.008)
    elif v == 2:
        x = marimba(mtof(84), None, 0.5)[: int(0.25 * SR)]
    else:
        x = noise(0.03, 2000, 7000, seed=100) * env(0.03, 0.0005, 0.005) * 0.6 + \
            sweep(700, 600, 0.03) * env(0.03, 0.0005, 0.01) * 0.5
    return finish(x, -10, room=0.03)


def ui_hover(v):
    if v == 1:
        x = sweep(1500, 1500, 0.04) * env(0.04, 0.002, 0.01)
    else:
        x = noise(0.05, 3000, 8000, seed=101) * env(0.05, 0.005, 0.01)
    return finish(x, -18, room=0.0)


def ui_voltar(v):
    x = sweep(900, 600, 0.06) * env(0.06, 0.001, 0.02) if v == 1 else notes(marimba, [79, 72], 0.05, 0.5)
    return finish(x[: int(0.6 * SR)], -10, room=0.05)


def ui_painel_abrir(v):
    w = noise(0.18, 500, 4000, seed=110 + v) * env(0.18, 0.06, 0.04) * 0.4
    x = mix((0, w), (0.04, sweep(400, 800, 0.1) * env(0.1, 0.01, 0.03) * (0.4 if v == 1 else 0.0)))
    if v == 2:
        x = mix((0, x), (0.03, notes(kalimba, [79, 84], 0.05, 0.4)[: int(0.5 * SR)]))
    return finish(x, -10, room=0.05)


def ui_painel_fechar(v):
    w = noise(0.16, 400, 3000, seed=120 + v) * env(0.16, 0.03, 0.04) * 0.4
    x = mix((0, w), (0.02, sweep(700, 380, 0.1) * env(0.1, 0.01, 0.03) * (0.4 if v == 1 else 0.0)))
    if v == 2:
        x = mix((0, x), (0.02, notes(kalimba, [84, 79], 0.05, 0.4)[: int(0.5 * SR)]))
    return finish(x, -10, room=0.05)


def guarda_alerta(v):
    if v == 1:  # "!" curto
        x = mix((0, sweep(600, 900, 0.06) * env(0.06, 0.002, 0.02)), (0.08, sweep(900, 900, 0.08) * env(0.08, 0.002, 0.03)))
    else:
        x = notes(marimba, [79, 86], 0.06, 0.6)
    return finish(x[: int(0.8 * SR)], -6, room=0.1)


def guarda_calmo(v):
    if v == 1:
        x = sweep(700, 450, 0.2, harm=[(1, 1), (2, 0.1)]) * env(0.2, 0.01, 0.07)
    else:
        x = notes(marimba, [74, 67], 0.08, 0.5)
    return finish(x[: int(0.8 * SR)], -8, room=0.1)


def distracao(v):
    """Aliado distrai o guarda (fase IA)."""
    x = notes(kalimba if v == 1 else bell, [76, 79, 76] if v == 1 else [88, 84, 88], 0.08, 0.45)
    return finish(x[: int(1.0 * SR)], -7, room=0.15)


SFX = [
    ("pulo", pulo, 3, "Pulo", "Jogador"), ("aterrissar", aterrissar, 2, "Aterrissar", "Jogador"),
    ("passo", passo, 4, "Passo (alterne as 4)", "Jogador"), ("dano", dano, 3, "Dano", "Jogador"),
    ("cura", cura, 3, "Cura", "Jogador"), ("game_over", game_over, 2, "Game over", "Jogador"),
    ("encaixe", encaixe, 3, "Encaixe de peça", "Puzzles"), ("erro", erro, 3, "Erro / peça errada", "Puzzles"),
    ("acerto", acerto, 3, "Acerto / resposta certa", "Puzzles"), ("puzzle_resolvido", puzzle_resolvido, 2, "Puzzle resolvido", "Puzzles"),
    ("fase_completa", fase_completa, 3, "Fase completa", "Puzzles"),
    ("chave", chave, 2, "Pegar chave", "Objetos"), ("cartao", cartao, 2, "Cartão de acesso", "Objetos"),
    ("coletar", coletar, 2, "Coletar item", "Objetos"), ("alavanca", alavanca, 2, "Alavanca", "Objetos"),
    ("porta_abrir", porta_abrir, 2, "Porta abrindo", "Objetos"), ("porta_fechar", porta_fechar, 2, "Porta fechando", "Objetos"),
    ("jumppad", jumppad, 2, "Plataforma de pulo", "Objetos"), ("laser_ligar", laser_ligar, 2, "Laser ligando", "Objetos"),
    ("laser_zumbido_loop", laser_zumbido_loop, 2, "Laser zumbido (loop)", "Objetos"),
    ("checkpoint", checkpoint, 2, "Checkpoint", "Objetos"),
    ("guarda_alerta", guarda_alerta, 2, "Guarda percebe", "IA"), ("guarda_calmo", guarda_calmo, 2, "Guarda volta a patrulhar", "IA"),
    ("distracao", distracao, 2, "Aliado distrai", "IA"),
    ("ui_clique", ui_clique, 3, "Clique", "Interface"), ("ui_hover", ui_hover, 2, "Passar o mouse", "Interface"),
    ("ui_voltar", ui_voltar, 2, "Voltar", "Interface"), ("ui_painel_abrir", ui_painel_abrir, 2, "Abrir painel", "Interface"),
    ("ui_painel_fechar", ui_painel_fechar, 2, "Fechar painel", "Interface"),
    ("desbloquear", desbloquear, 2, "Fase desbloqueada", "Interface"),
]

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    meta = []
    for key, fn, nv, label, cat in SFX:
        for v in range(1, nv + 1):
            x = fn(v)
            name = f"sfx_{key}_{v}"
            write_ogg(os.path.join(out, name + ".ogg"), x.astype(np.float32))
            meta.append({"file": name + ".ogg", "label": f"{label} {v}", "cat": cat, "sec": round(len(x) / SR, 2)})
    json.dump(meta, open(os.path.join(out, "_meta.json"), "w"), ensure_ascii=False)
    print(len(meta), "efeitos")
