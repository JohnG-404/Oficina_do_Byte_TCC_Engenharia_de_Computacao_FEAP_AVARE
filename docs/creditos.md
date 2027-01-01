# Inventário de créditos e licenças

Levantamento de 23/12/2026, sobre a versão 1.6. A coluna **Situação** separa o que tem prova do que depende dos autores. A lista arquivo por arquivo do que falta está em [`arte-e-sons-sem-origem.md`](arte-e-sons-sem-origem.md).

- **Comprovado**: a origem e a licença aparecem no próprio arquivo ou na fonte oficial.
- **Origem indicada**: o arquivo traz um registro da ferramenta usada, mas a autoria e os termos ainda precisam ser confirmados.
- **Declarado pelos autores**: um dos autores informou a origem (31/12/2026), sem prova no arquivo.
- **Confirmar com os autores**: não há registro de origem no arquivo nem no projeto.

"Em uso" conta os arquivos citados por cenas, prefabs ou assets. Arquivos carregados por código não entram na conta.

## Uso de inteligência artificial

Segundo um dos autores (31/12/2026), **toda a arte e os sons foram feitos com o Claude (Anthropic)**, inclusive os `typewriter_*.wav`; a exceção é o Prof Byte (`portuduun.png`), cujo arquivo registra criação no ChatGPT. Não há no repositório sinal de outro serviço de geração de imagens ou sons. O que os próprios arquivos registram:

- **ChatGPT (OpenAI):** a imagem do Prof Byte (`Assets/Images/portuduun.png`).
- **Claude (Anthropic):** 101 imagens, a maioria de interface, fornecidas pelo Claude, que pode tê-las criado ou modificado.

- **Claude (Anthropic):** o código que sintetiza as 8 músicas e os 24 efeitos em OGG ([`Ferramentas/audio`](../Ferramentas/audio)).

A informação sobre as imagens vem do registro gravado nos próprios arquivos, explicado na seção [Arte](#arte). Nas imagens sem registro, a origem vem só da declaração do autor.

## Fontes

| Fonte | Arquivos | Autoria | Licença | Redistribuir | Situação |
|---|---|---|---|---|---|
| JetBrains Mono (Medium, Bold) | `Assets/Art/UI/Fonts` | The JetBrains Mono Project Authors | [SIL OFL 1.1](licencas/JetBrainsMono-OFL.txt) | Sim, com o texto da licença | Comprovado ([fonte oficial](https://github.com/JetBrains/JetBrainsMono)) |
| Baloo 2 (ExtraBold) | `Assets/Art/UI/Fonts` | The Baloo 2 Project Authors (Ek Type) | [SIL OFL 1.1](licencas/Baloo2-OFL.txt) | Sim, com o texto da licença | Comprovado ([fonte oficial](https://github.com/EkType/Baloo2)) |
| Nunito (Bold, ExtraBold) | `Assets/Art/UI/Fonts` | The Nunito Project Authors | [SIL OFL 1.1](licencas/Nunito-OFL.txt) | Sim, com o texto da licença | Comprovado ([fonte oficial](https://github.com/googlefonts/nunito)) |
| Liberation Sans | `Assets/TextMesh Pro/Fonts` | Google e Red Hat | [SIL OFL 1.1](<../Assets/TextMesh Pro/Fonts/LiberationSans - OFL.txt>) | Sim, com o texto da licença | Comprovado ([fonte oficial](https://github.com/liberationfonts/liberation-fonts)) |

## Arquivos de exemplo do TextMesh Pro

Vêm com o pacote da Unity, em `Assets/TextMesh Pro`.

| Item | Licença | Situação |
|---|---|---|
| Anton, Bangers, Oswald, Unity | SIL OFL 1.1, com o texto na pasta `Examples & Extras/Fonts` | Comprovado. Bangers é usada em `InteractionConfigPanel.prefab`. |
| Roboto | Apache 2.0, com o texto na mesma pasta | Comprovado |
| Electronic Highway Sign | Sem licença no arquivo nem na pasta | Não comprovado |
| `Sprites/EmojiOne.png` | O arquivo que acompanha a imagem credita a EmojiOne e manda consultar os termos no site | Versão e termos não comprovados. Nenhum texto do jogo usa `<sprite>`. |

## Arte

| Pasta | Imagens PNG em uso | Origem encontrada | Autor e licença | Situação |
|---|---|---|---|---|
| `Assets/Images/Packs/Metal` | 0 de 19 | Nenhuma | — | Declarado pelos autores: feito com o Claude |
| `Assets/Images/Packs/Terra` | 0 de 19 | Nenhuma | — | Declarado pelos autores: feito com o Claude |
| `Assets/Images/Packs/Tijolo` | 0 de 19 | Nenhuma | — | Declarado pelos autores: feito com o Claude |
| `Assets/Images/Packs/TileComplete` | 0 de 144 | Nenhuma | — | Declarado pelos autores: feito com o Claude |
| `Assets/Images/Packs/Tecno` | 30 de 35 | Nenhuma | — | Declarado pelos autores: feito com o Claude |
| `Assets/Images/Packs/UI` | 10 de 149 | Nenhuma | — | Declarado pelos autores: feito com o Claude |
| `Assets/Images/Tiles Cena Sprites` (água, areia, gelo, pedra branca, terra e grama) | 0 de 135 | Nenhuma | — | Declarado pelos autores: feito com o Claude |
| `Assets/Images/EditorKit` | parte dos arquivos | 7 imagens de `cenario` com credencial da Anthropic; as demais têm versão SVG ou nenhum registro | — | Origem indicada nas 7; as demais: declarado pelos autores (Claude) |
| `Assets/Images/portuduun.png` (Prof Byte) | em uso | Credencial da OpenAI: criada no ChatGPT (GPT-4o), marcada como mídia gerada por IA | Termos da OpenAI, a conferir | Origem indicada |
| `Assets/Art/UI/Icone/icone_jogo.png` | em uso | Credencial da Anthropic; mostra o Prof Byte | — | Origem indicada |
| `Assets/Art/UI/Sprites` | 73 de 77 | 70 imagens com credencial da Anthropic | — | Origem indicada nas 70; as demais: declarado pelos autores (Claude) |
| `Assets/Art/UI/Aplicacao` | 5 de 6 | 5 imagens com credencial da Anthropic | — | Origem indicada nas 5; a outra: declarado pelos autores (Claude) |
| `Assets/Art/UI/Dica` | 5 de 5 | 5 imagens com credencial da Anthropic | — | Origem indicada |
| `Assets/Images/InteracaoVida` | 13 de 13 | 13 imagens com credencial da Anthropic | — | Origem indicada |
| `Assets/Art/Personagens`, `Assets/Art/IA`, `Assets/Art/Aplicacao`, `Assets/Art/TemaLab`, `Assets/Art/UI/Backgrounds` | quase todas | Nenhuma | — | Declarado pelos autores: feito com o Claude |
| `Assets/Anim` (jogador, moeda, cartão, alavanca, lâmpada e outros) | a maioria | Nenhuma | — | Declarado pelos autores: feito com o Claude |
| `Assets/Images/player`, `Interação`, `PassagemBaixa`, `Scene_Col_Rig`, `Trap` | parte | Nenhuma | — | Declarado pelos autores: feito com o Claude |

**O que é a credencial.** Ela é um registro assinado (padrão C2PA) gravado dentro da imagem. A da OpenAI afirma que a imagem foi criada por IA. A da Anthropic diz apenas que o Claude forneceu o arquivo a pedido de um usuário e *pode* ter criado ou modificado o conteúdo. Ela não prova a autoria do desenho.

## Áudio

| Arquivos | Origem encontrada | Situação |
|---|---|---|
| `Assets/Resources/Audio/Musicas` (8 OGG) e `Efeitos` (24 OGG) | Síntese em código, escrito com o Claude (Anthropic) para o projeto, em [`Ferramentas/audio`](../Ferramentas/audio). O código gera de novo os 32 arquivos com o mesmo áudio (`python Ferramentas/audio/gerar.py`). Não usa amostras de terceiros. | Comprovado |
| `Assets/Resources/Audio/SFX/typewriter_*.wav` (4 WAV) | Os arquivos não têm metadados. | Declarado pelos autores: feito com o Claude |

## Perguntas para os autores

1. **Prof Byte** (`portuduun.png`): o arquivo registra o ChatGPT, e a declaração geral é de que tudo foi feito com o Claude. Qual vale para esta imagem?
