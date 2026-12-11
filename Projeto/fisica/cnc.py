import numpy as np
from serial import Serial
from time import sleep
from fisica.simulacao import dentro_do_limite
from fisica.config import PORTA_SERIAL, MODO_TESTE, ESPERA_HOMING


# funcao que recebe uma posicao como (x , y) e retorna 
# as coordenadas adaptadas para os limites da cnc

def posicao_para_cnc(posicao):
    if not dentro_do_limite(posicao):
        return None

    # a mesa do jogo e 800 x 400 mm, mas o lado de 800 mm da cnc e o eixo Y,
    # entao o x do jogo vai para o Y da cnc e o y do jogo vai para o X da cnc
    # e soma a metade da mesa para o canto virar 0,0
    x_cnc = 200.0 + posicao[1]
    y_cnc = 400.0 + posicao[0]
    return np.array([x_cnc , y_cnc])


# funcao que converte o angulo da fisica (radianos) para graus, que e o que a cnc usa
# o angulo nao e limitado a 0-360, para o motor nao dar a volta inteira de 359 para 1 grau

def angulo_para_cnc(angulo):
    return np.degrees(angulo)


# funcao que recebe a posicao e o angulo ja adaptados para a cnc
# e transforma na mensagem x;y;angulo que a cnc vai ler pela serial

def cria_mensagem(posicao_cnc, angulo_cnc):
    x = posicao_cnc[0]
    y = posicao_cnc[1]
    return "%.2f;%.2f;%.1f\n" % (x, y, angulo_cnc)


# funcao que realiza a inicializacao dos comandos de Serial

def inicia_conexao():
    if MODO_TESTE == True:
        return None
    else:
        meu_serial = Serial(PORTA_SERIAL, baudrate=9600)
        sleep(5)
        sleep(ESPERA_HOMING)
        return meu_serial


# funcao que envia a mensagem x;y;angulo para o arduino pela serial
# em modo de teste so imprime a mensagem no terminal

def envia_posicao(conexao, mensagem):
    if MODO_TESTE:
        print(mensagem)
        return True

    conexao.write(mensagem.encode("UTF-8"))
    return True


# funcao que encerra a inicializacao da serial

def finaliza_conexao(conexao):
    if conexao != None:
        conexao.close()
