"""Gera de novo as músicas e os efeitos usados pelo jogo e compara com os de Assets.

Uso (na raiz do repositório):
    pip install -r Ferramentas/audio/requirements.txt
    python Ferramentas/audio/gerar.py [pasta_de_saida]

Não altera nada em Assets. Sai com erro se algum som ficar diferente.
"""
import os
import sys
import tempfile

import numpy as np
import soundfile as sf

import compose
import sfx
import sfx2
import synth

AUDIO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Resources", "Audio")

# Versões ajustadas depois da primeira rodada, gravadas com o nome antigo.
AJUSTADOS = {
    "sfx_acerto_4": sfx2.acerto_suave,
    "sfx_porta_abrir_1": lambda: sfx2.porta_abrir_suave(1),
    "sfx_porta_fechar_1": lambda: sfx2.porta_fechar_suave(1),
}


def gerar(nome):
    if nome in compose.TRACKS:
        return compose.TRACKS[nome]()[0]
    if nome in AJUSTADOS:
        return AJUSTADOS[nome]().astype(np.float32)
    tipo, variacao = nome[len("sfx_"):].rsplit("_", 1)
    variacao = int(variacao)
    # Variações acima da quantidade da rodada 1 (sfx.py) vêm da rodada 2 (sfx2.py).
    for chave, funcao, quantas, *_ in sfx.SFX:
        if chave == tipo and variacao <= quantas:
            return funcao(variacao).astype(np.float32)
    for chave, funcao, *_ in sfx2.NEW:
        if chave == tipo:
            return funcao(variacao).astype(np.float32)
    raise ValueError(f"sem gerador para {nome}")


def main():
    saida = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="audio_")
    os.makedirs(saida, exist_ok=True)
    diferentes, total = [], 0
    for pasta in ("Efeitos", "Musicas"):
        origem = os.path.join(AUDIO, pasta)
        for arquivo in sorted(f for f in os.listdir(origem) if f.endswith(".ogg")):
            novo = os.path.join(saida, arquivo)
            synth.write_ogg(novo, gerar(arquivo[:-4]))
            a, _ = sf.read(os.path.join(origem, arquivo))
            b, _ = sf.read(novo)
            igual = a.shape == b.shape and np.allclose(a, b, atol=1e-3)
            total += 1
            if not igual:
                diferentes.append(arquivo)
            print(("igual     " if igual else "DIFERENTE ") + arquivo)
    print(f"{total - len(diferentes)} de {total} sons iguais aos do jogo. Arquivos gerados em {saida}")
    return 1 if diferentes else 0


if __name__ == "__main__":
    sys.exit(main())
