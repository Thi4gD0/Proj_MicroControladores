# valores fixos da fisica (mesa 800 x 400 mm, passo de 0,01 s, motor, giro
# e combustivel) ficam direto nas funcoes do corpos.py e do simulacao.py
# aqui ficam so os valores que mudam na calibracao da cnc e do jogo ao vivo


# --Comunicacao Serial-- #
# endereco da porta do arduino
PORTA_SERIAL = "COM5"

# True imprime as mensagens no terminal em vez de enviar para a cnc
MODO_TESTE = False


# --cnc-- #
# tempo em seg que a cnc leva para fazer o homing sozinha
# depois que a conexao e aberta (o arduino reinicia e faz o homing)
ESPERA_HOMING = 10.0

# velocidade media da cnc em mm por segundo
VELOCIDADE_CNC = 50.0


# --Jogo ao vivo-- #
# passos da fisica a cada 0,1 s da interface: 10 = tempo real, 5 = camera lenta (metade da velocidade)
# a camera lenta deixa o foguete devagar o bastante para a cnc acompanhar a tela
PASSOS_POR_CICLO = 5

# a cada quantos ciclos de 0,1 s da interface um ponto vai para a cnc (5 = a cada 0,5 s)
CICLOS_POR_ENVIO = 5
