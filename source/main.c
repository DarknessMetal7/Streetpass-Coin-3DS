/* Streetpass Coin 3DS — por DarknessMetal7.
 *
 * Enche as Play Coins (moedas do StreetPass) ate o maximo que o
 * sistema aceita: 300. Mostra quantas moedas o console tem agora,
 * pede confirmacao e so entao escreve.
 *
 * Como funciona (formato documentado publicamente no 3dbrew):
 * as Play Coins ficam no arquivo gamecoin.dat do extdata
 * compartilhado 0xf000000b (NAND). O total e um u16 no offset 0x4,
 * com magic 0x4F00 no offset 0x0. Este app le o arquivo, confere
 * magic e tamanho, e escreve SOMENTE esse campo com o valor 300
 * (nunca acima do limite do sistema), com flush e leitura de
 * volta pra confirmar. Nenhum outro dado e tocado.
 *
 * Seguranca: qualquer falha (arquivo ausente, magic errado,
 * servico recusando) vira mensagem na tela — nunca crash e nunca
 * escrita parcial. Sem dspfirm.cdc o app abre em silencio.
 *
 * Botoes: A = encher ate 300 (pede confirmacao; A confirma,
 * B cancela) | X = reler as moedas | B = sair.
 * Toque: botoes na tela de baixo.
 * Texto sem acentos: a fonte padrao do 3DS pode nao renderizar.
 */
#include <3ds.h>
#include <citro2d.h>
#include <stdio.h>
#include <string.h>
#include "bgm.h" /* musica metal em loop via NDSP (source/bgm.c) */

#define MOEDAS_MAX 300
#define EXTDATA_ID 0xf000000bu
#define GAMECOIN_MAGIC 0x4F00u
#define GAMECOIN_MIN_SIZE 0x14u

/* Paleta preto+roxo (Umbreon) + dourado da moeda + verde StreetPass. */
#define COL_BG     C2D_Color32(7, 5, 18, 255)
#define COL_PANEL  C2D_Color32(18, 13, 38, 242)
#define COL_PANEL2 C2D_Color32(27, 18, 54, 242)
#define COL_LINE   C2D_Color32(91, 55, 160, 255)
#define COL_PURPLE C2D_Color32(147, 82, 255, 255)
#define COL_VIOLET C2D_Color32(196, 132, 255, 255)
#define COL_WHITE  C2D_Color32(248, 246, 255, 255)
#define COL_GRAY   C2D_Color32(190, 181, 220, 255)
#define COL_GOLD   C2D_Color32(255, 196, 48, 255)
#define COL_GOLD2  C2D_Color32(214, 144, 16, 255)
#define COL_GREEN  C2D_Color32(82, 230, 142, 255)
#define COL_RED    C2D_Color32(255, 82, 82, 255)
#define COL_DARK   C2D_Color32(8, 6, 18, 255)
#define COL_HEADER C2D_Color32(13, 8, 31, 245)

static C3D_RenderTarget *topTarget = NULL;
static C3D_RenderTarget *botTarget = NULL;
static C2D_TextBuf textBuf = NULL;

typedef enum {
    ESTADO_PRONTO,     /* mostrando moedas, aguardando A/B */
    ESTADO_CONFIRMAR,  /* "tem certeza?" A confirma, B cancela */
    ESTADO_SUCESSO,    /* encheu ate 300 */
    ESTADO_ERRO        /* falha de leitura/escrita */
} Estado;

static Estado estado = ESTADO_PRONTO;
static int moedas = -1;          /* -1 = ainda nao lido */
static Result ultimoErro = 0;
static char msgErro[96] = "";

/* ---------- Play Coins: leitura e escrita ---------- */

/* Abre o gamecoin.dat do extdata compartilhado. */
static Result abrirGamecoin(Handle *outFile, FS_Archive *outArchive,
                            u32 openFlags) {
    u32 archivePath[3] = {MEDIATYPE_NAND, EXTDATA_ID, 0};
    FS_Path ap = {PATH_BINARY, sizeof(archivePath), archivePath};
    Result res = FSUSER_OpenArchive(outArchive, ARCHIVE_SHARED_EXTDATA, ap);
    if (R_FAILED(res)) return res;
    res = FSUSER_OpenFile(outFile, *outArchive,
                          fsMakePath(PATH_ASCII, "/gamecoin.dat"),
                          openFlags, 0);
    if (R_FAILED(res)) FSUSER_CloseArchive(*outArchive);
    return res;
}

/* Le e valida o cabecalho; devolve o total de moedas em *out. */
static Result lerCabecalho(Handle file, u16 *out) {
    u8 cab[GAMECOIN_MIN_SIZE];
    u32 lidos = 0;
    u64 tamanho = 0;
    Result res = FSFILE_GetSize(file, &tamanho);
    if (R_FAILED(res)) return res;
    if (tamanho < GAMECOIN_MIN_SIZE) return (Result)0xD900458Bu;
    res = FSFILE_Read(file, &lidos, 0, cab, sizeof(cab));
    if (R_FAILED(res)) return res;
    if (lidos != sizeof(cab)) return (Result)0xD900458Bu;
    u32 magic = (u32)cab[0] | ((u32)cab[1] << 8) |
                ((u32)cab[2] << 16) | ((u32)cab[3] << 24);
    if (magic != GAMECOIN_MAGIC) return (Result)0xD900458Bu;
    *out = (u16)(cab[4] | (cab[5] << 8));
    return 0;
}

static Result lerMoedas(int *out) {
    Handle file = 0;
    FS_Archive archive = 0;
    u16 valor = 0;
    Result res = abrirGamecoin(&file, &archive, FS_OPEN_READ);
    if (R_FAILED(res)) return res;
    res = lerCabecalho(file, &valor);
    FSFILE_Close(file);
    FSUSER_CloseArchive(archive);
    if (R_SUCCEEDED(res)) *out = valor;
    return res;
}

/* Escreve 300 no campo do total — e so nele — com flush e
 * leitura de volta. Se qualquer passo falhar, nada mais e feito. */
static Result encherMoedas(void) {
    Handle file = 0;
    FS_Archive archive = 0;
    u16 atual = 0, conferido = 0;
    u16 alvo = MOEDAS_MAX;
    u32 escritos = 0;
    Result res = abrirGamecoin(&file, &archive,
                               FS_OPEN_READ | FS_OPEN_WRITE);
    if (R_FAILED(res)) return res;

    res = lerCabecalho(file, &atual);
    if (R_SUCCEEDED(res) && atual < MOEDAS_MAX) {
        res = FSFILE_Write(file, &escritos, 4, &alvo, sizeof(alvo),
                           FS_WRITE_FLUSH);
        if (R_SUCCEEDED(res) && escritos != sizeof(alvo))
            res = (Result)0xD900458Bu;
        if (R_SUCCEEDED(res)) {
            res = lerCabecalho(file, &conferido);
            if (R_SUCCEEDED(res) && conferido != MOEDAS_MAX)
                res = (Result)0xD900458Bu;
        }
    }
    FSFILE_Close(file);
    FSUSER_CloseArchive(archive);
    return res;
}

static void atualizarMoedas(void) {
    int valor = -1;
    Result res = lerMoedas(&valor);
    if (R_SUCCEEDED(res)) {
        moedas = valor;
        if (estado == ESTADO_ERRO) estado = ESTADO_PRONTO;
    } else {
        ultimoErro = res;
        snprintf(msgErro, sizeof(msgErro),
                 "Nao consegui ler as moedas (erro %08lX).",
                 (unsigned long)res);
        estado = ESTADO_ERRO;
    }
}

/* ---------- desenho ---------- */

static float larguraTexto(const char *texto, float escala) {
    C2D_Text t;
    float w = 0.0f, h = 0.0f;
    if (textBuf == NULL) return (float)strlen(texto) * 15.0f * escala;
    C2D_TextBufClear(textBuf);
    C2D_TextParse(&t, textBuf, texto);
    C2D_TextOptimize(&t);
    C2D_TextGetDimensions(&t, escala, escala, &w, &h);
    return w;
}

static void texto(const char *s, float x, float y, float escala, u32 cor) {
    C2D_Text t;
    if (textBuf == NULL || s[0] == '\0') return;
    C2D_TextBufClear(textBuf);
    C2D_TextParse(&t, textBuf, s);
    C2D_TextOptimize(&t);
    C2D_DrawText(&t, C2D_WithColor, x, y, 0.75f, escala, escala, cor);
}

static void textoCentro(const char *s, float cx, float y, float escala,
                        u32 cor) {
    texto(s, cx - larguraTexto(s, escala) / 2.0f, y, escala, cor);
}

static void moldura(float x, float y, float w, float h, u32 cor) {
    C2D_DrawRectSolid(x, y, 0.68f, w, 1.5f, cor);
    C2D_DrawRectSolid(x, y + h - 1.5f, 0.68f, w, 1.5f, cor);
    C2D_DrawRectSolid(x, y, 0.68f, 1.5f, h, cor);
    C2D_DrawRectSolid(x + w - 1.5f, y, 0.68f, 1.5f, h, cor);
}

static void painel(float x, float y, float w, float h, u32 fill, u32 borda) {
    C2D_DrawRectSolid(x, y, 0.2f, w, h, fill);
    moldura(x, y, w, h, borda);
}

static void cabecalho(float largura, const char *titulo) {
    C2D_DrawRectSolid(0.0f, 0.0f, 0.15f, largura, 34.0f, COL_HEADER);
    C2D_DrawRectSolid(0.0f, 34.0f, 0.15f, largura, 2.0f, COL_PURPLE);
    textoCentro(titulo, largura / 2.0f, 6.0f, 0.62f, COL_WHITE);
}

static void rodape(float largura, const char *s, u32 cor) {
    C2D_DrawRectSolid(0.0f, 218.0f, 0.15f, largura, 22.0f, COL_HEADER);
    C2D_DrawRectSolid(0.0f, 218.0f, 0.15f, largura, 1.0f, COL_LINE);
    textoCentro(s, largura / 2.0f, 221.0f, 0.42f, cor);
}

/* Moeda dourada desenhada com circulos (arte nossa, sem asset). */
static void moeda(float cx, float cy, float r) {
    C2D_DrawCircleSolid(cx, cy, 0.30f, r + 4.0f, COL_PURPLE);
    C2D_DrawCircleSolid(cx, cy, 0.35f, r, COL_GOLD2);
    C2D_DrawCircleSolid(cx, cy, 0.40f, r - 5.0f, COL_GOLD);
    C2D_DrawCircleSolid(cx, cy, 0.45f, r - 13.0f, COL_GOLD2);
    C2D_DrawCircleSolid(cx, cy, 0.50f, r - 16.0f, COL_GOLD);
    textoCentro("300", cx, cy - 13.0f, 0.72f, COL_DARK);
}

static void desenharTopo(void) {
    char buf[64];
    C2D_TargetClear(topTarget, COL_BG);
    C2D_SceneBegin(topTarget);
    cabecalho(400.0f, "Streetpass Coin 3DS");

    moeda(200.0f, 108.0f, 46.0f);

    if (estado == ESTADO_SUCESSO) {
        textoCentro("Pronto! Moedas cheias!", 200.0f, 168.0f, 0.62f,
                    COL_GREEN);
        snprintf(buf, sizeof(buf), "Agora voce tem %d Play Coins.",
                 MOEDAS_MAX);
        textoCentro(buf, 200.0f, 194.0f, 0.48f, COL_WHITE);
    } else if (estado == ESTADO_ERRO) {
        textoCentro("Ops, algo nao deu certo.", 200.0f, 168.0f, 0.56f,
                    COL_RED);
        textoCentro(msgErro, 200.0f, 194.0f, 0.42f, COL_GRAY);
    } else if (moedas >= 0) {
        snprintf(buf, sizeof(buf), "Moedas atuais: %d de %d",
                 moedas, MOEDAS_MAX);
        textoCentro(buf, 200.0f, 170.0f, 0.60f, COL_WHITE);
        if (moedas >= MOEDAS_MAX)
            textoCentro("Ja esta no maximo!", 200.0f, 196.0f, 0.48f,
                        COL_GREEN);
        else
            textoCentro("Aperte A pra encher ate 300.", 200.0f, 196.0f,
                        0.48f, COL_GRAY);
    } else {
        textoCentro("Lendo suas moedas...", 200.0f, 178.0f, 0.52f,
                    COL_GRAY);
    }
    rodape(400.0f, "By DarknessMetal7", COL_VIOLET);
}

static void botao(float x, float y, float w, float h, const char *rotulo,
                  int destaque) {
    painel(x, y, w, h, destaque ? COL_PURPLE : COL_PANEL2,
           destaque ? COL_GREEN : COL_LINE);
    textoCentro(rotulo, x + w / 2.0f, y + h / 2.0f - 10.0f, 0.52f,
                COL_WHITE);
}

static void desenharBaixo(void) {
    C2D_TargetClear(botTarget, COL_BG);
    C2D_SceneBegin(botTarget);
    cabecalho(320.0f, "Play Coins do StreetPass");

    if (estado == ESTADO_CONFIRMAR) {
        painel(20.0f, 52.0f, 280.0f, 76.0f, COL_PANEL, COL_GOLD);
        textoCentro("Encher as moedas ate 300?", 160.0f, 62.0f, 0.54f,
                    COL_WHITE);
        textoCentro("So o total de moedas muda.", 160.0f, 92.0f, 0.44f,
                    COL_GRAY);
        botao(20.0f, 142.0f, 134.0f, 48.0f, "A: SIM", 1);
        botao(166.0f, 142.0f, 134.0f, 48.0f, "B: NAO", 0);
        rodape(320.0f, "A confirma  |  B cancela", COL_GRAY);
    } else if (estado == ESTADO_SUCESSO) {
        painel(20.0f, 52.0f, 280.0f, 76.0f, COL_PANEL, COL_GREEN);
        textoCentro("300 moedas no bolso!", 160.0f, 66.0f, 0.58f,
                    COL_GREEN);
        textoCentro("Gasta com sabedoria, amigao.", 160.0f, 96.0f, 0.44f,
                    COL_GRAY);
        botao(20.0f, 142.0f, 280.0f, 48.0f, "B: SAIR", 1);
        rodape(320.0f, "X reler  |  B sair", COL_GRAY);
    } else if (estado == ESTADO_ERRO) {
        painel(20.0f, 52.0f, 280.0f, 76.0f, COL_PANEL, COL_RED);
        textoCentro("Nada foi alterado.", 160.0f, 66.0f, 0.54f,
                    COL_WHITE);
        textoCentro("Tenta de novo com X.", 160.0f, 96.0f, 0.44f,
                    COL_GRAY);
        botao(20.0f, 142.0f, 134.0f, 48.0f, "X: RELER", 1);
        botao(166.0f, 142.0f, 134.0f, 48.0f, "B: SAIR", 0);
        rodape(320.0f, "X reler  |  B sair", COL_GRAY);
    } else {
        painel(20.0f, 52.0f, 280.0f, 64.0f, COL_PANEL, COL_LINE);
        textoCentro("Enche as Play Coins ate o", 160.0f, 60.0f, 0.46f,
                    COL_GRAY);
        textoCentro("maximo do sistema: 300.", 160.0f, 84.0f, 0.46f,
                    COL_GRAY);
        botao(20.0f, 130.0f, 280.0f, 52.0f, "A: ENCHER ATE 300", 1);
        botao(20.0f, 190.0f, 134.0f, 24.0f, "X: RELER", 0);
        botao(166.0f, 190.0f, 134.0f, 24.0f, "B: SAIR", 0);
        rodape(320.0f, "A encher  |  X reler  |  B sair", COL_GRAY);
    }
}

static void desenhar(void) {
    C3D_FrameBegin(C3D_FRAME_SYNCDRAW);
    desenharTopo();
    desenharBaixo();
    C3D_FrameEnd(0);
}

/* Toque nos botoes da tela de baixo: devolve tecla equivalente. */
static u32 toqueParaTecla(touchPosition tp) {
    if (estado == ESTADO_CONFIRMAR) {
        if (tp.py >= 142 && tp.py < 190) {
            if (tp.px >= 20 && tp.px < 154) return KEY_A;
            if (tp.px >= 166 && tp.px < 300) return KEY_B;
        }
    } else if (estado == ESTADO_PRONTO) {
        if (tp.py >= 130 && tp.py < 182 && tp.px >= 20 && tp.px < 300)
            return KEY_A;
        if (tp.py >= 190 && tp.py < 214) {
            if (tp.px >= 20 && tp.px < 154) return KEY_X;
            if (tp.px >= 166 && tp.px < 300) return KEY_B;
        }
    } else {
        if (tp.py >= 142 && tp.py < 190) {
            if (estado == ESTADO_ERRO && tp.px >= 20 && tp.px < 154)
                return KEY_X;
            if (tp.px >= 20 && tp.px < 300) return KEY_B;
        }
    }
    return 0;
}

int main(int argc, char *argv[]) {
    int sair = 0;
    (void)argc;
    (void)argv;

    gfxInitDefault();
    C3D_Init(C3D_DEFAULT_CMDBUF_SIZE);
    C2D_Init(C2D_DEFAULT_MAX_OBJECTS);
    C2D_Prepare();
    topTarget = C2D_CreateScreenTarget(GFX_TOP, GFX_LEFT);
    botTarget = C2D_CreateScreenTarget(GFX_BOTTOM, GFX_LEFT);
    textBuf = C2D_TextBufNew(4096);

    romfsInit(); /* romfs:/bgm.wav embutido */
    bgm_init();  /* metal em loop; sem DSP/arquivo = silencio */

    atualizarMoedas();
    desenhar();

    while (aptMainLoop() && !sair) {
        u32 kDown;
        hidScanInput();
        kDown = hidKeysDown();
        if (kDown & KEY_TOUCH) {
            touchPosition tp;
            hidTouchRead(&tp);
            kDown |= toqueParaTecla(tp);
        }

        if (estado == ESTADO_CONFIRMAR) {
            if (kDown & KEY_A) {
                Result res = encherMoedas();
                if (R_SUCCEEDED(res)) {
                    moedas = MOEDAS_MAX;
                    estado = ESTADO_SUCESSO;
                } else {
                    ultimoErro = res;
                    snprintf(msgErro, sizeof(msgErro),
                             "Nao consegui encher (erro %08lX).",
                             (unsigned long)res);
                    estado = ESTADO_ERRO;
                }
                desenhar();
            } else if (kDown & KEY_B) {
                estado = ESTADO_PRONTO;
                desenhar();
            }
        } else {
            if ((kDown & KEY_A) && estado == ESTADO_PRONTO &&
                moedas >= 0 && moedas < MOEDAS_MAX) {
                estado = ESTADO_CONFIRMAR;
                desenhar();
            } else if (kDown & KEY_X) {
                if (estado == ESTADO_SUCESSO) estado = ESTADO_PRONTO;
                atualizarMoedas();
                desenhar();
            } else if (kDown & KEY_B) {
                sair = 1;
            }
        }

        gspWaitForVBlank();
        /* Cede CPU pro NDSP: sem isso o laco sufoca a BGM. */
        svcSleepThread(2 * 1000 * 1000LL);
    }

    bgm_exit();
    romfsExit();
    C2D_TextBufDelete(textBuf);
    C2D_Fini();
    C3D_Fini();
    gfxExit();
    return 0;
}
