import tkinter as tk
from datetime import datetime, timedelta
import fisica.corpos as fc
import fisica.simulacao as fs
import numpy as np
import threading
from time import sleep
import fisica.cnc as cnc
from fisica.config import VELOCIDADE_CNC, PASSOS_POR_CICLO, CICLOS_POR_ENVIO

# SETAR PARAMETROS GLBOAIS
global state
state= False
global acabou
acabou = False
global ganhou
ganhou = False
global tempc
global qnt
qnt = "COMBUSTIVEL RESTANTE: XXXXXXXXXX"
global segurarcima
global seguraresq
global segurardir
segurarcima = False
seguraresq = False
segurardir = False
# valores iniciais, trocados pela monta_cenario com as escolhas das barras
global planetas
planetas = []
global foguete
foguete = fc.cria_foguete([-350.0, 0.0], [0.0, 0.0])
global ang
ang = 0.0
global alvo
alvo = fc.cria_alvo([350.0, 0.0])


janela = tk.Tk()
janela.title("Interface Gráfica")
janela.geometry("650x600")

labelcomeco = tk.Label(
    janela,
    text="Começando o jogo",
    fg="black"
)

def comecar():
  global state
  global tempc
  # so deixa comecar depois que a cnc terminou de conectar e fazer o homing
  if cnc_pronta == False:
    print("Espere a CNC terminar de conectar")
    return
  # monta o cenario escolhido nas barras
  monta_cenario()
  reinicia_jogo()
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
  global ganhou
  dif = alvo["posicao"]-foguete["posicao"]
  dif = np.array(dif)
  dist =np.linalg.norm(dif)
  if state == True:
    tempag = datetime.now()
    inter = tempag-tempc
    segs = (inter.total_seconds())
    if (segs>=3):
        labelcomeco.place_forget()
    if dist <=5:
      ganhou = True
      acabou = True
    if segurarcima == True and state == True:
      atualizar_comb()
    elif seguraresq == True and state == True:
      angesq()
    elif segurardir == True and state == True:
      angdir()
    roda_fisica()
  janela.after(100,checagem)

checagem()

def angesq():
  global ang
  ang -=1
  if (ang == -360):
    ang = 0.0
  print(ang)


def angdir():
  global ang
  ang +=1
  if (ang == 360):
    ang = 0.0
  print(ang)

# --FISICA DO JOGO (Thiago)-- #
# roda a cada 100 ms dentro do checagem(): le os botoes, calcula a fisica e desenha

global passo
passo = 0

# transforma os botoes apertados nos dois numeros que a fisica entende
# acelerador: 1 = CIMA apertado, 0 = solto
# giro: -1 = ESQUERDA, 1 = DIREITA, 0 = nenhum
def le_botoes():
  acelerador = 0
  giro = 0
  if segurarcima == True:
    acelerador = 1
  if seguraresq == True:
    giro = -1
  elif segurardir == True:
    giro = 1
  return acelerador, giro

# termina o jogo: avisa a interface do Gabriel, manda o ultimo ponto para a cnc e mostra a mensagem
def termina_jogo(estado):
  global state
  global acabou
  global ganhou
  state = False
  acabou = True
  envia_para_cnc(estado)
  mostra_mensagem_fim(estado["evento"])
  if estado["evento"] == "alvo_atingido":
    ganhou = True
  if estado["evento"] == "sem_combustivel":
    atualizar_comb()

def roda_fisica():
  global passo
  global espera_cnc

  # enquanto a cnc leva o foguete ate a partida, so mostra a contagem
  if espera_cnc > 0:
    espera_cnc = espera_cnc - 1
    mostra_contagem(espera_cnc)
    return

  acelerador, giro = le_botoes()

  # calcula PASSOS_POR_CICLO passos de 0,01 s (com 5, o jogo roda em camera lenta)
  for i in range(PASSOS_POR_CICLO):
    estado = fs.passo_simulacao(foguete, planetas, alvo, acelerador, giro)
    passo = passo + 1
    if estado["evento"] != "voando":
      break

  # a cada CICLOS_POR_ENVIO ciclos (0,5 s de verdade) manda a posicao e o angulo para a cnc
  passos_entre_envios = PASSOS_POR_CICLO * CICLOS_POR_ENVIO
  if passo % passos_entre_envios == 0:
    envia_para_cnc(estado)

  # cada passo vale 0,01 s de jogo
  tempo_de_jogo = passo * 0.01
  desenha_foguete(estado, acelerador)
  desenha_placar(estado["combustivel"], tempo_de_jogo)

  if estado["evento"] != "voando":
    termina_jogo(estado)

hello = tk.StringVar()
comb = tk.Label(janela, textvariable=hello)
comb.place(x=0,y=0)
hello.set(qnt)

def atualizar_comb():
  global qnt
  global state
  global acabou
  global foguete
  if foguete["combustivel"] <0:
    foguete["combustivel"]=0
  if (foguete["combustivel"] >0 and foguete["combustivel"]%10==0 and foguete["combustivel"]<100):
    qnt = "COMBUSTIVEL RESTANTE: " + "X"*(int(foguete["combustivel"]/10))
    hello.set(qnt)
  elif(foguete["combustivel"]==0): 
    qnt ="ACABOU O COMBUSTIVEL"
    hello.set(qnt)
    acabou = True
    print("FIM DE JOGO")

labelfim = tk.Label(
    janela,
    text="FIM DE JOGO",
    fg="black"
)

labelganhou = tk.Label(
    janela,
    text="VOCÊ GANHOU!",
    fg="black"
)

def fim():
  global acabou
  global ganhou
  if(acabou == True and ganhou == False):
    labelfim.place(relx=0.5, y=110, anchor="center")
  elif(acabou == True and ganhou == True):
    labelganhou.place(relx=0.5, y=110, anchor="center")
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




# --PARAMETROS DA SIMULACAO (Thiago)-- #
# barras com opcoes fixas para o jogador montar o cenario antes de apertar COMECAR
# a gravidade de cada planeta e proporcional a real, com a Terra valendo 300 mm/s2 na escala do projeto

# (nome, gravidade real em m/s2, cor na tela)
OPCOES_PLANETA = [
  ("Lua", 1.62, "gray70"),
  ("Marte", 3.71, "orangered"),
  ("Venus", 8.87, "gold"),
  ("Terra", 9.81, "royalblue"),
  ("Saturno", 10.44, "khaki"),
  ("Netuno", 11.15, "deepskyblue"),
  ("Jupiter", 24.79, "sandybrown"),
]
# raio do planeta em mm
OPCOES_RAIO = [20.0, 25.0, 30.0, 35.0, 40.0, 50.0]
# altura (y em mm) da partida do foguete, no lado esquerdo, e do alvo, no lado direito
OPCOES_ALTURA = [150.0, 100.0, 50.0, 0.0, -50.0, -100.0, -150.0]
# (nome, posicao) dos lugares do 2o planeta, longe do 1o planeta (que fica no centro), da partida e do alvo
OPCOES_POSICAO_PLANETA_2 = [
  ("esquerda alto", [-200.0, 100.0]),
  ("esquerda baixo", [-200.0, -100.0]),
  ("centro alto", [0.0, 140.0]),
  ("centro baixo", [0.0, -140.0]),
  ("direita alto", [200.0, 100.0]),
  ("direita baixo", [200.0, -100.0]),
]

# cria uma barra com um titulo em cima e um texto do lado com a opcao escolhida
# a barra vai de 0 ate o numero de opcoes - 1, anda de 1 em 1 e nao mostra o numero
def cria_barra(titulo, quantidade, inicial, x, y):
  tk.Label(janela, text=titulo).place(x=x, y=y)
  barra = tk.Scale(janela, from_=0, to=quantidade - 1, resolution=1, orient=tk.HORIZONTAL, showvalue=0, length=180, command=muda_barra)
  barra.set(inicial)
  barra.place(x=x, y=y + 22)
  texto = tk.Label(janela, text="", fg="blue")
  texto.place(x=x + 190, y=y + 20)
  return barra, texto

# cria um planeta com o tipo e o tamanho escolhidos nas barras
def cria_planeta_da_barra(barra_tipo, barra_raio, posicao):
  nome, gravidade_real, cor = OPCOES_PLANETA[barra_tipo.get()]
  gravidade_no_jogo = 300.0 * gravidade_real / 9.81
  raio = OPCOES_RAIO[barra_raio.get()]
  novo_planeta = fc.cria_planeta(posicao, raio, gravidade_no_jogo)
  novo_planeta["nome"] = nome
  novo_planeta["cor"] = cor
  return novo_planeta

# le as barras e cria os planetas, o foguete (parado, no lado esquerdo) e o alvo (no lado direito)
# as barras so tem opcoes fixas que ja foram testadas, entao o cenario sempre e valido
def monta_cenario():
  global planetas
  global foguete
  global alvo
  planetas = [cria_planeta_da_barra(barra_tipo_1, barra_raio_1, [0.0, 0.0])]
  if usa_planeta_2.get() == 1:
    posicao_planeta_2 = OPCOES_POSICAO_PLANETA_2[barra_posicao_2.get()][1]
    planetas.append(cria_planeta_da_barra(barra_tipo_2, barra_raio_2, posicao_planeta_2))
  foguete = fc.cria_foguete([-350.0, OPCOES_ALTURA[barra_partida.get()]], [0.0, 0.0])
  alvo = fc.cria_alvo([350.0, OPCOES_ALTURA[barra_alvo.get()]])

# escreve do lado de cada barra a opcao que ela esta mostrando
def atualiza_textos():
  texto_tipo_1.config(text=OPCOES_PLANETA[barra_tipo_1.get()][0])
  texto_raio_1.config(text="%d mm" % OPCOES_RAIO[barra_raio_1.get()])
  texto_partida.config(text="y = %d mm" % OPCOES_ALTURA[barra_partida.get()])
  texto_alvo.config(text="y = %d mm" % OPCOES_ALTURA[barra_alvo.get()])
  texto_tipo_2.config(text=OPCOES_PLANETA[barra_tipo_2.get()][0])
  texto_raio_2.config(text="%d mm" % OPCOES_RAIO[barra_raio_2.get()])
  texto_posicao_2.config(text=OPCOES_POSICAO_PLANETA_2[barra_posicao_2.get()][0])

# roda sempre que uma barra muda (o tkinter manda o valor, mas ele nao e usado aqui)
# atualiza os textos e, fora do jogo, redesenha o cenario; durante o jogo vale so no proximo COMECAR
def muda_barra(valor):
  atualiza_textos()
  if state == True:
    return
  monta_cenario()
  desenha_cenario()

# liga ("normal") ou desliga ("disabled") as tres barras do 2o planeta
def muda_estado_barras_planeta_2(estado_barras):
  for barra in (barra_tipo_2, barra_raio_2, barra_posicao_2):
    barra.config(state=estado_barras)

# roda quando a caixa "Usar 2o planeta" e marcada ou desmarcada
def muda_caixa():
  if usa_planeta_2.get() == 1:
    muda_estado_barras_planeta_2("normal")
  else:
    muda_estado_barras_planeta_2("disabled")
  muda_barra(0)

tk.Label(janela, text="PARAMETROS DA SIMULACAO", font=("Arial", 10, "bold")).place(x=20, y=295)
barra_tipo_1, texto_tipo_1 = cria_barra("Planeta", len(OPCOES_PLANETA), 3, 20, 320)
barra_raio_1, texto_raio_1 = cria_barra("Tamanho do planeta", len(OPCOES_RAIO), 2, 20, 380)
barra_partida, texto_partida = cria_barra("Partida do foguete (lado esquerdo)", len(OPCOES_ALTURA), 3, 340, 320)
barra_alvo, texto_alvo = cria_barra("Alvo (lado direito)", len(OPCOES_ALTURA), 3, 340, 380)

usa_planeta_2 = tk.IntVar(value=0)
tk.Checkbutton(janela, text="Usar 2o planeta", variable=usa_planeta_2, command=muda_caixa).place(x=20, y=445)
barra_tipo_2, texto_tipo_2 = cria_barra("2o planeta", len(OPCOES_PLANETA), 0, 20, 475)
barra_raio_2, texto_raio_2 = cria_barra("Tamanho do 2o planeta", len(OPCOES_RAIO), 1, 20, 535)
barra_posicao_2, texto_posicao_2 = cria_barra("Lugar do 2o planeta", len(OPCOES_POSICAO_PLANETA_2), 4, 340, 475)
# as barras do 2o planeta comecam desligadas, porque a caixa comeca desmarcada
muda_estado_barras_planeta_2("disabled")
atualiza_textos()


# --TELA DO JOGO (Thiago)-- #
# janela separada que desenha o jogo, aberta ao lado da janela de comandos
# a mesa tem 800 x 400 mm e aparece na tela como 600 x 300 pixels

ESCALA = 0.75

jogo = tk.Toplevel(janela)
jogo.title("Mini game")
jogo.geometry("+660+0")
jogo.protocol("WM_DELETE_WINDOW", janela.destroy)

tela = tk.Canvas(jogo, width=800*ESCALA, height=400*ESCALA, bg="black")
tela.pack()

# converte uma posicao da fisica (mm, centro da mesa = 0,0, y para cima)
# para pixel da tela (canto de cima = 0,0, y para baixo)
def converte_para_tela(posicao):
  x = (posicao[0] + 400) * ESCALA
  y = (200 - posicao[1]) * ESCALA
  return x, y

# desenha um circulo a partir do centro e do raio em mm
def desenha_circulo(posicao, raio, cor_dentro, cor_borda):
  x, y = converte_para_tela(posicao)
  raio_tela = raio * ESCALA
  tela.create_oval(x - raio_tela, y - raio_tela, x + raio_tela, y + raio_tela, fill=cor_dentro, outline=cor_borda)

# desenha um planeta com a cor dele e o nome embaixo
# se o planeta estiver na metade de baixo da mesa, o nome vai para cima dele
def desenha_planeta(planeta):
  desenha_circulo(planeta["posicao"], planeta["raio"], planeta["cor"], planeta["cor"])
  x, y = converte_para_tela(planeta["posicao"])
  distancia_nome = planeta["raio"] * ESCALA + 8
  if planeta["posicao"][1] < 0:
    distancia_nome = -distancia_nome
  tela.create_text(x, y + distancia_nome, text=planeta["nome"], fill="white", font=("Arial", 8))

# desenha o que nao muda durante a partida: planetas, alvo e o foguete parado
def desenha_cenario():
  tela.delete("all")
  for planeta in planetas:
    desenha_planeta(planeta)
  desenha_circulo(alvo["posicao"], alvo["tolerancia"], "", "lime")
  desenha_foguete(foguete, 0)
  desenha_placar(foguete["combustivel"], 0)

# calcula os 3 pontos do triangulo do foguete, com o bico apontando para o angulo da nave
# as duas pontas de tras ficam 2,5 rad (uns 143 graus) para cada lado do bico
def calcula_pontas_foguete(posicao, angulo):
  tamanho = 15
  bico = posicao + tamanho * np.array([np.cos(angulo), np.sin(angulo)])
  ponta_esquerda = posicao + tamanho * 0.6 * np.array([np.cos(angulo + 2.5), np.sin(angulo + 2.5)])
  ponta_direita = posicao + tamanho * 0.6 * np.array([np.cos(angulo - 2.5), np.sin(angulo - 2.5)])
  pontos = []
  for ponta in (bico, ponta_esquerda, ponta_direita):
    x, y = converte_para_tela(ponta)
    pontos.append(x)
    pontos.append(y)
  return pontos

# apaga o foguete antigo, deixa o rastro e desenha o foguete na posicao nova
# laranja com o motor ligado, branco com o motor desligado
def desenha_foguete(estado, acelerador):
  tela.delete("foguete")
  if acelerador == 1:
    cor = "orange"
  else:
    cor = "white"
  desenha_rastro(estado["posicao"])
  pontos = calcula_pontas_foguete(estado["posicao"], estado["angulo"])
  tela.create_polygon(pontos, fill=cor, tags="foguete")

# deixa um pontinho cinza por onde o foguete passa (o rastro nao e apagado)
def desenha_rastro(posicao):
  x, y = converte_para_tela(posicao)
  tela.create_oval(x - 1, y - 1, x + 1, y + 1, fill="gray50", outline="")

# escreve o combustivel e o tempo de jogo no topo da tela
def desenha_placar(combustivel, tempo):
  tela.delete("placar")
  tela.create_text(10, 15, text="Combustivel: %d%%" % combustivel, fill="white", anchor="w", tags="placar")
  tela.create_text(590, 15, text="Tempo: %.1f s" % tempo, fill="white", anchor="e", tags="placar")

# mostra a mensagem de fim de jogo na parte de cima da tela do jogo
# verde se ganhou, vermelho se perdeu
def mostra_mensagem_fim(evento):
  textos = {
    "alvo_atingido": "VOCE GANHOU!",
    "colisao": "BATEU NO PLANETA",
    "fora_da_caixa": "SAIU DA MESA",
    "sem_combustivel": "ACABOU O COMBUSTIVEL",
  }
  if evento == "alvo_atingido":
    cor = "lime"
  else:
    cor = "red"
  tela.create_text(300, 60, text=textos[evento], fill=cor, font=("Arial", 14, "bold"))


# --REINICIO (Thiago)-- #
# chamada pelo COMECAR: volta tudo para o inicio e leva o foguete da cnc para a partida
# o foguete novo ja foi criado pela monta_cenario, com as escolhas das barras
def reinicia_jogo():
  global passo
  global acabou
  global ganhou
  global qnt
  global segurarcima
  global seguraresq
  global segurardir
  # zera o relogio e solta os botoes (para nenhum botao ficar preso da partida anterior)
  passo = 0
  segurarcima = False
  seguraresq = False
  segurardir = False
  # apaga as mensagens e o combustivel da interface do Gabriel
  acabou = False
  ganhou = False
  labelfim.place_forget()
  labelganhou.place_forget()
  qnt = "COMBUSTIVEL RESTANTE: XXXXXXXXXX"
  hello.set(qnt)
  desenha_cenario()
  prepara_cnc()

# monta e desenha o cenario das barras assim que o programa abre
monta_cenario()
desenha_cenario()


# --CNC NO JOGO (Thiago)-- #
# a cnc conecta em paralelo (thread) para a janela nao travar durante o homing
# e recebe a posicao e o angulo do foguete a cada CICLOS_POR_ENVIO ciclos de 0,1 s
conexao = None
cnc_pronta = False
ultima_posicao_cnc = np.array([0.0, 0.0])
espera_cnc = 0

# abre a serial, espera o homing e ja leva o foguete para a partida
# roda fora da janela (thread) para ela nao congelar
def conecta_cnc():
  global conexao
  global cnc_pronta
  print("CNC: conectando e fazendo o homing...")
  try:
    conexao = cnc.inicia_conexao()
    print("CNC: levando o foguete para a partida...")
    sleep(leva_para_partida())
    print("CNC: pronta, pode apertar COMECAR")
  except Exception as erro:
    # sem cnc o jogo roda so na tela, e as mensagens aparecem no terminal
    print("CNC: nao conectou (", erro, "), o jogo vai rodar so na tela")
    cnc.MODO_TESTE = True
  cnc_pronta = True

# manda a posicao e o angulo do foguete para a cnc
# se o foguete saiu da mesa, a posicao e presa na borda (5 mm antes do limite)
def envia_para_cnc(estado):
  global ultima_posicao_cnc
  posicao_na_mesa = np.clip(estado["posicao"], [-395.0, -195.0], [395.0, 195.0])
  posicao_cnc = cnc.posicao_para_cnc(posicao_na_mesa)
  angulo_cnc = cnc.angulo_para_cnc(estado["angulo"])
  cnc.envia_posicao(conexao, cnc.cria_mensagem(posicao_cnc, angulo_cnc))
  ultima_posicao_cnc = posicao_cnc

# manda o foguete para a partida e devolve quantos segundos a cnc leva para chegar la
def leva_para_partida():
  posicao_partida = cnc.posicao_para_cnc(foguete["posicao"])
  distancia = np.linalg.norm(posicao_partida - ultima_posicao_cnc)
  envia_para_cnc(foguete)
  if cnc.MODO_TESTE:
    return 0.0
  return distancia / VELOCIDADE_CNC

# no COMECAR: leva o foguete para a partida e calcula quantos ciclos de 0,1 s esperar
# com meio segundo de folga para a cnc terminar de chegar
def prepara_cnc():
  global espera_cnc
  segundos_de_espera = leva_para_partida() + 0.5
  espera_cnc = int(segundos_de_espera * 10)

# escreve na tela quantos segundos faltam para a cnc chegar na partida
def mostra_contagem(ciclos):
  tela.delete("contagem")
  if ciclos > 0:
    segundos_restantes = ciclos // 10 + 1
    tela.create_text(300, 60, text="CNC posicionando o foguete... %d" % segundos_restantes, fill="yellow", font=("Arial", 14, "bold"), tags="contagem")

threading.Thread(target=conecta_cnc, daemon=True).start()
janela.mainloop()
cnc.finaliza_conexao(conexao)
