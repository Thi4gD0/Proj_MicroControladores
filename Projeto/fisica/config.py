# valores fixos da fisica (mesa 800 x 400 mm, passo de 0,01 s, motor, giro,
# combustivel e corpos de exemplo) ficam direto nas funcoes do corpos.py e do simulacao.py
# aqui ficam so os valores que mudam na calibracao da cnc e dos testes


# --Animacao-- #
# passos da fisica por quadro do gif (10 passos = 0,1 s)
PASSOS_POR_QUADROS = 10


# --Comunicacao Serial-- #
# endereco da porta do arduino
PORTA_SERIAL = "COM5"

# Liga ou desliga os teste
MODO_TESTE = False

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


# --Jogo ao vivo-- #
# passos da fisica a cada 0,1 s da interface: 10 = tempo real, 5 = camera lenta (metade da velocidade)
# a camera lenta deixa o foguete devagar o bastante para a cnc acompanhar a tela
PASSOS_POR_CICLO = 5

# a cada quantos ciclos de 0,1 s da interface um ponto vai para a cnc (5 = a cada 0,5 s)
CICLOS_POR_ENVIO = 5
