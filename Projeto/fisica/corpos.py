import numpy as np

# funcao que cria um dicionario de planetas, usando sua posicao inicial, raio 
# e a calcula a constante mi, baseado na constante gravidade que esta no arquivo, corpos.py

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

# Variaveis / Chamadas

# exemplo padrao: planeta no centro, raio 30 mm e gravidade da Terra na escala do projeto (438,67 mm/s2)
# foguete a 100 mm do centro com a velocidade da orbita circular v = raiz(mi / r)
planeta = cria_planeta([0.0 , 0.0], 30, 438.67)
foguete = cria_foguete([100.0 , 0.0], velocidade=[0.0 , np.sqrt(planeta["mi"] / 100.0)])
alvo = cria_alvo([-100.0 , 0.0])

if __name__ == "__main__":
    print(foguete["posicao"])
    print(foguete["velocidade"])