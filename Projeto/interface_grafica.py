import tkinter as tk
from datetime import datetime, timedelta
import fisica.corpos as fc
import fisica.simulacao as fs
import numpy as np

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
global planeta
planeta = fc.planeta
global foguete
foguete = fc.foguete
global ang
ang = foguete["angulo"]
global alvo
alvo = fc.alvo


janela = tk.Tk()
janela.title("Interface Gráfica")
janela.geometry("650x300")

labelcomeco = tk.Label(
    janela,
    text="Começando o jogo",
    fg="black"
)

def comecar():
  global state
  global tempc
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
# roda a cada 100 ms dentro do checagem(): le os botoes e calcula a fisica

global passo
passo = 0

def roda_fisica():
  global passo
  global state
  global acabou
  global ganhou

  # botoes viram dois numeros para a fisica
  acelerador = 0
  giro = 0
  if segurarcima == True:
    acelerador = 1
  if seguraresq == True:
    giro = -1
  elif segurardir == True:
    giro = 1

  # 10 passos de 0,01 s = 0,1 s, o mesmo tempo do checagem
  for i in range(10):
    estado = fs.passo_simulacao(foguete, planeta, alvo, acelerador, giro)
    passo = passo + 1
    if estado["evento"] != "voando":
      break

  desenha_foguete(estado, acelerador)
  desenha_placar(estado["combustivel"], passo * 0.01)

  # fim do jogo: avisa a interface do Gabriel mudando as variaveis dele
  if estado["evento"] != "voando":
    state = False
    acabou = True
    mostra_mensagem_fim(estado["evento"])
    if estado["evento"] == "alvo_atingido":
      ganhou = True
    if estado["evento"] == "sem_combustivel":
      atualizar_comb()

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
    #foguete = fs.movimenta_foguete(foguete,planeta,1,comando["cima"])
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
    labelfim.place(x=150, y=150)
  elif(acabou == True and ganhou == True):
    labelganhou.place(x=150,y=150)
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


#labelparametro = tk.Label(
#    janela,
#    text="PARAMETRO",
#    fg="black"
#)

#labelparametro.place(x=250, y=150)

#slider = tk.Scale(janela, from_=0, to=100, orient=tk.HORIZONTAL)
#slider.place(x=250, y=170)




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

# desenha o que nao muda durante a partida: planeta, alvo e o foguete parado
def desenha_cenario():
  tela.delete("all")
  desenha_circulo(planeta["posicao"], planeta["raio"], "royalblue", "royalblue")
  desenha_circulo(alvo["posicao"], alvo["tolerancia"], "", "lime")
  desenha_foguete(foguete, 0)
  desenha_placar(foguete["combustivel"], 0)

# calcula os 3 pontos do triangulo do foguete, com o bico apontando para o angulo da nave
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

# apaga o foguete antigo e desenha na posicao nova
# laranja com o motor ligado, branco com o motor desligado
def desenha_foguete(estado, acelerador):
  tela.delete("foguete")
  if acelerador == 1:
    cor = "orange"
  else:
    cor = "white"
  desenha_rastro(estado["posicao"])  
  tela.create_polygon(calcula_pontas_foguete(estado["posicao"], estado["angulo"]), fill=cor, tags="foguete")


# deixa um pontinho cinza por onde o foguete passa (o rastro nao e apagado)
def desenha_rastro(posicao):
  x, y = converte_para_tela(posicao)
  tela.create_oval(x - 1, y - 1, x + 1, y + 1, fill="gray50", outline="")

# escreve o combustivel e o tempo de jogo no topo da tela
def desenha_placar(combustivel, tempo):
  tela.delete("placar")
  tela.create_text(10, 15, text="Combustivel: %d%%" % combustivel, fill="white", anchor="w", tags="placar")
  tela.create_text(290, 15, text="Tempo: %.1f s" % tempo, fill="white", anchor="e", tags="placar")

# mostra a mensagem de fim de jogo na parte de cima da tela do jogo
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
  tela.create_text(150, 150, text=textos[evento], fill=cor, font=("Arial", 14, "bold"))


# # --REINICIO (Thiago)-- #
# volta tudo para o inicio: foguete novo, relogio zerado, mensagens apagadas e tela redesenhada
def reinicia_jogo():
  global foguete
  global passo
  global acabou
  global ganhou
  global qnt
  global segurarcima
  global seguraresq
  global segurardir
  foguete = fc.cria_foguete([100.0, 0.0], [0.0, np.sqrt(planeta["mi"] / 100.0)])
  passo = 0
  segurarcima = False
  seguraresq = False
  segurardir = False
  acabou = False
  ganhou = False
  labelfim.place_forget()
  labelganhou.place_forget()
  qnt = "COMBUSTIVEL RESTANTE: XXXXXXXXXX"
  hello.set(qnt)
  desenha_cenario()

desenha_cenario()

janela.mainloop()

