"""Compõe as trilhas em loop. Cada trilha é determinística (seed fixa)."""
import sys, os
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
from synth import *

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6,
        "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def n(s):
    name, octv = s[:-1], int(s[-1])
    return 12 * (octv + 1) + NOTE[name]


def ch(*names):
    return [n(x) for x in names]


def scale_notes(pcs, lo, hi):
    return [m for m in range(lo, hi + 1) if m % 12 in pcs]


# ------------------------------------------------------------------ padrões
def play_pad(L, chords, bars, bus="pad", vel=0.35, bright=1.0, bars_per_chord=1, pan_spread=0.5):
    for b in bars:
        c = chords[(b // bars_per_chord) % len(chords)]
        if b % bars_per_chord:
            continue
        for i, m in enumerate(c):
            pan = pan_spread * ((i / max(len(c) - 1, 1)) * 2 - 1)
            L.note(bus, pad, m, b * L.bpb, L.bpb * bars_per_chord, vel=vel, pan=pan, human=0, bright=bright)


def play_comp(L, chords, bars, pattern, inst=epiano, bus="keys", vel=0.45, strum=0.02, octave=0):
    for b in bars:
        c = chords[b % len(chords)]
        for (off, dur, v) in pattern:
            for i, m in enumerate(c):
                L.note(bus, inst, m + 12 * octave, b * L.bpb + off + i * strum, dur, vel=vel * v,
                       pan=(i / max(len(c) - 1, 1) - 0.5) * 0.6)


def play_bass(L, roots, bars, pattern, bus="bass", vel=0.55):
    for b in bars:
        r = roots[b % len(roots)]
        for (off, dur, v, interval) in pattern:
            L.note(bus, bass, r + interval, b * L.bpb + off, dur, vel=vel * v, pan=0)


def play_arp(L, chords, bars, order, step, inst, bus="arp", vel=0.4, octave=0, pan_lfo=0.4, swing=0.0, **kw):
    per_bar = int(round(L.bpb / step))
    for b in bars:
        c = sorted(chords[b % len(chords)])
        for k in range(per_bar):
            idx = order[(b * per_bar + k) % len(order)]
            if idx is None:
                continue
            m = c[idx % len(c)] + 12 * (idx // len(c)) + 12 * octave
            beat = b * L.bpb + k * step
            if swing and k % 2 == 1:
                beat += swing * step
            pan = pan_lfo * np.sin(2 * np.pi * (b * per_bar + k) / (per_bar * 2))
            L.note(bus, inst, m, beat, step * 0.9, vel=vel * (1.0 if k % 2 == 0 else 0.8), pan=pan, **kw)


def gen_phrase(rng, chords_of_bar, scale, start_bar, nbars, rhythms, prev, bpb=4):
    """Gera uma frase: lista de (beat_abs, dur, midi)."""
    rhythm = rhythms[rng.integers(len(rhythms))]
    out = []
    cur = prev
    for i, (beat, dur) in enumerate(rhythm):
        bar = start_bar + int(beat // bpb)
        tones = chords_of_bar(bar)
        strong = (beat % 2 == 0)
        last = i == len(rhythm) - 1
        if strong or last or rng.random() < 0.3:
            cands = [m for m in scale if m % 12 in {t % 12 for t in tones}]
        else:
            cands = scale
        # prefere passos pequenos
        w = np.array([np.exp(-abs(m - cur) / 2.2) * (0.35 if m == cur else 1.0) for m in cands])
        # leve atração ao centro da tessitura
        center = scale[len(scale) // 2]
        w *= np.array([np.exp(-abs(m - center) / 9.0) for m in cands])
        m = cands[rng.choice(len(cands), p=w / w.sum())]
        out.append((start_bar * bpb + beat, dur, m))
        cur = m
    return out, cur


def play_melody(L, chords, scale, section_bars, rhythms, inst, bus="lead", vel=0.5, seed=0,
                form="AABA", pan=0.1, octave=0, **kw):
    """Forma de frases de 2 compassos: A e B fixos com pequenas variações -> familiar sem ser idêntico."""
    rng = np.random.default_rng(seed)
    cob = lambda bar: chords[bar % len(chords)]
    start = section_bars[0]
    motifs = {}
    prev = scale[len(scale) // 2]
    for i, sym in enumerate(form):
        sb = start + 2 * i
        if sb > section_bars[-1]:
            break
        if sym == "-":
            continue
        if sym in motifs:
            notes = [(sb * L.bpb + rb, d, m) for rb, d, m in motifs[sym]]
            # variação: refaz o fim da frase com a harmonia do lugar novo
            keep = max(1, len(notes) - 2)
            tail_r = [((bt - sb * L.bpb), d) for bt, d, _ in notes[keep:]]
            new_tail, prev = gen_phrase(rng, cob, scale, sb, 2, [tail_r], notes[keep - 1][2], L.bpb)
            notes = notes[:keep] + new_tail
        else:
            notes, prev = gen_phrase(rng, cob, scale, sb, 2, rhythms, prev, L.bpb)
            motifs[sym] = [(bt - sb * L.bpb, d, m) for bt, d, m in notes]
        for bt, d, m in notes:
            L.note(bus, inst, m + 12 * octave, bt, d, vel=vel, pan=pan, **kw)


def crackle(L, bus="fx", density=6.0, level=0.05, hiss=0.004):
    rng = np.random.default_rng(99)
    b = L.bus(bus)
    count = int(density * L.N / SR)
    pos = rng.integers(0, L.N, count)
    amps = rng.exponential(level, count) * rng.choice([-1, 1], count)
    for p, a in zip(pos, amps):
        k = np.arange(40)
        click = a * np.exp(-k / 6) * np.sign(np.sin(k))
        idx = (p + k) % L.N
        b[idx, 0] += click
        b[idx, 1] += click * rng.uniform(0.5, 1)
    h = rng.standard_normal((L.N, 2)) * hiss
    b += circ_eq(h, hp=400, lp=5000)


def drums(L, bars, style="lofi", vel=1.0, swing=0.0):
    for b in bars:
        base = b * L.bpb
        if style == "lofi":
            L.hit("drums", kick_soft, base + 0, 0.55 * vel)
            L.hit("drums", kick_soft, base + 2.5 + (0.12 if swing else 0), 0.35 * vel)
            L.hit("drums", brush_snare, base + 1, 0.30 * vel, pan=0.05)
            L.hit("drums", brush_snare, base + 3, 0.30 * vel, pan=0.05)
            for k in range(8):
                off = k * 0.5 + (swing * 0.5 if k % 2 else 0)
                L.hit("drums", hat_soft, base + off, (0.22 if k % 2 == 0 else 0.13) * vel, pan=0.25)
        elif style == "shaker":
            for k in range(8):
                off = k * 0.5 + (swing * 0.5 if k % 2 else 0)
                L.hit("drums", shaker, base + off, (0.16 if k % 2 else 0.24) * vel, pan=-0.2)
        elif style == "tech":
            L.hit("drums", kick_soft, base + 0, 0.5 * vel)
            L.hit("drums", kick_soft, base + 2.75, 0.3 * vel)
            L.hit("drums", rim_soft, base + 1, 0.16 * vel, pan=0.2)
            L.hit("drums", rim_soft, base + 3, 0.16 * vel, pan=-0.2)
            for k in range(8):
                L.hit("drums", hat_soft, base + k * 0.5 + (swing * 0.5 if k % 2 else 0),
                      (0.18 if k % 2 else 0.1) * vel, pan=0.3, tau=0.018)


def mixdown(L, levels, reverb_sends, reverb_secs=3.0, delay=None, lp=8500, target=-19.0):
    ir = reverb_ir(reverb_secs)
    dry = np.zeros((L.N, 2))
    send = np.zeros((L.N, 2))
    dsend = np.zeros((L.N, 2))
    for name, buf in L.buses.items():
        g = levels.get(name, 1.0)
        dry += buf * g
        send += buf * g * reverb_sends.get(name, 0.2)
        if delay:
            dsend += buf * g * delay[1].get(name, 0.0)
    wet = circ_convolve(send, ir)
    mix = dry + wet
    if delay:
        dl = circ_delay(dsend, delay[0], feedback=0.4, taps=5)
        mix += circ_convolve(dl, ir) * 0.5 + dl * 0.5
    mix = circ_eq(mix, hp=35, lp=lp)
    return master(mix, target)


# ================================================================== trilhas
def t_menu():
    L = Loop(72, 32, seed=11)
    C = [ch("C3", "G3", "B3", "E4"), ch("A2", "E3", "G3", "C4"), ch("F2", "C3", "E3", "A3"), ch("G2", "D3", "F3", "C4"),
         ch("E2", "B2", "D3", "G3"), ch("A2", "E3", "G3", "C4"), ch("D3", "F3", "A3", "C4"), ch("G2", "D3", "F3", "B3")]
    roots = [n("C2"), n("A1"), n("F1"), n("G1"), n("E2"), n("A1"), n("D2"), n("G1")]
    allb = range(32)
    play_pad(L, [[m + 12 for m in c] for c in C], allb, vel=0.28, bright=0.8)
    play_comp(L, [[m + 12 for m in c] for c in C], allb, [(0, 2.5, 1.0), (2.5, 1.5, 0.7)], vel=0.33, strum=0.04)
    play_bass(L, roots, range(8, 32), [(0, 2.5, 1.0, 0), (2.5, 1.5, 0.7, 7)], vel=0.5)
    sc = scale_notes({0, 2, 4, 7, 9}, n("E4"), n("E6"))
    rh = [[(0, 1.5), (1.5, 0.5), (2, 1), (3, 1), (4, 3)], [(0.5, 0.5), (1, 1), (2, 2), (4.5, 0.5), (5, 2.5)],
          [(0, 1), (1, 1), (2, 1.5), (3.5, 0.5), (4, 4)], [(1, 1), (2, 0.5), (2.5, 1.5), (4, 1), (5, 3)]]
    play_melody(L, C, sc, range(8, 24), rh, kalimba, vel=0.45, seed=3, form="AABAAB-C", pan=0.15)
    play_arp(L, [[m + 24 for m in c] for c in C], range(24, 32), [3, None, 2, None, 1, None, None, None], 0.5, bell,
             bus="bells", vel=0.18)
    mix = mixdown(L, {"pad": 0.9, "keys": 1.0, "bass": 0.8, "lead": 0.9, "bells": 0.8},
                  {"pad": 0.4, "keys": 0.25, "bass": 0.05, "lead": 0.35, "bells": 0.5},
                  delay=(L.spb * 0.75, {"lead": 0.18, "bells": 0.3}), reverb_secs=3.2)
    return mix, "Menu: Manhã Calma", "Piano elétrico, pad e kalimba em Dó maior, 72 BPM"


def t_fisica():
    L = Loop(84, 32, seed=21)
    C = [ch("F3", "A3", "C4", "E4"), ch("F3", "G3", "B3", "D4"), ch("E3", "G3", "B3", "D4"), ch("E3", "A3", "C4", "E4"),
         ch("D3", "F3", "A3", "C4"), ch("D3", "Bb3", "D4", "F4"), ch("D3", "G3", "Bb3", "F4"), ch("C3", "F3", "G3", "Bb3")]
    roots = [n("F1"), n("F1"), n("E1"), n("A1"), n("D2"), n("Bb1"), n("G1"), n("C2")]
    play_pad(L, C, range(32), vel=0.24, bright=0.7)
    play_arp(L, C, range(32), [0, 2, 1, 3, 2, 4, 3, 1], 0.5, marimba, vel=0.34, octave=1)
    play_bass(L, roots, range(8, 32), [(0, 1.5, 1.0, 0), (1.5, 0.5, 0.6, 12), (2, 2, 0.8, 7)], vel=0.45)
    drums(L, list(range(8, 16)) + list(range(20, 32)), "shaker", vel=0.9, swing=0.1)
    sc = scale_notes({5, 7, 9, 11, 0, 2, 4}, n("F4"), n("F6"))
    rh = [[(0, 2), (2, 1), (3, 1), (4, 4)], [(0, 1), (1, 1), (2, 2), (4, 1.5), (5.5, 2.5)],
          [(0.5, 1.5), (2, 2), (4, 1), (5, 3)]]
    play_melody(L, C, sc, range(16, 32), rh, flute, vel=0.36, seed=8, form="AB-AAB-C", pan=-0.1)
    mix = mixdown(L, {"pad": 0.9, "arp": 1.0, "bass": 0.8, "lead": 0.8, "drums": 0.7},
                  {"pad": 0.4, "arp": 0.25, "bass": 0.05, "lead": 0.4, "drums": 0.15}, reverb_secs=2.6)
    return mix, "Física: Engrenagens Suaves", "Marimba em arpejo, flauta e shaker em Fá lídio, 84 BPM"


def t_interacao():
    L = Loop(76, 32, seed=31)
    C = [ch("G2", "D3", "F#3", "B3"), ch("E2", "B2", "D3", "F#3"), ch("C3", "G3", "B3", "E4"), ch("D3", "A3", "C4", "E4"),
         ch("G2", "D3", "F#3", "B3"), ch("B2", "F#3", "A3", "D4"), ch("C3", "G3", "B3", "E4"), ch("A2", "E3", "G3", "D4")]
    roots = [n("G1"), n("E1"), n("C2"), n("D2"), n("G1"), n("B1"), n("C2"), n("A1")]
    # dedilhado estilo violão
    play_arp(L, C, range(32), [0, 2, 3, 1, 2, 3, 4, 2], 0.5, pluck, bus="guitar", vel=0.42, pan_lfo=0.2, swing=0.12)
    play_pad(L, [[m + 12 for m in c] for c in C], range(16, 32), vel=0.18, bright=0.6)
    play_bass(L, roots, range(8, 32), [(0, 2.5, 1.0, 0), (2.5, 1.5, 0.6, 7)], vel=0.45)
    drums(L, range(8, 28), "lofi", vel=0.75, swing=0.12)
    sc = scale_notes({7, 9, 11, 2, 4}, n("D4"), n("D6"))
    rh = [[(0, 1.5), (1.5, 0.5), (2, 2), (4, 1), (5, 3)], [(0, 3), (3, 1), (4, 4)],
          [(0.5, 0.5), (1, 1), (2, 1), (3, 1), (4, 4)]]
    play_melody(L, C, sc, range(8, 24), rh, flute, vel=0.36, seed=5, form="AABAAB-C", pan=0.1)
    play_melody(L, C, scale_notes({7, 9, 11, 2, 4}, n("G4"), n("G6")), range(24, 32), rh, kalimba, bus="kal",
                vel=0.38, seed=6, form="A-A-", pan=-0.2)
    mix = mixdown(L, {"guitar": 1.0, "pad": 0.9, "bass": 0.8, "lead": 0.8, "drums": 0.75, "kal": 0.9},
                  {"guitar": 0.25, "pad": 0.4, "bass": 0.05, "lead": 0.35, "drums": 0.12, "kal": 0.4},
                  delay=(L.spb * 0.75, {"kal": 0.25}), reverb_secs=2.4)
    return mix, "Interação: Jardim", "Violão dedilhado, flauta e batida lo-fi leve em Sol maior, 76 BPM"


def t_animacao():
    L = Loop(66, 24, seed=41)
    C = [ch("D3", "A3", "C#4", "F#4"), ch("D3", "G#3", "B3", "E4"), ch("B2", "F#3", "A3", "D4"), ch("G2", "D3", "F#3", "C#4"),
         ch("D3", "A3", "C#4", "F#4"), ch("F#2", "C#3", "E3", "A3"), ch("G2", "D3", "F#3", "B3"), ch("A2", "E3", "G#3", "C#4")]
    roots = [n("D2"), n("D2"), n("B1"), n("G1"), n("D2"), n("F#1"), n("G1"), n("A1")]
    play_pad(L, C, range(24), vel=0.32, bright=0.9, pan_spread=0.7)
    play_bass(L, roots, range(24), [(0, 3.5, 1.0, 0)], vel=0.35)
    play_arp(L, [[m + 24 for m in c] for c in C], range(24), [0, None, 2, 1, None, 3, None, 2], 0.5, bell,
             bus="bells", vel=0.2, pan_lfo=0.6)
    play_comp(L, C, range(8, 24), [(0, 3.5, 1.0)], vel=0.22, strum=0.12, octave=1)
    mix = mixdown(L, {"pad": 1.0, "bass": 0.7, "bells": 0.9, "keys": 0.8},
                  {"pad": 0.5, "bass": 0.05, "bells": 0.5, "keys": 0.4},
                  delay=(L.spb * 1.5, {"bells": 0.3}), reverb_secs=4.0, lp=7500)
    return mix, "Animação: Nuvens", "Pad etéreo, sinos e piano espaçado em Ré lídio, 66 BPM"


def t_ia():
    L = Loop(80, 32, seed=51)
    C = [ch("A2", "E3", "G3", "B3", "C4"), ch("D3", "F#3", "A3", "C4", "E4"), ch("F2", "C3", "E3", "A3"), ch("E2", "B2", "D3", "G3"),
         ch("A2", "E3", "G3", "B3", "C4"), ch("D3", "F#3", "A3", "C4", "E4"), ch("F2", "C3", "E3", "G3"), ch("G2", "D3", "F3", "B3")]
    roots = [n("A1"), n("D2"), n("F1"), n("E1"), n("A1"), n("D2"), n("F1"), n("G1")]
    play_pad(L, C, range(32), vel=0.24, bright=0.6)
    # arpejo de síntese com o filtro abrindo/fechando 2 vezes por loop
    lfo = L.lfo(2)
    per_bar = 8
    for b in range(32):
        c = sorted(C[b % len(C)])
        for k in range(per_bar):
            pos = int(((b * L.bpb + k * 0.5) * L.spb * SR)) % L.N
            cut = 900 + 1300 * (0.5 + 0.5 * lfo[pos])
            idx = [0, 2, 4, 3, 1, 3, 2, 4][k]
            m = c[idx % len(c)] + 12
            L.note("arp", synth_arp, m, b * L.bpb + k * 0.5, 0.4, vel=0.32, pan=0.35 * (1 if k % 2 else -1), cutoff=cut)
    play_bass(L, roots, range(8, 32), [(0, 1.0, 1.0, 0), (1.5, 0.5, 0.6, 0), (2.75, 1.0, 0.7, 12)], vel=0.45)
    drums(L, list(range(8, 24)) + list(range(26, 32)), "tech", vel=0.8, swing=0.08)
    sc = scale_notes({9, 11, 0, 2, 4, 6, 7}, n("E4"), n("E6"))
    rh = [[(0, 1.5), (1.5, 0.5), (2, 2), (4, 4)], [(0, 1), (1, 1), (2, 1), (3, 1), (4, 3)],
          [(0.5, 1.5), (2, 1), (3, 1), (4, 2), (6, 2)]]
    play_melody(L, C, sc, range(16, 32), rh, lead_soft, vel=0.3, seed=12, form="AABAAB-C", pan=0.0)
    # "blips" de computador bem suaves
    rng = np.random.default_rng(77)
    for b in range(0, 32, 2):
        beat = b * L.bpb + rng.choice([1.75, 3.25, 6.5])
        L.note("blip", bell, int(rng.choice(scale_notes({9, 0, 4, 7}, n("A5"), n("E6")))), beat, 0.25, vel=0.12,
               pan=rng.uniform(-0.7, 0.7))
    mix = mixdown(L, {"pad": 0.9, "arp": 1.0, "bass": 0.85, "drums": 0.75, "lead": 0.85, "blip": 0.8},
                  {"pad": 0.4, "arp": 0.2, "bass": 0.03, "drums": 0.1, "lead": 0.35, "blip": 0.5},
                  delay=(L.spb * 0.75, {"arp": 0.22, "lead": 0.15, "blip": 0.3}), reverb_secs=2.8)
    return mix, "IA: Circuitos Serenos", "Arpejo de sintetizador, sub grave e batida tech suave em Lá dórico, 80 BPM"


def t_questionario():
    L = Loop(60, 20, seed=61)
    C = [ch("Eb3", "Bb3", "D4", "F4", "G4"), ch("Eb3", "Bb3", "D4", "F4", "G4"), ch("C3", "G3", "Bb3", "D4", "Eb4"),
         ch("C3", "G3", "Bb3", "D4", "Eb4"), ch("Ab2", "Eb3", "G3", "Bb3", "C4"), ch("Ab2", "Eb3", "G3", "Bb3", "C4"),
         ch("Bb2", "F3", "Ab3", "C4", "Eb4"), ch("Bb2", "F3", "Ab3", "C4", "Eb4"), ch("Ab2", "Eb3", "G3", "C4"),
         ch("Bb2", "F3", "Ab3", "C4", "Eb4")]
    roots = [n("Eb2"), n("Eb2"), n("C2"), n("C2"), n("Ab1"), n("Ab1"), n("Bb1"), n("Bb1"), n("Ab1"), n("Bb1")]
    play_pad(L, C, range(20), vel=0.3, bright=0.55, pan_spread=0.7)
    play_bass(L, roots, range(20), [(0, 3.5, 1.0, 0)], vel=0.28)
    rng = np.random.default_rng(5)
    sc = scale_notes({3, 5, 7, 8, 10, 0, 2}, n("Bb4"), n("Eb6"))
    for b in range(20):
        tones = {m % 12 for m in C[b % len(C)]}
        cands = [m for m in sc if m % 12 in tones]
        for beat in rng.choice([0, 1, 1.5, 2, 3, 3.5], size=rng.integers(1, 3), replace=False):
            L.note("keys", epiano, int(rng.choice(cands)), b * L.bpb + beat, 1.5, vel=0.22,
                   pan=rng.uniform(-0.5, 0.5))
    mix = mixdown(L, {"pad": 1.0, "bass": 0.7, "keys": 0.9}, {"pad": 0.5, "bass": 0.05, "keys": 0.55},
                  delay=(L.spb * 1.5, {"keys": 0.3}), reverb_secs=4.5, lp=6500, target=-21)
    return mix, "Questionário: Foco", "Ambiente mínimo para leitura, pad e notas soltas em Mi bemol, 60 BPM"


def t_final():
    L = Loop(70, 32, seed=71)
    C = [ch("Bb2", "F3", "A3", "D4"), ch("G2", "D3", "F3", "Bb3"), ch("Eb3", "Bb3", "D4", "G4"), ch("F2", "C3", "Eb3", "Bb3"),
         ch("D3", "A3", "C4", "F4"), ch("G2", "D3", "F3", "Bb3"), ch("C3", "G3", "Bb3", "Eb4"), ch("F2", "C3", "Eb3", "A3")]
    roots = [n("Bb1"), n("G1"), n("Eb2"), n("F1"), n("D2"), n("G1"), n("C2"), n("F1")]
    play_pad(L, [[m + 12 for m in c] for c in C], range(32), vel=0.22, bright=0.7)
    play_comp(L, [[m + 12 for m in c] for c in C], range(32), [(0, 1.5, 1.0), (1.5, 1.0, 0.6), (3, 1, 0.7)],
              vel=0.3, strum=0.03)
    play_bass(L, roots, range(8, 32), [(0, 1.5, 1.0, 0), (1.5, 1.0, 0.6, 7), (3, 1, 0.7, 12)], vel=0.45)
    drums(L, range(8, 30), "lofi", vel=0.7, swing=0.15)
    sc = scale_notes({10, 0, 2, 3, 5, 7, 9}, n("D4"), n("F6"))
    rh = [[(0, 2), (2, 1), (3, 1), (4, 1.5), (5.5, 2.5)], [(0, 1), (1, 0.5), (1.5, 1.5), (3, 1), (4, 4)],
          [(0, 3), (3, 1), (4, 2), (6, 2)]]
    play_melody(L, C, sc, range(8, 32), rh, lead_soft, vel=0.32, seed=21, form="AABAAB-CAAB", pan=0.05)
    mix = mixdown(L, {"pad": 0.9, "keys": 1.0, "bass": 0.8, "drums": 0.75, "lead": 0.85},
                  {"pad": 0.4, "keys": 0.25, "bass": 0.05, "drums": 0.12, "lead": 0.35},
                  delay=(L.spb * 0.75, {"lead": 0.2}), reverb_secs=3.0)
    return mix, "Final: Pôr do Sol", "Piano elétrico, melodia macia e batida lo-fi em Si bemol, 70 BPM"


def t_lofi():
    L = Loop(74, 32, seed=81)
    C = [ch("D3", "A3", "C#4", "E4", "F#4"), ch("C#3", "G#3", "B3", "E4"), ch("B2", "F#3", "A3", "C#4", "D4"),
         ch("E3", "A3", "B3", "D4", "F#4"), ch("D3", "A3", "C#4", "E4"), ch("C#3", "G#3", "B3", "E4"),
         ch("F#2", "C#3", "E3", "A3"), ch("B2", "E3", "A3", "D4")]
    roots = [n("D2"), n("C#2"), n("B1"), n("E2"), n("D2"), n("C#2"), n("F#1"), n("B1")]
    play_comp(L, C, range(32), [(0, 1.75, 1.0), (1.75 + 0.1, 1.2, 0.6), (3.5, 0.5, 0.45)], vel=0.33, strum=0.035)
    play_bass(L, roots, range(4, 32), [(0, 1.5, 1.0, 0), (2.6, 1.2, 0.7, 0)], vel=0.5)
    drums(L, list(range(4, 28)), "lofi", vel=0.85, swing=0.18)
    crackle(L)
    sc = scale_notes({2, 4, 6, 9, 11}, n("F#4"), n("F#6"))
    rh = [[(0, 1.5), (1.5, 0.5), (2, 2), (4.5, 0.5), (5, 3)], [(1, 1), (2, 1.5), (4, 4)],
          [(0, 0.5), (0.5, 0.5), (1, 1), (2, 2), (4, 1), (5, 3)]]
    play_melody(L, C, sc, range(8, 32), rh, kalimba, vel=0.4, seed=4, form="AA-BAA-BC-A-", pan=0.2)
    mix = mixdown(L, {"keys": 1.0, "bass": 0.85, "drums": 0.8, "lead": 0.85, "fx": 1.0},
                  {"keys": 0.3, "bass": 0.03, "drums": 0.1, "lead": 0.35, "fx": 0.0},
                  delay=(L.spb * 0.75, {"lead": 0.2}), reverb_secs=2.5, lp=6000)
    return mix, "Estudo Lo-fi", "Batida lo-fi com chiado de vinil, piano e kalimba em Ré maior, 74 BPM"


TRACKS = {
    "musica_01_menu_manha_calma": t_menu,
    "musica_02_fisica_engrenagens_suaves": t_fisica,
    "musica_03_interacao_jardim": t_interacao,
    "musica_04_animacao_nuvens": t_animacao,
    "musica_05_ia_circuitos_serenos": t_ia,
    "musica_06_questionario_foco": t_questionario,
    "musica_07_final_por_do_sol": t_final,
    "musica_08_estudo_lofi": t_lofi,
}

if __name__ == "__main__":
    outdir = sys.argv[1]
    only = sys.argv[2:] or list(TRACKS)
    os.makedirs(outdir, exist_ok=True)
    import json
    meta = {}
    for name in only:
        mix, title, desc = TRACKS[name]()
        path = os.path.join(outdir, name + ".ogg")
        write_ogg(path, mix)
        join = np.abs(mix[0] - mix[-1]).max()
        typ = np.percentile(np.abs(np.diff(mix, axis=0)), 99.9)
        print(f"{name}: {len(mix)/SR:.1f}s  salto no loop={join:.4f} (p99.9 normal={typ:.4f})  pico={np.abs(mix).max():.2f}")
        meta[name] = {"title": title, "desc": desc, "seconds": round(len(mix) / SR, 1)}
    with open(os.path.join(outdir, "_meta_" + "_".join(o[7:9] for o in only) + ".json"), "w") as f:
        json.dump(meta, f, ensure_ascii=False)
