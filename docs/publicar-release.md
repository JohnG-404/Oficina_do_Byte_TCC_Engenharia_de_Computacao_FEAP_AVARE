# Publicar a versão 1.6

Passo a passo e texto para publicar o instalador na página de Releases do GitHub. Nada aqui é automático.

## Antes de publicar

- [ ] A versão 1.6 está na `main`.
- [ ] A origem e a licença da arte foram confirmadas pelos autores.
- [ ] Os autores concordam em tornar o instalador público, inclusive em relação ao andamento da pesquisa.
- [ ] O instalador foi testado em um computador sem a Unity: instalar, jogar do Menu até a primeira fase e desinstalar.

## Arquivo

| | |
|---|---|
| Arquivo | `Instalador/Saida/OficinaDoByte_Instalador_1.6.exe` (fica só no PC, fora do git) |
| Tamanho | 39.464.270 bytes |
| Gerado em | 16/11/2026 |
| SHA-256 | `871045c44ec4471d5413b93e20c289ef52e9ce6777dc830131da9ef2888efb14` |

Se o instalador for gerado de novo, atualize o tamanho, a data e o SHA-256. Para conferir no PowerShell:

```powershell
Get-FileHash "Instalador\Saida\OficinaDoByte_Instalador_1.6.exe"
```

## Passos

1. No GitHub, abra **Releases → Draft a new release**.
2. Em **Choose a tag**, crie `v1.6` com destino na `main`.
3. Título: `Oficina do Byte 1.6`.
4. Cole o texto abaixo.
5. Anexe `OficinaDoByte_Instalador_1.6.exe` e os arquivos de `docs/licencas/`.
6. Use **Save draft**, revise e só então clique em **Publish release**.
7. Baixe o arquivo publicado e confira o SHA-256.

## Texto da release

> **Oficina do Byte 1.6**
>
> Jogo educativo 2D de plataforma que ensina fundamentos de criação de jogos: física, interação, animação e inteligência artificial. Trabalho de Conclusão de Curso de Engenharia de Computação da FEAP Avaré (2026).
>
> **Como instalar**
> 1. Baixe `OficinaDoByte_Instalador_1.6.exe`.
> 2. Abra o arquivo e siga as telas. Não precisa de senha de administrador para instalar só no seu usuário.
> 3. O instalador não tem assinatura digital, então o Windows pode mostrar um aviso.
>
> **Requisito:** Windows 64 bits.
>
> **Novidades desde a 1.5**
> - Questionário com 12 perguntas revisadas e alternativas em ordem sorteada.
> - Contador de bateria na fase Animator e zonas de câmera.
> - Correções no guarda da fase de IA e nos itens e plataformas da fase Interação e Vida.
>
> **Dados:** o progresso e os registros ficam só no computador, em `AppData\LocalLow\FEAP Avare\Oficina do Byte`, e não são apagados ao desinstalar.
>
> **Fontes:** Baloo 2, Nunito, JetBrains Mono e Liberation Sans, sob a SIL Open Font License 1.1.
>
> **SHA-256:** `871045c44ec4471d5413b93e20c289ef52e9ce6777dc830131da9ef2888efb14`
