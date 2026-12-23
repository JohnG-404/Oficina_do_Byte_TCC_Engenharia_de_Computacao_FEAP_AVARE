# Guia do professor

Como usar o **Oficina do Byte** em aula. Este guia descreve só o que o jogo já faz na versão 1.6.

## Objetivo

O jogo apresenta os fundamentos da criação de jogos na Unity: física, interação, animação e inteligência artificial. O aluno monta código e configura componentes para fazer cada fase funcionar e vê o resultado na própria fase.

Um questionário de 12 perguntas é respondido antes da primeira fase e repetido depois da última, para comparar o que o aluno sabia antes e depois de jogar.

## Conteúdos por fase

| # | Fase | Conteúdos |
|---|---|---|
| 1 | Física | Movimento, câmera, Rigidbody2D, Collider2D e pulo, em 5 puzzles de encaixe de código |
| 2 | Aplicação da Física | Uso desses componentes no cenário |
| 3 | Interação | Ação e consequência, triggers e colisões, tag Player, "uma vez" ou "sempre" |
| 4 | Interação e Vida | Dano, cura, barra de vida (dado, evento e tela) e Game Over |
| 5 | Animação quadro a quadro | Ordem dos quadros, FPS e loop |
| 6 | Animator | Estados, transições e parâmetros |
| 7 | IA: o cérebro do guarda | Máquina de estados, transições e Raycast |
| 8 | IA: guarda e aliado | Configuração de um inimigo e de um aliado |

As fases são jogadas em ordem, e cada uma libera a seguinte. O progresso fica salvo, então a turma pode continuar em outra aula **no mesmo computador e com o mesmo jogador**.

O questionário cobre os mesmos assuntos em quatro blocos: Física e movimento (5 perguntas), Interação e vida (3), Animação (2) e IA (2).

## Preparar os computadores

1. Use computadores com **Windows 64 bits**, teclado e mouse. Os puzzles são de arrastar e soltar.
2. Rode o instalador `OficinaDoByte_Instalador_1.6.exe`. Ele não pede senha de administrador quando instala só para o usuário atual.
3. O instalador não tem assinatura digital. O Windows pode mostrar um aviso na primeira execução. Confira se o arquivo veio da página oficial do projeto.
4. Abra o jogo uma vez em cada computador antes da aula e confira o som e a resolução em **Configurações**.
5. Se o laboratório apaga os arquivos ao reiniciar, exporte os resultados **antes** de desligar (veja abaixo).

O jogo não precisa da Unity instalada.

## Durante a aula

1. No Menu, cada aluno clica em **Escolher** e joga com um apelido (2 a 12 caracteres) ou como anônimo.
2. O aluno responde ao questionário inicial. O jogo não mostra quais respostas estão certas, para não ensinar a resposta antes das fases.
3. O aluno joga as 8 fases.
4. No fim, responde ao questionário final e vê a comparação das duas notas.

Controles principais: A/D ou setas para andar, Espaço para pular, E para interagir, C para agachar e Esc para pausar. Segurar R por 1 segundo reinicia a fase. As teclas podem ser trocadas em **Configurações → Controles**.

**Privacidade:** o apelido aparece nos arquivos de resultado e no nome deles. Para não identificar alunos, oriente a turma a jogar como anônimo ou a não usar o nome verdadeiro.

**Respostas do questionário:** elas podem ser lidas no código-fonte, que é público. Evite passar o endereço do repositório aos alunos antes do questionário final.

## Modo professor

Os atalhos não têm botão na tela, para os alunos não usarem sem querer.

| Atalho | Onde | O que faz |
|---|---|---|
| Ctrl+Shift+U | Seleção de fases | Liga ou desliga o modo professor, que libera todas as fases. Desligar não apaga o progresso. |
| Ctrl+Shift+E | Seleção de fases, com o modo professor ligado | Exporta os resultados deste computador |
| Ctrl+Shift+P | Questionário | Pula o questionário, que fica registrado como "pulado" |
| P | Resultado do questionário final | Abre a pasta dos registros |

Se o questionário final for feito pelo modo professor antes de o aluno concluir as 8 fases, a nota é registrada com a marca `modo_professor`, para poder ser separada na análise.

## Exportar os resultados

1. No Menu, abra **Seleção de fases**.
2. Aperte **Ctrl+Shift+U** para ligar o modo professor.
3. Aperte **Ctrl+Shift+E**. O jogo cria na Área de Trabalho uma pasta chamada `Oficina do Byte - registros PC <código> <data e hora>` e a abre.
4. Copie a pasta e aperte **Ctrl+Shift+U** de novo para desligar o modo professor.
5. Repita em cada computador.

A exportação copia os dados. Os originais continuam no computador.

### O que vem na pasta

- **`resumo_jogadores.csv`**: uma linha por jogador, com a situação e os acertos do questionário inicial e do final, as fases concluídas e, por fase, conclusão, minutos (sem pausas), erros, quedas e entradas.
- **`sessao_<jogador>_<data>.csv`**: um arquivo por sessão, com cada evento do jogo nas colunas `sessao; data_hora; segundos; cena; evento; detalhe; jogador`.

Os arquivos usam `;` e abrem no Excel em português. Jogadores anônimos aparecem como `anonimo-007-K3`. O final é um código sorteado para cada computador, o que permite juntar os dados de vários PCs.

Trate esses arquivos como dados dos alunos: guarde em local restrito e não envie para o repositório do projeto.
