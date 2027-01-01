"""Motor de síntese procedural: instrumentos, buffer circular (loop sem emenda) e masterização."""
import numpy as np

SR = 44100
rng_global = np.random.default_rng(0)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def env_adsr(n, a, d, s, r, sustain_len):
    """Envelope ADSR em amostras. sustain_len = duração até o release (s)."""
    t = np.arange(n) / SR
    e = np.empty(n)
    rel_start = max(sustain_len, a + d * 0.0)
    e = np.where(t < a, t / max(a, 1e-4), 1.0)
    dec = s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4))
    e = np.where(t >= a, dec, e)
    lvl_rel = np.interp(rel_start, t, e) if n > 0 else 0
    e = np.where(t >= rel_start, lvl_rel * np.exp(-(t - rel_start) / max(r, 1e-4) * 3), e)
    return e


def fade_edges(x, fin=0.002, fout=0.01):
    n = len(x)
    a = min(int(fin * SR), n)
    b = min(int(fout * SR), n)
    if a > 0:
        x[:a] *= np.linspace(0, 1, a)
    if b > 0:
        x[-b:] *= np.linspace(1, 0, b)
    return x


# ---------------------------------------------------------------- instrumentos
def epiano(f, dur, vel=0.7, rng=None):
    """Piano elétrico FM suave."""
    tail = 1.2
    n = int((dur + tail) * SR)
    t = np.arange(n) / SR
    idx = (1.4 * vel) * np.exp(-t / 0.25) + 0.15
    mod = np.sin(2 * np.pi * f * t)
    car = np.sin(2 * np.pi * f * t + idx * mod)
    tine = 0.05 * vel * np.sin(2 * np.pi * f * 7.0 * t) * np.exp(-t / 0.05)
    tau = np.clip(1.8 * (261.0 / f) ** 0.5, 0.5, 3.0)
    e = np.exp(-t / tau)
    rel = np.where(t > dur, np.exp(-(t - dur) / 0.25), 1.0)
    atk = np.minimum(t / 0.004, 1)
    return fade_edges((car + tine) * e * rel * atk * vel)


def pad(f, dur, vel=0.5, bright=1.0, atk=1.6, rel=2.2, rng=None, voices=3):
    rng = rng or rng_global
    n = int((dur + rel * 1.5) * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    cutoff = 1800 * bright
    for v in range(voices):
        det = (v - (voices - 1) / 2) * 0.004
        fv = f * (1 + det)
        k = 1
        while fv * k < min(6000, SR / 2 - 500):
            amp = (1.0 / k ** 1.1) / np.sqrt(1 + (fv * k / cutoff) ** 4)
            if amp < 0.002:
                break
            out += amp * np.sin(2 * np.pi * fv * k * t + rng.uniform(0, 2 * np.pi))
            k += 1
    out /= voices
    e = np.minimum(t / atk, 1.0)
    e = np.where(t > dur, np.exp(-(t - dur) / rel * 2.5), e) * np.where(t > dur, 1, 1)
    # aplica release a partir do nível atingido
    lvl = min(dur / atk, 1.0)
    e = np.where(t > dur, lvl * np.exp(-(t - dur) / rel * 2.5), e)
    return fade_edges(out * e * vel * 0.5, 0.01, 0.05)


def kalimba(f, dur=None, vel=0.7, rng=None):
    n = int(2.5 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 1.1)
    x += 0.18 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / 0.12)
    x += 0.08 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t / 0.4)
    atk = np.minimum(t / 0.003, 1)
    return fade_edges(x * atk * vel)


def marimba(f, dur=None, vel=0.7, rng=None):
    n = int(1.8 * SR)
    t = np.arange(n) / SR
    tau = np.clip(0.7 * (220 / f) ** 0.4, 0.25, 1.0)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / tau)
    x += 0.3 * np.sin(2 * np.pi * f * 4.0 * t) * np.exp(-t / 0.1)
    x += 0.07 * np.sin(2 * np.pi * f * 9.9 * t) * np.exp(-t / 0.03)
    atk = np.minimum(t / 0.002, 1)
    return fade_edges(x * atk * vel)


def bell(f, dur=None, vel=0.6, rng=None):
    n = int(4.0 * SR)
    t = np.arange(n) / SR
    parts = [(1.0, 1.0, 2.5), (2.0, 0.25, 1.4), (2.76, 0.18, 0.9), (5.4, 0.07, 0.35), (8.93, 0.03, 0.15)]
    x = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d) for r, a, d in parts)
    atk = np.minimum(t / 0.002, 1)
    return fade_edges(x * atk * vel * 0.7)


def pluck(f, dur=None, vel=0.7, rng=None, pos=0.23, tau0=1.6):
    """Corda dedilhada aditiva (tipo violão de nylon)."""
    n = int(2.8 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    k = 1
    while f * k < 7000 and k < 30:
        amp = abs(np.sin(np.pi * k * pos)) / k ** 1.25
        tau = tau0 / (1 + 0.35 * (k - 1) ** 1.3) * (196 / f) ** 0.3
        x += amp * np.sin(2 * np.pi * f * k * t) * np.exp(-t / tau)
        k += 1
    atk = np.minimum(t / 0.0015, 1)
    return fade_edges(x * atk * vel * 0.8)


def flute(f, dur, vel=0.5, rng=None):
    rng = rng or rng_global
    rel = 0.35
    n = int((dur + rel * 2) * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.004 * np.minimum(np.maximum(t - 0.35, 0) / 0.4, 1) * np.sin(2 * np.pi * 4.8 * t)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    x = np.sin(ph) + 0.12 * np.sin(2 * ph) + 0.04 * np.sin(3 * ph)
    noise = rng.standard_normal(n)
    # sopro filtrado de leve
    from scipy.signal import butter, sosfilt
    sos = butter(2, [max(f * 0.8, 200), min(f * 3, 8000)], btype="band", fs=SR, output="sos")
    x += 0.05 * sosfilt(sos, noise)
    e = np.minimum(t / 0.09, 1.0)
    e = np.where(t > dur, np.exp(-(t - dur) / rel * 2.5), e)
    return fade_edges(x * e * vel * 0.6, 0.01, 0.03)


def bass(f, dur, vel=0.7, rng=None):
    rel = 0.25
    n = int((dur + rel * 2) * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.18 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.3)
    e = np.minimum(t / 0.015, 1.0) * (0.75 + 0.25 * np.exp(-t / 0.4))
    e = np.where(t > dur, e * np.exp(-(t - dur) / rel * 3), e)
    return fade_edges(x * e * vel)


def synth_arp(f, dur, vel=0.6, rng=None, cutoff=1500.0, reso=0.0):
    rel = 0.5
    n = int((dur + rel * 2) * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    fc_t = cutoff * (0.5 + 0.5 * np.exp(-t / 0.15)) + 200
    k = 1
    while f * k < 8000 and k < 40:
        g = 1.0 / np.sqrt(1 + (f * k / fc_t) ** 4)
        x += (1.0 / k) * g * np.sin(2 * np.pi * f * k * t + 0.3 * k)
        k += 1
    e = np.minimum(t / 0.004, 1) * np.exp(-t / 0.45)
    e = np.where(t > dur, e * np.exp(-(t - dur) / rel * 3), e)
    return fade_edges(x * e * vel * 0.5)


def lead_soft(f, dur, vel=0.5, rng=None):
    """Lead de síntese macio (triângulo filtrado) com vibrato leve."""
    rel = 0.4
    n = int((dur + rel * 2) * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.003 * np.minimum(np.maximum(t - 0.3, 0) / 0.5, 1) * np.sin(2 * np.pi * 5.0 * t)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    x = np.zeros(n)
    for k in (1, 3, 5, 7):
        x += ((-1) ** ((k - 1) // 2)) / k ** 2 * np.sin(k * ph)
    e = np.minimum(t / 0.05, 1.0)
    e = np.where(t > dur, np.exp(-(t - dur) / rel * 3), e)
    return fade_edges(x * e * vel * 0.7, 0.01, 0.03)


# ---------------------------------------------------------------- percussão
def _noise(n, rng):
    return rng.standard_normal(n)


def kick_soft(vel=0.7, rng=None):
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    f = 45 + 70 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t / 0.16)
    return fade_edges(x * vel, 0.001, 0.02)


def hat_soft(vel=0.3, rng=None, tau=0.025):
    from scipy.signal import butter, sosfilt
    rng = rng or rng_global
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    sos = butter(2, [6000, 11000], btype="band", fs=SR, output="sos")
    x = sosfilt(sos, _noise(n, rng)) * np.exp(-t / tau)
    return fade_edges(x * vel * 0.8, 0.0005, 0.01)


def shaker(vel=0.3, rng=None):
    from scipy.signal import butter, sosfilt
    rng = rng or rng_global
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    sos = butter(2, [3500, 9000], btype="band", fs=SR, output="sos")
    e = np.minimum(t / 0.012, 1) * np.exp(-t / 0.045)
    x = sosfilt(sos, _noise(n, rng)) * e
    return fade_edges(x * vel, 0.001, 0.01)


def brush_snare(vel=0.4, rng=None):
    from scipy.signal import butter, sosfilt
    rng = rng or rng_global
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    sos = butter(2, [900, 5000], btype="band", fs=SR, output="sos")
    e = np.minimum(t / 0.006, 1) * np.exp(-t / 0.11)
    x = sosfilt(sos, _noise(n, rng)) * e
    x += 0.3 * np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05)
    return fade_edges(x * vel, 0.001, 0.02)


def rim_soft(vel=0.3, rng=None):
    n = int(0.15 * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 820 * t) + 0.5 * np.sin(2 * np.pi * 1650 * t)) * np.exp(-t / 0.018)
    return fade_edges(x * vel, 0.0005, 0.01)


# ---------------------------------------------------------------- buffer circular
class Loop:
    """Buffer estéreo circular: tudo que passa do fim volta no começo, então o loop fecha sem emenda."""

    def __init__(self, bpm, bars, beats_per_bar=4, seed=1):
        self.bpm = bpm
        self.bars = bars
        self.bpb = beats_per_bar
        self.spb = 60.0 / bpm
        self.N = int(round(bars * beats_per_bar * self.spb * SR))
        self.buses = {}
        self.rng = np.random.default_rng(seed)

    def bus(self, name):
        if name not in self.buses:
            self.buses[name] = np.zeros((self.N, 2))
        return self.buses[name]

    def beat_time(self, beat):
        return beat * self.spb

    def add(self, bus, sig, t_sec, pan=0.0, gain=1.0):
        b = self.bus(bus)
        start = int(round(t_sec * SR)) % self.N
        lg = np.cos((pan + 1) * np.pi / 4) * gain
        rg = np.sin((pan + 1) * np.pi / 4) * gain
        pos = 0
        L = len(sig)
        while pos < L:
            s = (start + pos) % self.N
            take = min(L - pos, self.N - s)
            b[s:s + take, 0] += sig[pos:pos + take] * lg
            b[s:s + take, 1] += sig[pos:pos + take] * rg
            pos += take

    def note(self, bus, inst, midi, beat, dur_beats, vel=0.7, pan=0.0, gain=1.0, human=0.008, **kw):
        t = self.beat_time(beat) + self.rng.uniform(-human, human)
        v = vel * self.rng.uniform(0.9, 1.05)
        sig = inst(mtof(midi), dur_beats * self.spb, v, rng=self.rng, **kw) if inst not in (kalimba, marimba, bell, pluck) \
            else inst(mtof(midi), None, v, rng=self.rng, **kw)
        self.add(bus, sig, t, pan, gain)

    def hit(self, bus, fn, beat, vel=0.5, pan=0.0, gain=1.0, human=0.006, **kw):
        t = self.beat_time(beat) + self.rng.uniform(-human, human)
        sig = fn(vel * self.rng.uniform(0.85, 1.05), rng=self.rng, **kw)
        self.add(bus, sig, t, pan, gain)

    def lfo(self, cycles_per_loop, phase=0.0):
        """LFO com número inteiro de ciclos por loop (fecha o loop certinho)."""
        t = np.arange(self.N) / self.N
        return np.sin(2 * np.pi * (cycles_per_loop * t + phase))


# ---------------------------------------------------------------- efeitos (circulares)
def reverb_ir(seconds=3.0, predelay=0.02, damp=4500.0, seed=7):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = np.zeros((n, 2))
    from scipy.signal import butter, sosfilt
    for ch in range(2):
        nz = rng.standard_normal(n)
        bright = sosfilt(butter(2, damp, fs=SR, output="sos"), nz) * np.exp(-t / (seconds * 0.12))
        dark = sosfilt(butter(2, damp * 0.35, fs=SR, output="sos"), nz) * np.exp(-t / (seconds * 0.22))
        ir[:, ch] = 0.6 * bright + 0.8 * dark
    d = int(predelay * SR)
    ir = np.roll(ir, d, axis=0)
    ir[:d] = 0
    ir /= np.sqrt((ir ** 2).sum(axis=0))
    return ir


def circ_convolve(x, ir):
    N = x.shape[0]
    out = np.zeros_like(x)
    for ch in range(2):
        h = np.zeros(N)
        L = min(len(ir), N)
        h[:L] = ir[:L, ch]
        out[:, ch] = np.fft.irfft(np.fft.rfft(x[:, ch]) * np.fft.rfft(h), N)
    return out


def circ_eq(x, hp=35.0, lp=9000.0, lp_order=2, low_shelf_db=0.0, shelf_f=200.0):
    N = x.shape[0]
    f = np.fft.rfftfreq(N, 1 / SR)
    g = 1.0 / np.sqrt(1 + (hp / np.maximum(f, 1e-3)) ** 4)
    g *= 1.0 / np.sqrt(1 + (f / lp) ** (2 * lp_order))
    if low_shelf_db:
        g *= 10 ** (low_shelf_db / 20 / np.sqrt(1 + (f / shelf_f) ** 2)) ** 1
    out = np.empty_like(x)
    for ch in range(2):
        out[:, ch] = np.fft.irfft(np.fft.rfft(x[:, ch]) * g, N)
    return out


def circ_delay(x, secs, feedback=0.35, taps=5, pingpong=True):
    out = np.zeros_like(x)
    d = int(secs * SR)
    for i in range(1, taps + 1):
        s = np.roll(x, d * i, axis=0) * feedback ** i
        if pingpong and i % 2 == 1:
            s = s[:, ::-1]
        out += s
    return out


def master(x, target_rms_db=-19.0, ceiling=0.89):
    x = x - x.mean(axis=0)
    rms = np.sqrt((x ** 2).mean())
    x *= 10 ** (target_rms_db / 20) / max(rms, 1e-9)
    # saturação suave em vez de limitador duro
    x = np.tanh(x * 1.1) / 1.1
    pk = np.abs(x).max()
    if pk > ceiling:
        x *= ceiling / pk
    return x


def write_ogg(path, x, quality=0.5):
    """Grava OGG Vorbis em blocos (gravar tudo de uma vez derruba o libsndfile)."""
    import soundfile as sf
    x = np.asarray(x, dtype=np.float32)
    ch = 1 if x.ndim == 1 else x.shape[1]
    with sf.SoundFile(path, "w", SR, ch, format="OGG", subtype="VORBIS") as f:
        try:
            f._cdata  # noqa
            import soundfile as _s
            f._check_if_closed()
            _s._snd.sf_command(f._file, 0x1300, _s._ffi.new("double*", quality), _s._ffi.sizeof("double"))
        except Exception:
            pass
        for i in range(0, len(x), 8192):
            f.write(x[i:i + 8192])
