import numpy as np

# funcao que cria um dicionario de planeta, com sua posicao, raio
# e a constante mi = gravidade x raio ao quadrado

def cria_planeta(posicao, raio, gravidade):
    mi = gravidade * raio**2
    novo_planeta = {
        "posicao": np.array(posicao, dtype=float),
        "raio": raio,
        "mi": mi,
    }
    return novo_planeta

# funcao que cria um dicionario de foguete
# guarda so o que muda durante o jogo: comeca apontando para a direita (angulo 0)
# e com o tanque cheio, o combustivel fica em % (100 = cheio, 0 = vazio)

def cria_foguete(posicao, velocidade):
    novo_foguete = {
        "posicao": np.array(posicao, dtype=float),
        "velocidade": np.array(velocidade, dtype=float),
        "angulo": 0.0,
        "combustivel": 100.0,
    }
    return novo_foguete

# funcao que determina o ponto de chegada da nave, onde finaliza o trajeto

def cria_alvo(posicao):
    novo_alvo= {
        "posicao": np.array(posicao, dtype=float),
        "tolerancia": 20.0,
    }
    return novo_alvo
