# Projeto de Micro Controladores

# 🚀 Simulador de Órbita

> **Etapa atual:** Semana 5 — Entrega final (10/12)
> **Status:** 🟢 Física · 🟢 Interface com barras de parâmetros e até 2 planetas · 🟢 Jogo ao vivo na CNC (posição e ângulo do foguete)

Um jogo em que o jogador pilota um foguete entre planetas. A física calcula como o foguete se move sob a gravidade dos planetas e o empuxo do próprio motor, a interface mostra o jogo na tela e a CNC move um foguete impresso em 3D sobre a mesa com um eletroímã, ao mesmo tempo que a tela.

O simulador é voltado para **crianças**, por isso algumas simplificações foram escolhidas de propósito (planetas fixos, combustível sem peso, opções fixas nas barras).

---

## 🎯 Objetivos

**Semana 1 — Protótipo funcional** ✅
- [x] Modelo físico, unidades, gravidade e atualização do movimento.
- [x] Validação da órbita circular.

**Semana 2 — Evolução do protótipo** ✅
- [x] Criação de planeta, foguete e alvo a partir de parâmetros.
- [x] Motor (giro, empuxo e combustível) e eventos.
- [x] Função `passo_simulacao` e animação no matplotlib.

**Semana 3 — Integração inicial** ✅
- [x] Conversão das posições para as coordenadas da mesa da CNC.
- [x] Envio dos pontos pela Serial no formato `x;y;angulo`, sem confirmação, com o ritmo controlado pelo Python.
- [x] Teste da trajetória na CNC real.
- [x] Dimensões reais da área útil da CNC (800 × 400 mm, com o lado de 800 mm no eixo Y da CNC).

**Semana 4 — Integração com a interface e calibração** ✅
- [x] Botões do jogador como dois inteiros (`acelerador` e `giro`) na `passo_simulacao`, sem dicionário.
- [x] Homing passado para o código do Arduino (o Python não envia mais o `H`).
- [x] Interface e tela do jogo usando a `passo_simulacao`.
- [x] Até dois planetas por partida, escolhidos nas barras da interface.

**Semana 5 — Entrega (10/12)**
- [x] Jogo ao vivo na CNC, em câmera lenta para a CNC acompanhar a tela.
- [x] Ângulo do foguete enviado para a estrutura que gira o foguete na CNC.
- [x] Limpeza do código: arquivos de teste e funções que a interface não usa foram removidos.
- [ ] Vídeo da apresentação.

---

## 📐 Modelo físico

| Decisão | Escolha | Motivo |
|---|---|---|
| Dimensões | 2D (plano XY) | A mesa é vista de cima |
| Origem (0, 0) | Centro da mesa | Simplifica a física; a conversão para a CNC é feita no envio |
| Planetas | Fixos, 1 ou 2 por partida | São peças paradas na mesa |
| Foguete | Ponto (sem tamanho) | Simplifica o cálculo sem perder o comportamento |
| Nave | Sempre a mesma | Força, combustível e consumo são constantes |
| Combustível | Não tem peso | Funciona como uma barra de 100% a 0% |
| Gravidade | Atua o tempo todo | Mesmo sem apertar nada, o foguete é puxado pelos planetas |

### Unidades

A simulação trabalha em **milímetros e segundos**. A força usa **milinewtons**, pois com massa em kg a conta `a = F / m` sai direto em mm/s² (1 mN = 1 kg·mm/s²).

| Grandeza | Unidade | Grandeza | Unidade |
|---|---|---|---|
| Distância | mm | Massa | kg |
| Tempo | s | Força | mN |
| Velocidade | mm/s | Combustível | % (100 = cheio) |
| Aceleração e gravidade | mm/s² | Ângulo | rad (na CNC, graus) |
| μ (parâmetro gravitacional) | mm³/s² | | |

### Gravidade e parâmetro gravitacional (μ)

A física usa **μ = G · M**. A interface escolhe a **gravidade na superfície** (g) e o raio (R), e a conversão é feita na criação do planeta: `μ = g · R²`.

A Terra vale **300 mm/s²** na escala do projeto, e os outros planetas seguem a proporção da gravidade real: `g = 300 × valor real / 9,81`. Com a Terra de raio 30 mm:

```
μ = 270.000 mm³/s²      órbita a 100 mm: v ≈ 52 mm/s (uma volta em ≈ 12 s)      v escape a 100 mm ≈ 73,5 mm/s
```

Com dois planetas, a gravidade de cada um é calculada separadamente e as duas são somadas.

---

## 🧱 Estrutura

```
Projeto/
├── interface_grafica.py  # janela de comandos, barras, tela do jogo e CNC ao vivo
└── fisica/
    ├── __init__.py
    ├── config.py         # valores da calibração da CNC e do jogo ao vivo
    ├── corpos.py         # criação do planeta, do foguete e do alvo
    ├── simulacao.py      # gravidade, motor, eventos e passo da simulação
    └── cnc.py            # conversão de coordenadas e comunicação Serial com a CNC
```

### `config.py` — valores da calibração

Os valores fixos da física ficam direto nas funções (veja a tabela seguinte). No `config.py` ficam só os valores que mudam na calibração da CNC e do jogo ao vivo.

| Grupo | Constante | Valor | Unidade |
|---|---|---|---|
| Comunicação | `PORTA_SERIAL` | `"COM5"` (notebook do laboratório) | — |
| | `MODO_TESTE` | `False` na CNC, `True` para testar sem o Arduino | — |
| CNC | `ESPERA_HOMING` | 10.0 | s que a CNC leva para fazer o homing sozinha ao conectar |
| | `VELOCIDADE_CNC` | 50.0 | mm/s (usada para calcular a espera até a partida) |
| Jogo ao vivo | `PASSOS_POR_CICLO` | 5 | passos da física a cada 0,1 s da interface (10 = tempo real, 5 = câmera lenta para a CNC acompanhar) |
| | `CICLOS_POR_ENVIO` | 5 | ciclos de 0,1 s entre um ponto e outro para a CNC (5 = a cada 0,5 s) |

`MODO_TESTE = True` imprime as mensagens no terminal em vez de enviá-las pela Serial. Se a CNC não conectar, a interface passa sozinha para o modo de teste, e o jogo roda só na tela.

### Valores fixos direto nas funções

| Valor | Onde fica | O que é |
|---|---|---|
| 0,01 s | `movimenta_foguete` | Duração de cada passo da física |
| 800 × 400 mm | `dentro_do_limite` e `posicao_para_cnc` | Tamanho da mesa (de −400 a 400 no x e de −200 a 200 no y) |
| 25 mm/s² | `aplica_motor` | Aceleração do motor ligado (força 0,75 mN / massa 0,03 kg) |
| 0,20 % por passo | `aplica_motor` | Gasto de combustível com o motor ligado (20 % por segundo, o tanque dura 5 s) |
| 90° por segundo | `aplica_motor` | Velocidade do giro (π/2 × 0,01 a cada passo) |
| 0 rad e 100 % | `cria_foguete` | O foguete começa apontando para a direita e com o tanque cheio |
| 20 mm | `cria_alvo` | Tolerância do alvo |
| 9600 | `inicia_conexao` | Velocidade da Serial (bits/s) |

### `corpos.py` — criação dos corpos

| Função | Recebe | Devolve |
|---|---|---|
| `cria_planeta(posicao, raio, gravidade)` | Valores escolhidos nas barras | Planeta com `"posicao"`, `"raio"` e `"mi"` |
| `cria_foguete(posicao, velocidade)` | Condição de lançamento | Foguete com posição, velocidade, ângulo e combustível (em %, começa em 100) |
| `cria_alvo(posicao)` | Ponto de chegada | Alvo com `"posicao"` e `"tolerancia"` |

### `simulacao.py` — regras da simulação

| Função | O que faz | Retorno |
|---|---|---|
| `aceleracao_gravitacional(foguete, planeta)` | Puxão da gravidade de um planeta na posição atual | Vetor aceleração (mm/s²) |
| `movimenta_foguete(foguete, planetas, acelerador=0, giro=0)` | Avança um passo de 0,01 s somando a gravidade de cada planeta e o motor | O foguete atualizado |
| `aplica_motor(foguete, acelerador, giro)` | Atualiza o ângulo, gasta combustível e calcula o empuxo | Vetor aceleração do motor (mm/s²) |
| `passo_simulacao(foguete, planetas, alvo, acelerador=0, giro=0)` | Passo completo: movimento + eventos | Estado do foguete |
| `dentro_do_limite(posicao)` | Confere se a posição está dentro da mesa | `True` ou `False` |
| `verifica_eventos(foguete, planetas, alvo)` | Identifica o que está acontecendo | Nome do evento |

### `cnc.py` — comunicação com a CNC

| Função | O que faz | Retorno |
|---|---|---|
| `posicao_para_cnc(posicao)` | Converte a posição da física (origem no centro) para a mesa (origem no canto) | Vetor em mm, ou `None` se estiver fora da mesa |
| `angulo_para_cnc(angulo)` | Converte o ângulo da física (radianos) para graus, sem limitar a 0–360 | Ângulo em graus |
| `cria_mensagem(posicao_cnc, angulo_cnc)` | Monta o texto no formato combinado | `"x;y;angulo\n"` |
| `inicia_conexao()` | Abre a Serial e espera o Arduino reiniciar (5 s) e a CNC fazer o homing sozinha (`ESPERA_HOMING`) | A conexão, ou `None` em modo de teste |
| `envia_posicao(conexao, mensagem)` | Envia a mensagem pela Serial (em modo de teste, só imprime) | `True` |
| `finaliza_conexao(conexao)` | Fecha a Serial | — |

---

## 🎮 Interface e jogo (`interface_grafica.py`)

A interface tem duas janelas: a de **comandos** (botões COMEÇAR, CIMA, ESQUERDA e DIREITA, combustível e barras de parâmetros) e a do **Mini game**, que desenha a mesa de 800 × 400 mm em 600 × 300 pixels.

### Barras de parâmetros e 2º planeta

Antes de apertar COMEÇAR, o jogador monta o cenário com barras de opções fixas. O planeta 1 fica sempre no centro, o foguete começa parado no lado esquerdo (x = −350) e o alvo fica no lado direito (x = 350).

| Barra | Opções |
|---|---|
| Planeta (e 2º planeta) | Lua, Marte, Vênus, Terra, Saturno, Netuno, Júpiter (gravidade proporcional à real, Terra = 300 mm/s²) |
| Tamanho do planeta | 20, 25, 30, 35, 40 ou 50 mm de raio |
| Partida do foguete e alvo | y = 150, 100, 50, 0, −50, −100 ou −150 mm |
| Lugar do 2º planeta | esquerda, centro ou direita, alto ou baixo |

A caixa **Usar 2º planeta** liga as barras do segundo planeta. Fora do jogo, cada mudança redesenha o cenário na hora, com a cor e o nome de cada planeta. As opções foram escolhidas para que nenhuma combinação seja impossível: as 520.674 combinações foram testadas, e em todas o foguete e o alvo ficam fora dos planetas, os planetas não se encostam e tudo fica dentro da mesa.

### Como a interface usa a física

A cada 100 ms, o `checagem` chama a `roda_fisica`, que:

1. lê os botões e transforma em dois inteiros: `acelerador` (1 = CIMA apertado) e `giro` (−1 = ESQUERDA, 1 = DIREITA, 0 = nenhum);
2. chama a `passo_simulacao` `PASSOS_POR_CICLO` vezes (cada chamada avança 0,01 s);
3. desenha o foguete (laranja com o motor ligado), o rastro e o placar de combustível e tempo;
4. a cada `CICLOS_POR_ENVIO` ciclos, manda a posição e o ângulo para a CNC;
5. quando o `"evento"` deixa de ser `"voando"`, termina o jogo e mostra a mensagem (VOCÊ GANHOU!, BATEU NO PLANETA, SAIU DA MESA ou ACABOU O COMBUSTÍVEL).

### Entrada: `passo_simulacao(foguete, planetas, alvo, acelerador, giro)`

| Parâmetro | Tipo | Valores |
|---|---|---|
| `foguete` | dict | criado com `cria_foguete(posicao, velocidade)` |
| `planetas` | lista | 1 ou 2 planetas criados com `cria_planeta(posicao, raio, gravidade)` |
| `alvo` | dict | criado com `cria_alvo(posicao)` |
| `acelerador` | int | `1` = CIMA apertado (motor ligado) · `0` = motor desligado |
| `giro` | int | `-1` = ESQUERDA apertado · `1` = DIREITA apertado · `0` = nenhum dos dois |

### Saída: o `estado` (dict)

| Chave | Tipo | Significado |
|---|---|---|
| `"posicao"` | np.array `[x, y]` de float | mm, origem no centro da mesa |
| `"velocidade"` | np.array `[vx, vy]` de float | mm/s |
| `"angulo"` | float | rad, para onde o bico aponta (0 = direita, π/2 = cima) |
| `"combustivel"` | float | % de 0 a 100 |
| `"evento"` | str | `"voando"`, `"colisao"`, `"fora_da_caixa"`, `"alvo_atingido"` ou `"sem_combustivel"` |

### Exemplo

```python
from fisica.corpos import cria_planeta, cria_foguete, cria_alvo
from fisica.simulacao import passo_simulacao
from fisica.cnc import inicia_conexao, posicao_para_cnc, angulo_para_cnc, cria_mensagem, envia_posicao

planetas = [cria_planeta([0, 0], 30, 300.0)]      # Terra no centro, raio 30 mm
foguete = cria_foguete([-350, 0], [0, 0])          # parado no lado esquerdo
alvo = cria_alvo([350, 0])                         # no lado direito

conexao = inicia_conexao()

# a cada passo do jogo:
acelerador = 1     # CIMA apertado
giro = 0           # nem ESQUERDA nem DIREITA
estado = passo_simulacao(foguete, planetas, alvo, acelerador, giro)

# de tempos em tempos, a posição e o ângulo vão para a CNC
posicao_cnc = posicao_para_cnc(estado["posicao"])
if posicao_cnc is not None:
    envia_posicao(conexao, cria_mensagem(posicao_cnc, angulo_para_cnc(estado["angulo"])))
```

### Como o combustível funciona

A interface não mede tempo nem calcula combustível: ela só passa `acelerador = 1` enquanto CIMA estiver apertado. A física desconta em cada passo:

```
combustível (%) = máx(0, combustível − 0,20 · acelerador)
```

Segurar CIMA por 1 s de jogo (100 passos) gasta 20%, então o tanque dura 5 s de motor. Girar não gasta combustível. O valor é arredondado em 2 casas a cada passo, para não acumular erro de conta (90 fica 90.0, e não 89.99999999).

A física também protege os botões: qualquer `acelerador` maior que 0 vira 1 (senão 0), e o `giro` vira -1, 0 ou 1.

### CNC ao vivo

- **Conexão em paralelo:** a CNC conecta numa thread, para a janela não travar durante os 15 s do homing. Depois do homing, a CNC já leva o foguete até a partida, e o terminal mostra "CNC: pronta". O COMEÇAR só funciona depois disso.
- **Partida:** ao apertar COMEÇAR, a CNC leva o foguete até a partida escolhida, e a tela mostra uma contagem com o tempo calculado pela distância (`VELOCIDADE_CNC`) e mais 0,5 s de folga.
- **Câmera lenta:** com `PASSOS_POR_CICLO = 5`, o jogo anda na metade da velocidade, com os mesmos passos de 0,01 s e a mesma precisão. O foguete fica abaixo dos 50 mm/s da CNC, e a mesa acompanha a tela com no máximo uns 0,7 s de atraso.
- **Fim do jogo:** o último ponto também é enviado. Se o foguete saiu da mesa, a CNC vai até a borda por onde ele saiu (5 mm antes do limite).

---

## 🔌 Comunicação com a CNC (Serial)

**Conversão de coordenadas** (origem da CNC no canto da mesa):

```
x_cnc = y + 200        y_cnc = x + 400
```

No jogo a mesa fica deitada (800 × 400 mm), mas o lado de 800 mm da CNC é o eixo Y. Por isso o x do jogo vai para o Y da CNC e o y do jogo vai para o X da CNC.

| Posição na física | Posição na mesa |
|---|---|
| (0, 0) — centro | (200, 400) — centro da mesa |
| (100, 0) | (200, 500) |
| (−100, 0) | (200, 300) |
| (500, 0) — fora da mesa | `None` (não é enviado) |

**Protocolo:**

| Item | Definição |
|---|---|
| Mensagem | `x;y;angulo\n` — posição na mesa (mm, 2 casas decimais) e ângulo do foguete (graus, 1 casa decimal). Ex.: `300.00;400.00;90.0` |
| Ângulo | 0° = bico apontando para a direita da tela, crescendo no sentido anti-horário. É absoluto e acumulado (pode passar de 360 ou ser negativo), para o motor girar sempre pelo caminho curto |
| Baud rate | 9600, igual nos dois lados |
| Homing | Feito pelo **código do Arduino**, sozinho, quando a conexão é aberta (o Arduino reinicia). O Python só espera `5 s + ESPERA_HOMING` |
| Ritmo | Um ponto a cada `CICLOS_POR_ENVIO` ciclos de 0,1 s (0,5 s), no ritmo do jogo |
| Confirmação | Não há. O Arduino guarda os pontos na fila e executa um de cada vez |
| Segurança | Posições fora da mesa não são enviadas |

A sintaxe da Serial segue o padrão da disciplina (`from serial import Serial` e `write(texto.encode("UTF-8"))`).

---

## ⚙️ Como o movimento é calculado

```
a_gravidade = soma de −μ · r / |r|³ para cada planeta     r = posição do foguete − posição do planeta
a_motor     = 25 · acelerador · (cos θ, sen θ)
combustível = máx(0, combustível − 0,20 · acelerador)      (em %)

a = a_gravidade + a_motor
v = v + a · 0,01        (primeiro a velocidade)
x = x + v · 0,01        (depois a posição, com a velocidade nova — Euler semi-implícito)
```

A gravidade é calculada em **todos** os passos, com ou sem botão apertado. Ela enfraquece com o quadrado da distância: longe do planeta o puxão é pequeno e o foguete parece andar reto; perto, a curva fica forte. Com passos de 0,01 s, o erro da trajetória depois de 5 s de órbita fica em cerca de 1,2 mm.

---

## ▶️ Como executar

Sempre a partir da pasta `Projeto`:

```bash
# ativar o ambiente
source ../.venv/bin/activate          # Codespaces (Linux)
..\.venv\Scripts\Activate.ps1         # Windows (PowerShell)

pip install -r ../requirements.txt    # numpy e pyserial (o Tkinter já vem com o Python)

python interface_grafica.py
```

**Para usar a CNC real:** rodar no computador com o Arduino conectado (o Codespaces não acessa portas USB nem abre janelas), definir a `PORTA_SERIAL` e deixar `MODO_TESTE = False`. O Arduino deve usar `Serial.begin(9600)`, aceitar `x;y;angulo` (mm e graus) e fazer o homing sozinho ao ligar. Sem a CNC, a interface roda só na tela e mostra as mensagens no terminal.

---

## ⚠️ Limitações e pendências

- No máximo dois planetas por partida.
- Sem confirmação do Arduino: o Python não sabe se um ponto se perdeu. Se os pontos chegarem rápido demais, a fila do Arduino transborda e a trajetória sai deformada.
- Perto de planetas fortes, como Júpiter, o foguete ainda pode passar da velocidade da CNC, mesmo em câmera lenta. Se isso acontecer, dá para baixar o `PASSOS_POR_CICLO` para 4.
- O tanque dura 5 s de motor, e o jogo termina quando ele acaba.
- `VELOCIDADE_CNC` e `ESPERA_HOMING` são estimativas; podem ser ajustadas medindo na CNC real.
- A massa do foguete é provisória até a peça impressa ser pesada.

---

## 📚 Referências

- Leis de Newton, Lei da Gravitação Universal e 3ª Lei de Kepler.
- NASA JPL — *Basics of Space Flight*.
- NASA — *Planetary Fact Sheet* (gravidade dos planetas).
- Documentação do NumPy, do Tkinter e do PySerial.
- Material da disciplina ENG1419 (Serial no Arduino e PySerial).
