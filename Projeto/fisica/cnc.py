import numpy as np
from serial import Serial
from time import sleep
from fisica.simulacao import dentro_do_limite
from fisica.config import (PORTA_SERIAL, MODO_TESTE, INTERVALO_ENVIO,
                           ESPERA_HOMING)


# funcao que recebe uma posicao como (x , y) e retorna 
# as coordenadas adaptadas para os limites da cnc

def posicao_para_cnc(posicao):
    if not dentro_do_limite(posicao):
        return None

    # a mesa tem 800 x 400 mm e o lado de 800 mm e o eixo X da cnc
    # soma a metade da mesa para o canto virar 0,0
    # o Y da cnc cresce para baixo da mesa, ao contrario do jogo, por isso o y entra com sinal trocado
    x_cnc = 400.0 + posicao[0]
    y_cnc = 200.0 - posicao[1]
    return np.array([x_cnc , y_cnc])


# funcao que recebe a posicao adaptada para os limites da cnc
# e transforma em uma mensagem em formato especifico que 
# a mesma vai ler por via serial 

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


# funcao que recebe a mensagem das coordenadas ja adpatadas
# aos limites da cnc e convertidas para mensagem no formato 
# correto e que recebe a inicializacao da serial e envia para
# o arduino como serial

def envia_posicao(conexao, mensagem, espera=INTERVALO_ENVIO):
    if MODO_TESTE:
        print(mensagem)
        return True

    conexao.write(mensagem.encode("UTF-8"))
    sleep(espera)
    return True


# funcao que encerra a inicializacao da serial

def finaliza_conexao(conexao):
    if conexao != None:
        conexao.close()

if __name__ == "__main__":
    print(posicao_para_cnc([0.0 , 0.0]))
    print(posicao_para_cnc([100.0 , 0.0]))
    print(posicao_para_cnc([-100.0 , 0.0]))
    print(posicao_para_cnc([500.0 , 0.0]))
    print(posicao_para_cnc([50.0 , 50.0]))

    print(repr(cria_mensagem(np.array([300.0 , 400.0]), 90.0)))

    conexao = inicia_conexao()

    pontos = [[0.0 , 0.0], [50.0 , 200.0], [300.0 , 100.0], [100.0 , 150.0],[50.0 , 100.0], [150.0 , 100.0]]
    for ponto in pontos:
        posicao_cnc = posicao_para_cnc(ponto)
        if posicao_cnc is not None:
            mensagem = cria_mensagem(posicao_cnc, 0.0)
            envia_posicao(conexao , mensagem)
            print("enviado", repr(mensagem))
            sleep(3)

    sleep(5)
    finaliza_conexao(conexao)