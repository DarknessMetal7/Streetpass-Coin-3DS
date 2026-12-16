# Streetpass Coin 3DS (ideia do Guigo, 2026-12-16)

Homebrew nosso igual ao "Gimme 300 coins": encher as Play Coins (moedas do StreetPass) até 300.
Ele escolheu deixar a criação pra depois da renovação do limite (sexta 18/12 ~13:00).

Quando criar:
- Exemplos de banner e ícone pra ele escolher (com imagens, opções)
- BGM metal com loop de hardware, som do banner/ícone metal
- Banner com "By DarknessMetal7" na fonte gótica, preto com contorno roxo
- pt-BR, todos os modelos de 3DS, sprites/sons embutidos

## Estado (2026-12-16 noite, adiantado a pedido dele)
Criado completo localmente: source/main.c (le moedas, A pede
confirmacao, escreve so o total=300 no gamecoin.dat do extdata
compartilhado 0xf000000b, flush + leitura de volta, erro vira
mensagem), BGM metal original em loop (romfs/bgm.wav mono 22050),
banner.wav stereo 44100 2,8s, 3 opcoes de banner/icone (opcao 1
instalada), RSF UniqueId 0xFF405 SystemMode 64MB + mapeamentos DSP
+ CategoryFileSystemTool, workflow com assercoes de formato de audio.
Pendente: criar repo DarknessMetal7/Streetpass-Coin-3DS e subir os
arquivos pelo navegador (connector GitHub escreve 403), workflow por
ultimo; depois verificar run SUCCESS + log de assets.
