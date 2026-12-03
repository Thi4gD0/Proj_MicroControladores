import numpy as np
from fisica.corpos import planeta, foguete, alvo, cria_foguete
from fisica.config import (DELTA_T, ALTURA_CAIXA, LARGURA_CAIXA, 
                           VELOCIDADE_GIRO, POSICAO_INICIAL,
                           COMBUSTIVEL_MAX)

# calcula a aceleracao que a gravidade de um planeta gera no foguete e 
# na posicao atual que ele esta

def aceleracao_gravitacional(foguete, planeta):
    r = foguete["posicao"] - planeta["posicao"]
    modulo_de_r = np.linalg.norm(r)
    return -planeta["mi"] * r / modulo_de_r ** 3


# calcula a movimentacao do foguete, com sua velocidade e posicao, 
# de acordo com um planeta e variacao com o tempo
# acelerador e giro sao os botoes do jogador (explicados na aplica_motor)

def movimenta_foguete(foguete, planeta, dt, acelerador=0, giro=0):
    a = aceleracao_gravitacional(foguete, planeta)
    a = a + aplica_motor(foguete, acelerador, giro, dt)
    foguete["velocidade"] = foguete["velocidade"] + a * dt
    foguete["posicao"] = foguete["posicao"] + foguete["velocidade"] * dt
    return foguete


# aplica os botoes do jogador: gira a nave, gasta combustivel e calcula o empuxo
#   acelerador (int): 1 = motor ligado, 0 = motor desligado
#   giro       (int): -1 = gira para a esquerda, 1 = gira para a direita, 0 = nao gira
# o foguete["angulo"] e o angulo da nave em radianos, medido no sentido
# anti-horario, por isso girar para a esquerda (-1) aumenta o angulo

def aplica_motor(foguete, acelerador, giro, dt):
    foguete["angulo"] = foguete["angulo"] - giro * VELOCIDADE_GIRO * dt

    foguete["combustivel"] = max(0 , foguete["combustivel"] - foguete["consumo_max"] * acelerador * dt)

    if foguete["combustivel"] > 0:
        intensidade = foguete["forca_max"] * acelerador/foguete["massa"]
        direcao = np.array([np.cos(foguete["angulo"]) , np.sin(foguete["angulo"])])
        return intensidade * direcao
    return np.array([0.0 , 0.0])


# executa um passo de DELTA_T segundos da simulacao: aplica os botoes,
# move o foguete, verifica os eventos e devolve o estado atual
#
# recebe:
#   foguete, planeta, alvo (dict): criados com cria_foguete, cria_planeta e cria_alvo
#   acelerador (int): 1 = motor ligado, 0 = motor desligado
#   giro       (int): -1 = esquerda, 1 = direita, 0 = nao gira
#
# devolve o estado (dict):
#   "posicao"     (np.array [x, y] de float): mm, origem no centro da mesa
#   "velocidade"  (np.array [vx, vy] de float): mm/s
#   "angulo"      (float): rad, para onde o bico aponta
#   "combustivel" (float): % de 0 a 100
#   "evento"      (str): "voando", "colisao", "fora_da_caixa", "alvo_atingido" ou "sem_combustivel"

def passo_simulacao(foguete, planeta, alvo, acelerador=0, giro=0):
    movimenta_foguete(foguete, planeta, DELTA_T, acelerador, giro)
    evento = verifica_eventos(foguete, planeta, alvo)

    estado = {
        "posicao": foguete["posicao"],
        "velocidade": foguete["velocidade"],
        "angulo": foguete["angulo"],
        "combustivel": foguete["combustivel"] / COMBUSTIVEL_MAX * 100,
        "evento": evento,
    }
    return estado


# calcula a area limite usada na simulacao, baseada na altura e larrgura da caixa

def dentro_do_limite(posicao):
    x = posicao[0]
    y = posicao[1]
    metade_largura = LARGURA_CAIXA / 2
    metade_altura = ALTURA_CAIXA / 2
    return (-metade_largura <= x <= metade_largura) and (-metade_altura <= y <= metade_altura)

# analisa os parametros e verifica se os valores estao validos para os calculos

def valida_parametros(foguete, planeta, alvo):
    if (foguete["posicao"].shape != (2,)):
        return "A posicao do foguete precisa ter somente 2 valores (x,y)"

    if (foguete["velocidade"].shape != (2,)):
        return "A velocidade do foguete deve ter somente 2 valores"

    if (planeta["posicao"].shape != (2,)):
        return "A posicao do planeta deve ter somente 2 valores (x,y)"

    if (alvo["posicao"].shape != (2,)):
        return "A posicao do alvo deve ter somente 2 valores (x,y)"

    if (planeta["raio"] <= 0):
        return "O raio do planeta deve ser maior que 0"

    if (planeta["mi"] <= 0):
        return "A gravidade do planeta deve ser maior que 0"

    if not (dentro_do_limite(foguete["posicao"])):
        return "A posicao do foguete esta fora da area limite da caixa"

    if not (dentro_do_limite(planeta["posicao"])):
        return "A posicao do planeta esta fora da area limite da caixa"

    if not (dentro_do_limite(alvo["posicao"])):
        return "A posicao do alvo esta fora da area limite da caixa"

    if (np.linalg.norm(foguete["posicao"] - planeta["posicao"]) <= planeta["raio"]):
        return "O foguete nao pode comecar dentro do planeta"

    if (np.linalg.norm(alvo["posicao"] - planeta["posicao"]) <= planeta["raio"] + alvo["tolerancia"]):
        return "O alvo esta muito perto do planeta"
    
    return None


# verifica o estado do foguete a cada passo: colisao, saida da caixa, 
# alvo atingido ou sem combustivel

def verifica_eventos(foguete, planeta, alvo):
    distancia_planeta = np.linalg.norm(foguete["posicao"] - planeta["posicao"])
    distancia_alvo = np.linalg.norm(foguete["posicao"] - alvo["posicao"])

    if distancia_planeta <= planeta["raio"]:
        return "colisao"

    if not dentro_do_limite(foguete["posicao"]):
        return "fora_da_caixa"

    if distancia_alvo <= alvo["tolerancia"]:
        return "alvo_atingido"

    if foguete["combustivel"] == 0:
        return "sem_combustivel"

    return "voando"


if __name__ == "__main__":

    print("--- VALIDACAO ---")
    print("Exemplos padrao (esperado None):", valida_parametros(foguete, planeta, alvo))
    print("Dentro do planeta (esperado erro):", valida_parametros(cria_foguete([10.0, 0.0], [0.0, 0.0]), planeta, alvo))
    print("Fora da caixa (esperado erro):", valida_parametros(cria_foguete([500.0, 0.0], [0.0, 0.0]), planeta, alvo))

    print("--- GRAVIDADE E MOTOR ---")
    f = cria_foguete(POSICAO_INICIAL, [0.0, 0.0])
    print("Gravidade (esperado [-39.48 0]):", aceleracao_gravitacional(f, planeta))
    print("Motor (esperado [10 0]):", aplica_motor(f, 1, 0, DELTA_T))
    print("Combustivel (esperado 19.95):", f["combustivel"])

    f = cria_foguete(POSICAO_INICIAL, [0.0, 62.83])
    f["angulo"] = np.pi / 2
    movimenta_foguete(f, planeta, DELTA_T, 1, 0)
    print("Motor + gravidade (esperado [-0.39 62.93]):", f["velocidade"])

    print("--- EVENTOS ---")
    print("Esperado voando:", verifica_eventos(cria_foguete(POSICAO_INICIAL, [0.0, 0.0]), planeta, alvo))
    print("Esperado colisao:", verifica_eventos(cria_foguete([10.0, 0.0], [0.0, 0.0]), planeta, alvo))
    print("Esperado fora_da_caixa:", verifica_eventos(cria_foguete([500.0, 0.0], [0.0, 0.0]), planeta, alvo))
    print("Esperado alvo_atingido:", verifica_eventos(cria_foguete(alvo["posicao"], [0.0, 0.0]), planeta, alvo))

    f = cria_foguete(POSICAO_INICIAL, [0.0, 0.0])
    f["combustivel"] = 0
    print("Esperado sem_combustivel:", verifica_eventos(f, planeta, alvo))

    print("--- PARTIDA (motor ligado por 2 s) ---")
    f = cria_foguete(POSICAO_INICIAL, [0.0, 62.83])
    f["angulo"] = np.pi / 2
    for i in range(3000):
        if i < 200:
            acelerador = 1
        else:
            acelerador = 0

        estado = passo_simulacao(f, planeta, alvo, acelerador, 0)

        if (i + 1) % 100 == 0:
            print("%.1f s  combustivel %.1f%%  evento %s" % ((i + 1) * DELTA_T, estado["combustivel"], estado["evento"]))

        if estado["evento"] in ("colisao", "fora_da_caixa", "alvo_atingido"):
            print("Fim:", estado["evento"])
            break