import numpy as np

# calcula a aceleracao que a gravidade de um planeta gera no foguete e 
# na posicao atual que ele esta

def aceleracao_gravitacional(foguete, planeta):
    r = foguete["posicao"] - planeta["posicao"]
    modulo_de_r = np.linalg.norm(r)
    return -planeta["mi"] * r / modulo_de_r ** 3


# calcula a movimentacao do foguete, com sua velocidade e posicao, 
# de acordo com os planetas (lista com 1 ou 2) e variacao com o tempo
# a gravidade de cada planeta e somada (com 2 planetas, os dois puxam o foguete)
# acelerador e giro sao os botoes do jogador (explicados na aplica_motor)
# cada passo dura sempre 0,01 s

def movimenta_foguete(foguete, planetas, acelerador=0, giro=0):
    a = np.array([0.0 , 0.0])
    for planeta in planetas:
        a = a + aceleracao_gravitacional(foguete, planeta)
    a = a + aplica_motor(foguete, acelerador, giro)
    foguete["velocidade"] = foguete["velocidade"] + a * 0.01
    foguete["posicao"] = foguete["posicao"] + foguete["velocidade"] * 0.01
    return foguete


# aplica os botoes do jogador: gira a nave, gasta combustivel e calcula o empuxo
#   acelerador (int): 1 = motor ligado, 0 = motor desligado
#   giro       (int): -1 = gira para a esquerda, 1 = gira para a direita, 0 = nao gira
# o foguete["angulo"] e o angulo da nave em radianos, medido no sentido
# anti-horario, por isso girar para a esquerda (-1) aumenta o angulo

def aplica_motor(foguete, acelerador, giro):
    # protege os botoes: acelerador so pode ser 0 ou 1 e giro so pode ser -1, 0 ou 1
    if acelerador > 0:
        acelerador = 1
    else:
        acelerador = 0
    if giro > 0:
        giro = 1
    elif giro < 0:
        giro = -1

    # gira 90 graus por segundo: (pi / 2) x 0,01 s a cada passo
    foguete["angulo"] = foguete["angulo"] - giro * (np.pi / 2) * 0.01

    # gasta 0,20 % por passo com o motor ligado (20 % por segundo, o tanque dura 5 s)
    # e arredonda para nao acumular erro de conta (9.9999999 vira 10.0)
    foguete["combustivel"] = round(max(0 , foguete["combustivel"] - 0.20 * acelerador), 2)

    if foguete["combustivel"] > 0:
        # motor ligado acelera 25 mm/s2 (forca 0,75 mN / massa 0,03 kg)
        intensidade = 25.0 * acelerador
        direcao = np.array([np.cos(foguete["angulo"]) , np.sin(foguete["angulo"])])
        return intensidade * direcao
    return np.array([0.0 , 0.0])


# executa um passo de 0,01 s da simulacao: aplica os botoes,
# move o foguete, verifica os eventos e devolve o estado atual

def passo_simulacao(foguete, planetas, alvo, acelerador=0, giro=0):
    movimenta_foguete(foguete, planetas, acelerador, giro)
    evento = verifica_eventos(foguete, planetas, alvo)

    estado = {
        "posicao": foguete["posicao"],
        "velocidade": foguete["velocidade"],
        "angulo": foguete["angulo"],
        "combustivel": foguete["combustivel"],
        "evento": evento,
    }
    return estado


# calcula a area limite usada na simulacao, a mesa tem 800 x 400 mm
# com o centro em 0,0, entao vai de -400 a 400 no x e de -200 a 200 no y

def dentro_do_limite(posicao):
    x = posicao[0]
    y = posicao[1]
    metade_largura = 400.0
    metade_altura = 200.0
    return (-metade_largura <= x <= metade_largura) and (-metade_altura <= y <= metade_altura)


# verifica o estado do foguete a cada passo: colisao, saida da caixa,
# alvo atingido ou sem combustivel

def verifica_eventos(foguete, planetas, alvo):
    distancia_alvo = np.linalg.norm(foguete["posicao"] - alvo["posicao"])

    for planeta in planetas:
        distancia_planeta = np.linalg.norm(foguete["posicao"] - planeta["posicao"])
        if distancia_planeta <= planeta["raio"]:
            return "colisao"

    if not dentro_do_limite(foguete["posicao"]):
        return "fora_da_caixa"

    if distancia_alvo <= alvo["tolerancia"]:
        return "alvo_atingido"

    if foguete["combustivel"] == 0:
        return "sem_combustivel"

    return "voando"
