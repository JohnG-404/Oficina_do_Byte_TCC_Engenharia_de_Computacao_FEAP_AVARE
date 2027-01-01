# Inventário de créditos e licenças

Levantamento de 23/12/2026, sobre a versão 1.6. A coluna **Situação** separa o que tem prova do que depende dos autores. A lista arquivo por arquivo do que falta está em [`arte-e-sons-sem-origem.md`](arte-e-sons-sem-origem.md).

- **Comprovado**: a origem e a licença aparecem no próprio arquivo ou na fonte oficial.
- **Origem indicada**: o arquivo traz um registro da ferramenta usada, mas a autoria e os termos ainda precisam ser confirmados.
- **Confirmar com os autores**: não há registro de origem no arquivo nem no projeto.

"Em uso" conta os arquivos citados por cenas, prefabs ou assets. Arquivos carregados por código não entram na conta.

## Uso de inteligência artificial

Parte da arte do jogo foi feita com ferramentas de IA:

- **ChatGPT (OpenAI):** a imagem do Prof Byte (`Assets/Images/portuduun.png`).
- **Claude (Anthropic):** 101 imagens, a maioria de interface, fornecidas pelo Claude, que pode tê-las criado ou modificado.

- **Claude (Anthropic):** o código que sintetiza as 8 músicas e os 24 efeitos em OGG ([`Ferramentas/audio`](../Ferramentas/audio)).

A informação sobre as imagens vem do registro gravado nos próprios arquivos, explicado na seção [Arte](#arte). Ela não cobre as imagens sem registro, que ainda dependem da confirmação dos autores.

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
| `Assets/Images/Packs/Metal` | 0 de 19 | Nenhuma | — | Confirmar com os autores |
| `Assets/Images/Packs/Terra` | 0 de 19 | Nenhuma | — | Confirmar com os autores |
| `Assets/Images/Packs/Tijolo` | 0 de 19 | Nenhuma | — | Confirmar com os autores |
| `Assets/Images/Packs/TileComplete` | 0 de 144 | Nenhuma | — | Confirmar com os autores |
| `Assets/Images/Packs/Tecno` | 30 de 35 | Nenhuma | — | Confirmar com os autores |
| `Assets/Images/Packs/UI` | 10 de 149 | Nenhuma | — | Confirmar com os autores |
| `Assets/Images/Tiles Cena Sprites` (água, areia, gelo, pedra branca, terra e grama) | 0 de 135 | Nenhuma | — | Confirmar com os autores |
| `Assets/Images/EditorKit` | parte dos arquivos | 7 imagens de `cenario` com credencial da Anthropic; as demais têm versão SVG ou nenhum registro | — | Origem indicada nas 7; confirmar as demais |
| `Assets/Images/portuduun.png` (Prof Byte) | em uso | Credencial da OpenAI: criada no ChatGPT (GPT-4o), marcada como mídia gerada por IA | Termos da OpenAI, a conferir | Origem indicada |
| `Assets/Art/UI/Icone/icone_jogo.png` | em uso | Credencial da Anthropic; mostra o Prof Byte | — | Origem indicada |
| `Assets/Art/UI/Sprites` | 73 de 77 | 70 imagens com credencial da Anthropic | — | Origem indicada nas 70; confirmar as demais |
| `Assets/Art/UI/Aplicacao` | 5 de 6 | 5 imagens com credencial da Anthropic | — | Origem indicada nas 5; confirmar a outra |
| `Assets/Art/UI/Dica` | 5 de 5 | 5 imagens com credencial da Anthropic | — | Origem indicada |
| `Assets/Images/InteracaoVida` | 13 de 13 | 13 imagens com credencial da Anthropic | — | Origem indicada |
| `Assets/Art/Personagens`, `Assets/Art/IA`, `Assets/Art/Aplicacao`, `Assets/Art/TemaLab`, `Assets/Art/UI/Backgrounds` | quase todas | Nenhuma | — | Confirmar com os autores |
| `Assets/Anim` (jogador, moeda, cartão, alavanca, lâmpada e outros) | a maioria | Nenhuma | — | Confirmar com os autores |
| `Assets/Images/player`, `Interação`, `PassagemBaixa`, `Scene_Col_Rig`, `Trap` | parte | Nenhuma | — | Confirmar com os autores |

**O que é a credencial.** Ela é um registro assinado (padrão C2PA) gravado dentro da imagem. A da OpenAI afirma que a imagem foi criada por IA. A da Anthropic diz apenas que o Claude forneceu o arquivo a pedido de um usuário e *pode* ter criado ou modificado o conteúdo. Ela não prova a autoria do desenho.

## Áudio

| Arquivos | Origem encontrada | Situação |
|---|---|---|
| `Assets/Resources/Audio/Musicas` (8 OGG) e `Efeitos` (24 OGG) | Síntese em código, escrito com o Claude (Anthropic) para o projeto, em [`Ferramentas/audio`](../Ferramentas/audio). O código gera de novo os 32 arquivos com o mesmo áudio (`python Ferramentas/audio/gerar.py`). Não usa amostras de terceiros. | Comprovado |
| `Assets/Resources/Audio/SFX/typewriter_*.wav` (4 WAV) | Nenhuma: os arquivos não têm metadados. | Confirmar com os autores |

## Perguntas para os autores

1. **Tilesets** (`Metal`, `Terra`, `Tijolo`, `TileComplete`, `Tecno` e `Tiles Cena Sprites`): quem fez, com qual ferramenta, ou de qual site e página vieram?
2. **Interface** (`Packs/UI` e `EditorKit`): mesma pergunta.
3. **Personagens e animações** (`Art/Personagens`, `Anim`, `Images/player`): foram desenhados por vocês, encomendados ou gerados?
4. **Prof Byte** (`portuduun.png`): quem gerou a imagem, e em qual conta do ChatGPT?
5. **Imagens com credencial da Anthropic**: foram criadas com o Claude ou só editadas por ele a partir de arte de vocês?
6. **`typewriter_*.wav`**: foi gerado por código ou baixado? De onde?
