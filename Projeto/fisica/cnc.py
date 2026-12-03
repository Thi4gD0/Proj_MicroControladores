import numpy as np
from serial import Serial
from time import sleep
from fisica.simulacao import dentro_do_limite
from fisica.config import (LARGURA_CAIXA, ALTURA_CAIXA, PORTA_SERIAL,
                           BAUD_RATE, MODO_TESTE, INTERVALO_ENVIO,
                           ESPERA_HOMING)


# funcao que recebe uma posicao como (x , y) e retorna 
# as coordenadas adaptadas para os limites da cnc

def posicao_para_cnc(posicao):
    if not dentro_do_limite(posicao):
        return None

    x_cnc = LARGURA_CAIXA/2 + posicao[0]
    y_cnc = ALTURA_CAIXA/2 + posicao[1]
    return np.array([x_cnc , y_cnc])


# funcao que recebe a posicao adaptada para os limites da cnc
# e transforma em uma mensagem em formato especifico que 
# a mesma vai ler por via serial 

def cria_mensagem(posicao_cnc):
    x = posicao_cnc[0]
    y = posicao_cnc[1]
    return "%.2f;%.2f\n" % (x, y)


# funcao que realiza a inicializacao dos comandos de Serial

def inicia_conexao():
    if MODO_TESTE == True:
        return None
    else:
        meu_serial = Serial(PORTA_SERIAL, baudrate=BAUD_RATE)
        sleep(5)
        return meu_serial


# funcao que recebe a mensagem das coordenadas ja adpatadas
# aos limites da cnc e convertidas para mensagem no formato 
# correto e que recebe a inicializacao da serial e envia para
# o arduino como serial

def envia_posicao(conexao, mensagem):
    if MODO_TESTE:
        print(mensagem)
        return True

    conexao.write(mensagem.encode("UTF-8"))
    sleep(INTERVALO_ENVIO)
    return True


# funcao que realiza o homing da cnc levando para
# o ponto definido como (0.0 ; 0.0)

def inicia_homing(conexao, espera=ESPERA_HOMING):
    if MODO_TESTE:
        print("H")
        return True

    conexao.write("H\n".encode("UTF-8"))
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
    print(posicao_para_cnc([0.0 , 500.0]))
    print(posicao_para_cnc([50.0 , 50.0]))

    print(repr(cria_mensagem(np.array([300.0 , 400.0]))))

    conexao = inicia_conexao()
    sleep(5)
    inicia_homing(conexao)

    pontos = [[0.0 , 0.0], [200.0 , 50.0], [100.0 , 300.0], [150.0 , 100.0],[100.0 , 50.0], [100.0 , 150.0]]
    for ponto in pontos:
        posicao_cnc = posicao_para_cnc(ponto)
        if posicao_cnc is not None:
            mensagem = cria_mensagem(posicao_cnc)
            envia_posicao(conexao , mensagem)
            print("enviado", repr(mensagem))
            sleep(3)

    sleep(5)
    finaliza_conexao(conexao)