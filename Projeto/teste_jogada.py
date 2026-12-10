import os
import numpy as np
import matplotlib as matpl
matpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from time import sleep
from multiprocessing import Process

from fisica.corpos import cria_planeta, cria_foguete, cria_alvo
from fisica.simulacao import valida_parametros, passo_simulacao
from fisica.config import (PASSOS_POR_ENVIO, PASSOS_POR_QUADROS,
                           VELOCIDADE_CNC, MODO_TESTE)
from fisica.cnc import (inicia_conexao, posicao_para_cnc, angulo_para_cnc,
                        cria_mensagem, envia_posicao, finaliza_conexao)


# --MISSOES QUE USAM A MESA INTEIRA (800 x 400 mm)-- #
# com a mesa deitada, x e y de cada missao foram trocados (como um espelho)
# por isso o foguete comeca apontando para cima e ESQUERDA e DIREITA trocaram de lugar
# assim a cnc faz exatamente o mesmo caminho de antes
# a gravidade de cada planeta e proporcional a real (Terra = 438,67 mm/s2 na escala do projeto)
#   Terra g = 9,81 m/s2    Lua g = 1,62 m/s2    Jupiter g = 24,79 m/s2
#
# as trajetorias saem de um canto da mesa e vao ate o canto oposto,
# passando perto do planeta (estilingue gravitacional, como fez a sonda Voyager)
#
# o roteiro e a ordem dos botoes que o jogador aperta: (inicio, fim, botao)
# com os mesmos botoes da interface: CIMA, ESQUERDA e DIREITA

MISSOES = [
    {
        "nome": "Jupiter - estilingue ate o canto da direita",
        "arquivo": "jupiter_estilingue",
        "cor": "tab:orange",
        "posicao_planeta": [0.0 , 0.0],
        "raio": 20.0,
        "gravidade": 438.67 * 24.79 / 9.81,
        "inicio": [-380.0 , 170.0],
        "velocidade": [60.0 , 10.0],
        "alvo": [372.0 , -165.0],
        "nome_alvo": "estacao espacial",
        "roteiro": [(4.0, 4.76, "ESQUERDA"), (6.0, 6.5, "CIMA")],
    },
    {
        "nome": "Terra - estilingue para o outro lado",
        "arquivo": "terra_estilingue",
        "cor": "tab:blue",
        "posicao_planeta": [0.0 , 0.0],
        "raio": 30.0,
        "gravidade": 438.67 * 9.81 / 9.81,
        "inicio": [-380.0 , -170.0],
        "velocidade": [55.0 , -10.0],
        "alvo": [370.0 , 176.0],
        "nome_alvo": "estacao espacial",
        "roteiro": [(4.0, 5.25, "ESQUERDA"), (6.5, 7.0, "CIMA")],
    },
    {
        "nome": "Terra - volta larga ao redor do planeta",
        "arquivo": "terra_volta_larga",
        "cor": "tab:blue",
        "posicao_planeta": [0.0 , 0.0],
        "raio": 30.0,
        "gravidade": 438.67 * 9.81 / 9.81,
        "inicio": [-185.0 , 0.0],
        "velocidade": [0.0 , 46.2],
        "alvo": [0.0 , -185.0],
        "nome_alvo": "satelite",
        "roteiro": [(2.0, 4.0, "DIREITA")],
    },
    {
        "nome": "Lua - erro: foi direto sem desviar",
        "arquivo": "lua_erro_sem_desviar",
        "cor": "tab:gray",
        "posicao_planeta": [220.0 , 0.0],
        "raio": 30.0,
        "gravidade": 438.67 * 1.62 / 9.81,
        "inicio": [-380.0 , 160.0],
        "velocidade": [44.6 , -11.9],
        "alvo": [-300.0 , -150.0],
        "nome_alvo": "base",
        "roteiro": [],
    },
    {
        "nome": "Terra - erro: freou demais no estilingue",
        "arquivo": "terra_erro_freou_demais",
        "cor": "tab:blue",
        "posicao_planeta": [0.0 , 0.0],
        "raio": 30.0,
        "gravidade": 438.67 * 9.81 / 9.81,
        "inicio": [-380.0 , -170.0],
        "velocidade": [55.0 , -10.0],
        "alvo": [370.0 , 176.0],
        "nome_alvo": "estacao espacial",
        "roteiro": [(4.0, 5.25, "ESQUERDA"), (6.5, 9.0, "CIMA")],
    },
]


# funcao que faz o papel da interface: olha quais botoes o jogador
# esta segurando no tempo t e devolve o acelerador e o giro para a fisica
# CIMA liga o motor, ESQUERDA gira para a esquerda (-1) e DIREITA para a direita (1)

def botoes_do_jogador(roteiro, t):
    acelerador = 0
    giro = 0
    botoes = []
    for inicio, fim, botao in roteiro:
        if inicio <= t < fim:
            botoes.append(botao)
            if botao == "CIMA":
                acelerador = 1
            elif botao == "ESQUERDA":
                giro = -1
            elif botao == "DIREITA":
                giro = 1
    return acelerador, giro, botoes


# funcao que cria o planeta, o foguete e o alvo de uma missao

def cria_missao(missao):
    planeta = cria_planeta(missao["posicao_planeta"], missao["raio"], missao["gravidade"])
    foguete = cria_foguete(missao["inicio"], missao["velocidade"])
    # comeca apontando para cima, por causa da troca de x e y da mesa deitada
    foguete["angulo"] = np.pi / 2
    alvo = cria_alvo(missao["alvo"])
    return planeta, foguete, alvo


# funcao que guarda as informacoes de um passo da simulacao para o gif

def cria_registro(i, estado, botoes):
    return {
        "tempo": (i + 1) * 0.01,
        "posicao": estado["posicao"].copy(),
        "velocidade": np.linalg.norm(estado["velocidade"]),
        "angulo": estado["angulo"],
        "combustivel": estado["combustivel"],
        "botoes": botoes,
        "evento": estado["evento"],
    }


# funcao que roda a mesma missao so na fisica, sem a cnc
# como o roteiro do jogador e sempre o mesmo, a trajetoria sai igual a da cnc

def simula_missao(missao):
    planeta, foguete, alvo = cria_missao(missao)
    historico = []
    for i in range(6000):
        acelerador, giro, botoes = botoes_do_jogador(missao["roteiro"], i * 0.01)
        estado = passo_simulacao(foguete, planeta, alvo, acelerador, giro)
        historico.append(cria_registro(i, estado, botoes))
        if estado["evento"] in ("colisao", "fora_da_caixa", "alvo_atingido"):
            break
    return historico


# funcao que calcula quanto tempo a cnc leva para ir de um ponto ao outro
# usando a VELOCIDADE_CNC medida, com meio segundo de folga

def tempo_deslocamento(origem, destino):
    distancia = np.linalg.norm(np.array(destino) - np.array(origem))
    return distancia / VELOCIDADE_CNC + 0.5


# funcao que joga uma missao: a cada passo le os botoes do jogador,
# calcula a fisica e, a cada PASSOS_POR_ENVIO passos, envia a posicao para a cnc
# recebe onde a cnc parou na missao anterior (None se nao souber)
# devolve o evento final, o historico de cada passo e onde a cnc parou

def joga_missao(missao, conexao, posicao_anterior):
    planeta, foguete, alvo = cria_missao(missao)
    erro = valida_parametros(foguete, planeta, alvo)
    if erro is not None:
        print("Parametro Invalido:", erro)
        return erro, [], posicao_anterior

    if posicao_anterior is None:
        posicao_anterior = [0.0 , 0.0]

    historico = []
    ultima_cnc = np.array([0.0 , 0.0])
    primeiro_ponto = True

    for i in range(6000):
        t = i * 0.01
        acelerador, giro, botoes = botoes_do_jogador(missao["roteiro"], t)
        estado = passo_simulacao(foguete, planeta, alvo, acelerador, giro)

        historico.append(cria_registro(i, estado, botoes))

        if (i + 1) % PASSOS_POR_ENVIO == 0:
            coordenadas_cnc = posicao_para_cnc(estado["posicao"])
            if coordenadas_cnc is None:
                break
            envia_posicao(conexao , cria_mensagem(coordenadas_cnc, angulo_para_cnc(estado["angulo"])))
            if primeiro_ponto and not MODO_TESTE:
                sleep(tempo_deslocamento(posicao_anterior, coordenadas_cnc))
            primeiro_ponto = False
            ultima_cnc = coordenadas_cnc

        if estado["evento"] in ("colisao", "fora_da_caixa", "alvo_atingido"):
            break

    coordenadas_cnc = posicao_para_cnc(estado["posicao"])
    if coordenadas_cnc is not None:
        envia_posicao(conexao , cria_mensagem(coordenadas_cnc, angulo_para_cnc(estado["angulo"])))
        if not MODO_TESTE:
            sleep(tempo_deslocamento(ultima_cnc, coordenadas_cnc))
        ultima_cnc = coordenadas_cnc
    return estado["evento"], historico, ultima_cnc


# funcao que desenha a jogada inteira em um gif com o matplotlib
# um quadro a cada PASSOS_POR_QUADROS passos (0,1 s), em tempo real

def gera_gif(missao, historico, pasta):
    planeta, foguete, alvo = cria_missao(missao)
    fig, ax = plt.subplots(figsize=(8.4, 5.2))
    fig.subplots_adjust(left=0.08, right=0.97, top=0.78, bottom=0.06)

    metade_x = 400.0
    metade_y = 200.0
    ax.set_xlim(-metade_x, metade_x)
    ax.set_ylim(-metade_y, metade_y)
    ax.set_aspect("equal")
    ax.set_facecolor("#0b1020")
    ax.set_xticks(np.arange(-400, 401, 100))
    ax.set_yticks(np.arange(-200, 201, 100))
    ax.grid(color="#2a3350", linewidth=0.5)
    ax.tick_params(labelsize=7)

    ax.add_patch(plt.Circle(planeta["posicao"], planeta["raio"], color=missao["cor"]))
    ax.add_patch(plt.Circle(alvo["posicao"], alvo["tolerancia"], color="lightgreen", fill=False))
    ax.text(alvo["posicao"][0], alvo["posicao"][1] - 34, missao["nome_alvo"],
            color="lightgreen", fontsize=7, ha="center")
    ax.plot([missao["inicio"][0]], [missao["inicio"][1]], "s", color="white", markersize=5)
    ax.text(missao["inicio"][0], missao["inicio"][1] + 14, "partida",
            color="white", fontsize=7, ha="center", alpha=0.8)

    linha_rastro, = ax.plot([], [], "-", color="#ff6b6b", linewidth=1)
    ponto_foguete, = ax.plot([], [], "o", color="white", markersize=4)
    bico, = ax.plot([], [], "-", color="white", linewidth=2)
    chama, = ax.plot([], [], "-", color="orange", linewidth=3)

    fig.text(0.5, 0.965, missao["nome"], ha="center", fontsize=9, weight="bold")
    texto_info = fig.text(0.04, 0.905, "", fontsize=8, family="monospace", va="center")
    texto_botoes = fig.text(0.04, 0.855, "", fontsize=8, family="monospace", va="center")
    texto_evento = fig.text(0.04, 0.82, "", fontsize=8, family="monospace", va="center")

    quadros = list(range(PASSOS_POR_QUADROS - 1, len(historico), PASSOS_POR_QUADROS))
    if quadros[-1] != len(historico) - 1:
        quadros.append(len(historico) - 1)
    quadros = quadros + [len(historico) - 1] * 15

    def atualiza(indice):
        passo = historico[indice]
        x = [h["posicao"][0] for h in historico[:indice + 1]]
        y = [h["posicao"][1] for h in historico[:indice + 1]]
        linha_rastro.set_data(x, y)

        px = passo["posicao"][0]
        py = passo["posicao"][1]
        direcao = np.array([np.cos(passo["angulo"]) , np.sin(passo["angulo"])])
        ponto_foguete.set_data([px], [py])
        bico.set_data([px, px + 14 * direcao[0]], [py, py + 14 * direcao[1]])
        if "CIMA" in passo["botoes"]:
            chama.set_data([px, px - 16 * direcao[0]], [py, py - 16 * direcao[1]])
        else:
            chama.set_data([], [])

        barra = "#" * int(round(passo["combustivel"] / 10))
        texto_info.set_text("t = %5.1f s   v = %5.1f mm/s\ncombustivel [%-10s] %5.1f%%"
                            % (passo["tempo"], passo["velocidade"], barra, passo["combustivel"]))
        apertados = ""
        for botao in ["ESQUERDA", "CIMA", "DIREITA"]:
            if botao in passo["botoes"]:
                apertados = apertados + "[" + botao + "] "
            else:
                apertados = apertados + " " + botao.lower() + "  "
        texto_botoes.set_text("botoes: " + apertados)
        texto_evento.set_text("evento: " + passo["evento"])
        return linha_rastro, ponto_foguete, bico, chama

    animacao = FuncAnimation(fig, atualiza, frames=quadros, interval=100)
    caminho = os.path.join(pasta, missao["arquivo"] + ".gif")
    animacao.save(caminho, writer="pillow", fps=10)
    plt.close(fig)
    return caminho


# funcao que roda em um processo separado: simula a missao e gera o gif
# enquanto a cnc faz os movimentos da mesma missao

def gera_gif_da_missao(missao, pasta):
    historico = simula_missao(missao)
    caminho = gera_gif(missao, historico, pasta)
    print("gif pronto:", os.path.abspath(caminho))


if __name__ == "__main__":
    pasta = "gif matplot"
    os.makedirs(pasta, exist_ok=True)
    conexao = inicia_conexao()
    posicao_cnc = None
    processos = []

    for missao in MISSOES:
        print("===", missao["nome"], "===")
        print("planeta na cnc:", posicao_para_cnc(missao["posicao_planeta"]))
        print("alvo na cnc:", posicao_para_cnc(missao["alvo"]))
        if not MODO_TESTE:
            input("Marque o planeta e o alvo na mesa e aperte Enter")

        gif = Process(target=gera_gif_da_missao, args=(missao, pasta))
        gif.start()
        processos.append(gif)

        evento, historico, posicao_cnc = joga_missao(missao, conexao, posicao_cnc)
        print("resultado:", evento)

        if len(historico) > 0:
            ultimo = historico[-1]
            velocidade_max = max(h["velocidade"] for h in historico)
            x = [h["posicao"][0] for h in historico]
            y = [h["posicao"][1] for h in historico]
            print("tempo %.1f s  combustivel %.1f%%  velocidade maxima %.1f mm/s"
                  % (ultimo["tempo"], ultimo["combustivel"], velocidade_max))
            print("area usada: x de %.0f a %.0f mm, y de %.0f a %.0f mm"
                  % (min(x), max(x), min(y), max(y)))

    finaliza_conexao(conexao)

    print("=== esperando os gifs terminarem ===")
    for gif in processos:
        gif.join()
    print("todos os gifs prontos em:", os.path.abspath(pasta))