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

  print("tempo", round(passo * 0.01, 1), "posicao", estado["posicao"].round(1), "combustivel", estado["combustivel"], estado["evento"])

  # fim do jogo: avisa a interface do Gabriel mudando as variaveis dele
  if estado["evento"] != "voando":
    state = False
    acabou = True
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


janela.mainloop()

