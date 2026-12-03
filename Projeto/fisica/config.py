import numpy as np

# --PLANETA-- #
# medida em mm
RAIO_PLANETA = 30

# medida em mm
POSICAO_PLANETA = [0.0 , 0.0]

# medida em mm por segundo ao quadrado
GRAVIDADE_PLANETA = 438.67


# --simulacao-- #
# medida em seg
DELTA_T = 0.01


# --caixa-- #
# medida em mm
LARGURA_CAIXA = 400.0

# medida em mm
ALTURA_CAIXA = 800.0


# --Nave-- #
# medida em kg
MASSA_FOGUETE = 0.03

# medida em Litros por segundo
CONSUMO_MAX = 5.0

# medida em miliNewtowns
FORCA_MAX = 0.3

# medida em Litros
COMBUSTIVEL_MAX = 20.0

# medida em rad por segundo
VELOCIDADE_GIRO = np.pi / 2

# medida em rad
ANGULO_INICIAL = 0.0

# medida em mm
POSICAO_INICIAL = [100.0 , 0.0]

# medida em mm
TOLERANCIA_ALVO = 20.0


# --Animacao-- #
# medida em segundos por quadros
PASSOS_POR_QUADROS = 10


# --Comunicacao Serial-- #
# endereco da porta do arduino
PORTA_SERIAL = "COM5"

# velocidade da conversa em bits por segundo
BAUD_RATE = 9600

# Liga ou desliga os teste
MODO_TESTE = True

# define a cada quantos passos do calculo da fisica 
# um passo vai para cnc
PASSOS_POR_ENVIO = 50

# tempo de espera em seg entre um ponto e outro
INTERVALO_ENVIO = 0.6

# tempo de espera em seg depois do primeiro ponto
ESPERA_INICIAL = 5.0


# --cnc-- #
# tempo em seg que a cnc leva para fazer o homing sozinha
# depois que a conexao e aberta (o arduino reinicia e faz o homing)
ESPERA_HOMING = 10.0

# velocidade media da cnc em mm por segundo
VELOCIDADE_CNC = 50.0

# --jogo na interface-- #
# passos da fisica calculados a cada ciclo de 100 ms da interface
# 10 = tempo real, 5 = metade da velocidade (ajuda a cnc a acompanhar)
PASSOS_POR_CICLO = 10

# tempo maximo de uma partida em seg
TEMPO_MAXIMO_JOGO = 60.0

# calcula velocidade do fogute na orbita v = √(μ / r) 

def velocidade_orbital(mi, r):
    return np.sqrt (mi / r)
