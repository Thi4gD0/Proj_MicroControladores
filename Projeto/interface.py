import tkinter as tk
from datetime import datetime, timedelta
import threading
import numpy as np
from time import sleep

from fisica.corpos import cria_planeta, cria_foguete, cria_alvo
from fisica.simulacao import valida_parametros, passo_simulacao
from fisica.config import (GRAVIDADE_PLANETA, DELTA_T, PASSOS_POR_ENVIO,
                           PASSOS_POR_CICLO, TEMPO_MAXIMO_JOGO, MODO_TESTE)
from fisica.cnc import (inicia_conexao, posicao_para_cnc,
                        cria_mensagem, envia_posicao)
from execucao_da_cnc import executa_na_cnc
from teste_jogada import cria_registro, gera_gif, tempo_deslocamento

# SETAR PARAMETROS GLBOAIS
global state
state= False
global acabou
acabou = False
global ganhou
ganhou = False
global tempc
global cont
cont = 100
global qnt
qnt = "COMBUSTIVEL RESTANTE: XXXXXXXXXX"
global segurarcima
global seguraresq
global segurardir
segurarcima = False
seguraresq = False
segurardir = False
global ang
ang = 0

# SETAR PARAMETROS DA FISICA E DA CNC
global preparando
preparando = False
global cnc_pronta
cnc_pronta = False
global planeta
global foguete
global alvo
planeta = None
foguete = None
alvo = None
global comando
comando = {"acelerador": 0, "girar": 0}
global passo
passo = 0
global historico
historico = []
global conexao
conexao = None
global posicao_cnc
posicao_cnc = None
global parametros_partida
parametros_partida = None
global thread_gif
thread_gif = None

janela = tk.Tk()
janela.title("Interface Gráfica")
janela.geometry("900x300")

labelcomeco = tk.Label(
    janela,
    text="Começando o jogo",
    fg="black"
)

# confere os parametros, trava as barras e manda a cnc para a partida
# o jogo so comeca quando a cnc chegar (inicia_jogo)
def comecar():
  global planeta
  global foguete
  global alvo
  global preparando
  global cnc_pronta
  global acabou
  global ganhou
  global passo
  global historico
  global parametros_partida
  global segurarcima
  global seguraresq
  global segurardir
  if state == True or preparando == True:
    return
  planeta, foguete, alvo = le_parametros()
  erro = valida_parametros(foguete, planeta, alvo)
  if erro != None:
    labelerro.config(text="Parametro invalido: " + erro)
    return
  labelerro.config(text="")
  parametros_partida = {
    "posicao_planeta": list(planeta["posicao"]),
    "raio": planeta["raio"],
    "gravidade": GRAVIDADE_PLANETA * slider_gravidade.get() / 9.81,
    "inicio": list(foguete["posicao"]),
    "alvo": list(alvo["posicao"]),
  }
  acabou = False
  ganhou = False
  labelfim.place_forget()
  labelganhou.place_forget()
  segurarcima = False
  seguraresq = False
  segurardir = False
  passo = 0
  historico = []
  trava_parametros(True)
  labelstatus.config(text="Preparando a mesa...")
  preparando = True
  cnc_pronta = False
  threading.Thread(target=prepara_cnc, args=(foguete["posicao"].copy(),), daemon=True).start()

def inicia_jogo():
  global state
  global tempc
  global preparando
  preparando = False
  labelstatus.config(text="")
  tempc = datetime.now()
  print("Começando o jogo.")
  labelcomeco.place(x=130, y=130)
  state = True


def apertarcima(event):
  if state == True:
    global segurarcima
    segurarcima = True

def soltarcima(event):
  global segurarcima
  global state
  if state == True:
    segurarcima = False

def apertaresquerda(event):
  global seguraresq
  global state
  if state == True:
    seguraresq = True

def soltaresquerda(event):
  global seguraresq
  global state
  if state == True:
    seguraresq = False

def apertardireita(event):
  global segurardir
  global state
  if state == True:
    segurardir = True

def soltardireita(event):
  global segurardir
  global state
  if state == True:
    segurardir = False

def checagem():
  global segurarcima
  global seguraresq
  global segurardir
  global state
  global tempc
  global comando
  if preparando == True and cnc_pronta == True:
    inicia_jogo()
  if state == True:
    tempag = datetime.now()
    inter = tempag-tempc
    segs = (inter.total_seconds())
    if (segs>=3):
        labelcomeco.place_forget()
    comando = {"acelerador": 0, "girar": 0}
    if segurarcima == True and state == True:
      atualizar_comb()
    elif seguraresq == True and state == True:
      angesq()
    elif segurardir == True and state == True:
      angdir()
    roda_fisica()
  janela.after(100,checagem)

checagem()

# esquerda gira o foguete no sentido anti-horario
def angesq():
  global comando
  comando["girar"] = 1


# direita gira o foguete no sentido horario
def angdir():
  global comando
  comando["girar"] = -1

hello = tk.StringVar()
comb = tk.Label(janela, textvariable=hello)
comb.place(x=0,y=0)
hello.set(qnt)

# cima liga o motor: a fisica gasta o combustivel
def atualizar_comb():
  global comando
  comando["acelerador"] = 1

# mostra o combustivel que veio da fisica (em %)
def mostra_comb(combustivel):
  global cont
  global qnt
  cont = int(np.ceil(combustivel))
  if (cont >0):
    qnt = "COMBUSTIVEL RESTANTE: " + "X"*(int(np.ceil(cont/10)))
    hello.set(qnt)
  else:
    qnt ="ACABOU O COMBUSTIVEL"
    hello.set(qnt)

labelfim = tk.Label(
    janela,
    text="FIM DE JOGO",
    fg="black"
)

labelganhou = tk.Label(
    janela,
    text="VOCÊ GANHOU",
    fg="black"
)

def fim():
  global acabou
  global ganhou
  if(acabou == True and ganhou == False):
    labelfim.place(x=130, y=100)
  elif(acabou == True and ganhou == True):
    labelganhou.place(x=130,y=100)
  janela.after(100,fim)

fim()

botao1 = tk.Button(janela, text="COMEÇAR", command=comecar)
botao1.place(x=250, y=250)

botao2 = tk.Button(janela, text="CIMA")
botao2.place(x=500, y=150)
botao2.bind('<ButtonPress-1>',apertarcima)
botao2.bind('<ButtonRelease-1>',soltarcima)

botao4 = tk.Button(janela, text="ESQUERDA")
botao4.place(x=400, y=200)
botao4.bind('<ButtonPress-1>',apertaresquerda)
botao4.bind('<ButtonRelease-1>',soltaresquerda)

botao5 = tk.Button(janela, text="DIREITA")
botao5.place(x=550, y=200)
botao5.bind('<ButtonPress-1>',apertardireita)
botao5.bind('<ButtonRelease-1>',soltardireita)

labelparametro = tk.Label(
    janela,
    text="PARAMETRO",
    fg="black"
)

labelparametro.place(x=250, y=150)

slider = tk.Scale(janela, from_=0, to=100, orient=tk.HORIZONTAL)
slider.place(x=250, y=170)


# BARRAS DE PARAMETROS (so mudam antes de comecar o jogo)
def cria_slider(texto, de, ate, inicial, resolucao, x, y):
  barra = tk.Scale(janela, label=texto, from_=de, to=ate, resolution=resolucao,
                   orient=tk.HORIZONTAL, length=115)
  barra.set(inicial)
  barra.place(x=x, y=y)
  return barra

slider_gravidade = cria_slider("Gravidade m/s2", 0.5, 25.0, 9.8, 0.1, 650, 0)
slider_raio = cria_slider("Raio mm", 10, 60, 30, 1, 650, 62)
slider_planeta_x = cria_slider("Planeta x", -150, 150, 0, 10, 650, 124)
slider_planeta_y = cria_slider("Planeta y", -300, 300, 0, 10, 650, 186)
slider_alvo_x = cria_slider("Alvo x", -180, 180, -150, 10, 775, 0)
slider_alvo_y = cria_slider("Alvo y", -380, 380, 300, 10, 775, 62)
slider_foguete_x = cria_slider("Foguete x", -180, 180, 150, 10, 775, 124)
slider_foguete_y = cria_slider("Foguete y", -380, 380, -350, 10, 775, 186)

sliders_parametros = [slider_gravidade, slider_raio, slider_planeta_x, slider_planeta_y,
                      slider_alvo_x, slider_alvo_y, slider_foguete_x, slider_foguete_y]

labelerro = tk.Label(janela, text="", fg="red")
labelerro.place(x=0, y=25)

labelstatus = tk.Label(janela, text="", fg="blue")
labelstatus.place(x=0, y=50)

# le as barras e cria o planeta, o foguete (parado) e o alvo
# a gravidade da barra e em m/s2 e vira mm/s2 na escala do projeto
def le_parametros():
  gravidade = GRAVIDADE_PLANETA * slider_gravidade.get() / 9.81
  novo_planeta = cria_planeta([slider_planeta_x.get(), slider_planeta_y.get()], slider_raio.get(), gravidade)
  novo_foguete = cria_foguete([slider_foguete_x.get(), slider_foguete_y.get()], [0.0, 0.0])
  novo_alvo = cria_alvo([slider_alvo_x.get(), slider_alvo_y.get()])
  return novo_planeta, novo_foguete, novo_alvo

# trava as barras de parametros durante o jogo
def trava_parametros(travar):
  if travar == True:
    for barra in sliders_parametros:
      barra.config(state=tk.DISABLED)
  else:
    for barra in sliders_parametros:
      barra.config(state=tk.NORMAL)


# FISICA: roda a cada 100 ms com o comando dos botoes
# calcula PASSOS_POR_CICLO passos e manda a posicao para a cnc
def roda_fisica():
  global passo
  global posicao_cnc
  global ang
  botoes = []
  if comando["acelerador"] == 1:
    botoes.append("CIMA")
  if comando["girar"] == 1:
    botoes.append("ESQUERDA")
  elif comando["girar"] == -1:
    botoes.append("DIREITA")

  for i in range(PASSOS_POR_CICLO):
    estado = passo_simulacao(foguete, planeta, alvo, comando)
    historico.append(cria_registro(passo, estado, botoes))
    passo = passo + 1
    if passo % PASSOS_POR_ENVIO == 0:
      coordenadas_cnc = posicao_para_cnc(estado["posicao"])
      if coordenadas_cnc is not None:
        envia_posicao(conexao, cria_mensagem(coordenadas_cnc), espera=0)
        posicao_cnc = coordenadas_cnc
    if estado["evento"] in ("colisao", "fora_da_caixa", "alvo_atingido", "sem_combustivel"):
      termina(estado, estado["evento"])
      return

  if passo * DELTA_T >= TEMPO_MAXIMO_JOGO:
    termina(estado, "tempo_esgotado")
    return

  mostra_comb(estado["combustivel"])
  ang = int(np.degrees(estado["angulo"]) % 360)

# fim do jogo: mostra o motivo, manda o ultimo ponto para a cnc,
# libera as barras e gera o gif da jogada
def termina(estado, evento):
  global state
  global acabou
  global ganhou
  global posicao_cnc
  global thread_gif
  state = False
  acabou = True
  if evento == "alvo_atingido":
    ganhou = True
  motivos = {
    "colisao": "FIM DE JOGO: BATEU NO PLANETA",
    "fora_da_caixa": "FIM DE JOGO: SAIU DA MESA",
    "sem_combustivel": "FIM DE JOGO: ACABOU O COMBUSTIVEL",
    "tempo_esgotado": "FIM DE JOGO: TEMPO ESGOTADO",
  }
  if evento in motivos:
    labelfim.config(text=motivos[evento])
    print(motivos[evento])
  else:
    print("VOCÊ GANHOU")
  mostra_comb(estado["combustivel"])

  coordenadas_cnc = posicao_para_cnc(estado["posicao"])
  if coordenadas_cnc is not None:
    envia_posicao(conexao, cria_mensagem(coordenadas_cnc), espera=0)
    posicao_cnc = coordenadas_cnc

  trava_parametros(False)
  labelstatus.config(text="Gerando o GIF da jogada...")
  thread_gif = threading.Thread(target=salva_gif, args=(parametros_partida, list(historico)))
  thread_gif.start()
  janela.after(500, verifica_gif)

# avisa na janela quando o gif termina de ser gerado
def verifica_gif():
  if thread_gif.is_alive():
    janela.after(500, verifica_gif)
  else:
    labelstatus.config(text="GIF salvo na pasta gif matplot")


# CNC: roda em segundo plano para a janela nao travar
# abre a conexao (a cnc faz o homing sozinha) e leva a cnc ate a partida
def prepara_cnc(inicio):
  global conexao
  global posicao_cnc
  global cnc_pronta
  if conexao == None:
    conexao = inicia_conexao()
  if posicao_cnc is None:
    posicao_cnc = [0.0, 0.0]
  inicio_cnc = posicao_para_cnc(inicio)
  envia_posicao(conexao, cria_mensagem(inicio_cnc), espera=0)
  if MODO_TESTE == False:
    sleep(tempo_deslocamento(posicao_cnc, inicio_cnc))
  posicao_cnc = inicio_cnc
  cnc_pronta = True

# gera o gif da jogada na pasta gif matplot
def salva_gif(parametros, historico_partida):
  missao = {
    "nome": "Jogada de " + datetime.now().strftime("%d/%m %H:%M"),
    "arquivo": datetime.now().strftime("jogada_%Y%m%d_%H%M%S"),
    "cor": "tab:blue",
    "posicao_planeta": parametros["posicao_planeta"],
    "raio": parametros["raio"],
    "gravidade": parametros["gravidade"],
    "inicio": parametros["inicio"],
    "velocidade": [0.0, 0.0],
    "alvo": parametros["alvo"],
    "nome_alvo": "alvo",
  }
  caminho = gera_gif(missao, historico_partida, "gif matplot")
  print("GIF salvo:", caminho)


janela.mainloop()
