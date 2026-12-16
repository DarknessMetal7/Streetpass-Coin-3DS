# Streetpass Coin 3DS

Homebrew nosso, por **DarknessMetal7**, que enche as **Play Coins**
(moedas do StreetPass) até o máximo que o sistema aceita: **300**.

## Como usar

1. Instale o `.cia` (FBI) ou abra o `.3dsx` pelo Homebrew Launcher.
2. O app mostra quantas moedas você tem agora.
3. Aperte **A** (ou toque em "ENCHER ATÉ 300") e confirme com **A**.
4. Pronto: 300 Play Coins. **X** relê as moedas, **B** sai.

## Segurança

- Só o campo do total de moedas é alterado, e nunca acima de 300
  (o limite do próprio sistema).
- Antes de escrever, o app confere o arquivo (magic e tamanho);
  depois de escrever, lê de volta pra confirmar.
- Qualquer falha vira mensagem na tela: nada é alterado e o app
  nunca fecha sozinho por erro.
- Sem o `dspfirm.cdc` no SD, o app abre em silêncio (sem música),
  mas funciona igual.

## Compatibilidade

Todos os modelos da família 3DS (Old 3DS, Old 3DS XL, New 3DS,
New 3DS XL, 2DS e New 2DS XL), com CFW/Luma3DS. Sem recursos
exclusivos do New 3DS e sem efeito 3D obrigatório.

## Arte e som

Banner, ícone, música de fundo metal em loop e som do banner são
originais, desenhados/sintetizados por código (`tools/`). Há 3
opções de banner e ícone em `banner-opcoes/` e `icon-opcoes/`; a
opção 1 é a instalada no build atual.

## Como funciona

As Play Coins ficam no arquivo `gamecoin.dat` do extdata
compartilhado `0xf000000b` (formato documentado publicamente no
3dbrew): o total é um `u16` no offset `0x4`, com magic `0x4F00`.
O app lê, valida e escreve somente esse campo com o valor 300.

## Build

GitHub Actions compila `.3dsx` + `.smdh` + `.cia` e publica como
artefato do run. Localmente: devkitARM + libctru + citro2d/citro3d,
`make`, e bannertool/makerom pro `.cia` (ver
`.github/workflows/build.yml`).

By DarknessMetal7
