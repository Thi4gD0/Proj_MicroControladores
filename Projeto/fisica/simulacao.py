import numpy as np
from fisica.corpos import planeta, foguete, alvo, cria_foguete

# calcula a aceleracao que a gravidade de um planeta gera no foguete e 
# na posicao atual que ele esta

def aceleracao_gravitacional(foguete, planeta):
    r = foguete["posicao"] - planeta["posicao"]
    modulo_de_r = np.linalg.norm(r)
    return -planeta["mi"] * r / modulo_de_r ** 3


# aceita um planeta so (dicionario) ou uma lista com ate 2 planetas
# e devolve sempre uma lista, para as outras funcoes poderem usar um for

def lista_de_planetas(planetas):
    if isinstance(planetas, dict):
        return [planetas]
    return planetas


# calcula a movimentacao do foguete, com sua velocidade e posicao, 
# de acordo com os planetas e variacao com o tempo
# a gravidade de cada planeta e somada (com 2 planetas, os dois puxam o foguete)
# acelerador e giro sao os botoes do jogador (explicados na aplica_motor)
# cada passo dura sempre 0,01 s

def movimenta_foguete(foguete, planetas, acelerador=0, giro=0):
    a = np.array([0.0 , 0.0])
    for planeta in lista_de_planetas(planetas):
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
        # motor ligado acelera 25 mm/s2 (forca 0,3 mN / massa 0,03 kg)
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

# analisa os parametros e verifica se os valores estao validos para os calculos

def valida_parametros(foguete, planetas, alvo):
    planetas = lista_de_planetas(planetas)

    if (foguete["posicao"].shape != (2,)):
        return "A posicao do foguete precisa ter somente 2 valores (x,y)"

    if (foguete["velocidade"].shape != (2,)):
        return "A velocidade do foguete deve ter somente 2 valores"

    if (alvo["posicao"].shape != (2,)):
        return "A posicao do alvo deve ter somente 2 valores (x,y)"

    if not (dentro_do_limite(foguete["posicao"])):
        return "A posicao do foguete esta fora da area limite da caixa"

    if not (dentro_do_limite(alvo["posicao"])):
        return "A posicao do alvo esta fora da area limite da caixa"

    if len(planetas) < 1 or len(planetas) > 2:
        return "O jogo precisa ter 1 ou 2 planetas"

    for planeta in planetas:
        if (planeta["posicao"].shape != (2,)):
            return "A posicao do planeta deve ter somente 2 valores (x,y)"

        if (planeta["raio"] <= 0):
            return "O raio do planeta deve ser maior que 0"

        if (planeta["mi"] <= 0):
            return "A gravidade do planeta deve ser maior que 0"

        if not (dentro_do_limite(planeta["posicao"])):
            return "A posicao do planeta esta fora da area limite da caixa"

        if (np.linalg.norm(foguete["posicao"] - planeta["posicao"]) <= planeta["raio"]):
            return "O foguete nao pode comecar dentro do planeta"

        if (np.linalg.norm(alvo["posicao"] - planeta["posicao"]) <= planeta["raio"] + alvo["tolerancia"]):
            return "O alvo esta muito perto do planeta"

    # com 2 planetas, eles nao podem estar encostados um no outro
    if len(planetas) == 2:
        distancia = np.linalg.norm(planetas[0]["posicao"] - planetas[1]["posicao"])
        if distancia <= planetas[0]["raio"] + planetas[1]["raio"]:
            return "Os dois planetas estao encostados"

    return None


# verifica o estado do foguete a cada passo: colisao, saida da caixa, 
# alvo atingido ou sem combustivel

def verifica_eventos(foguete, planetas, alvo):
    distancia_alvo = np.linalg.norm(foguete["posicao"] - alvo["posicao"])

    for planeta in lista_de_planetas(planetas):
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


if __name__ == "__main__":

    print("--- VALIDACAO ---")
    print("Exemplos padrao (esperado None):", valida_parametros(foguete, planeta, alvo))
    print("Dentro do planeta (esperado erro):", valida_parametros(cria_foguete([10.0, 0.0], [0.0, 0.0]), planeta, alvo))
    print("Fora da caixa (esperado erro):", valida_parametros(cria_foguete([500.0, 0.0], [0.0, 0.0]), planeta, alvo))

    print("--- GRAVIDADE E MOTOR ---")
    f = cria_foguete([100.0, 0.0], [0.0, 0.0])
    print("Gravidade (esperado [-39.48 0]):", aceleracao_gravitacional(f, planeta))
    print("Motor (esperado [10 0]):", aplica_motor(f, 1, 0))
    print("Combustivel (esperado 99.75):", f["combustivel"])

    f = cria_foguete([100.0, 0.0], [0.0, 62.83])
    f["angulo"] = np.pi / 2
    movimenta_foguete(f, planeta, 1, 0)
    print("Motor + gravidade (esperado [-0.39 62.93]):", f["velocidade"])

    print("--- EVENTOS ---")
    print("Esperado voando:", verifica_eventos(cria_foguete([100.0, 0.0], [0.0, 0.0]), planeta, alvo))
    print("Esperado colisao:", verifica_eventos(cria_foguete([10.0, 0.0], [0.0, 0.0]), planeta, alvo))
    print("Esperado fora_da_caixa:", verifica_eventos(cria_foguete([500.0, 0.0], [0.0, 0.0]), planeta, alvo))
    print("Esperado alvo_atingido:", verifica_eventos(cria_foguete(alvo["posicao"], [0.0, 0.0]), planeta, alvo))

    f = cria_foguete([100.0, 0.0], [0.0, 0.0])
    f["combustivel"] = 0
    print("Esperado sem_combustivel:", verifica_eventos(f, planeta, alvo))

    print("--- PARTIDA (motor ligado por 2 s) ---")
    f = cria_foguete([100.0, 0.0], [0.0, 62.83])
    f["angulo"] = np.pi / 2
    for i in range(3000):
        if i < 200:
            acelerador = 1
        else:
            acelerador = 0

        estado = passo_simulacao(f, planeta, alvo, acelerador, 0)

        if (i + 1) % 100 == 0:
            print("%.1f s  combustivel %.1f%%  evento %s" % ((i + 1) * 0.01, estado["combustivel"], estado["evento"]))

        if estado["evento"] in ("colisao", "fora_da_caixa", "alvo_atingido"):
            print("Fim:", estado["evento"])
            break