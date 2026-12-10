# Projeto de Micro Controladores

# 🚀 Simulador de Órbita — Módulo de Simulação Física

> **Etapa atual:** Semana 4 — Integração e calibração (entrega em 03/12)
> **Status:** 🟢 Física, comunicação com a CNC e teste de jogo prontos · 🟢 Trajetória testada na CNC real · 🟢 `passo_simulacao` pronta para a interface · 🟡 Interface e gráficos do jogo (colega) e calibração final

Este módulo é o "cérebro físico" do simulador: ele calcula como o foguete se move sob a gravidade de um planeta e o empuxo do próprio motor, e envia a trajetória para a CNC, que move o foguete sobre a mesa com um eletroímã. A interface gráfica é feita pelo colega do grupo: ela chama a `passo_simulacao` com os botões apertados e desenha o jogo, e a CNC anda junto com o jogo.

O simulador é voltado para **crianças**, por isso algumas simplificações foram escolhidas de propósito (planetas fixos, combustível sem peso).

---

## 🎯 Objetivos

**Semana 1 — Protótipo funcional** ✅
- [x] Modelo físico, unidades, gravidade e atualização do movimento.
- [x] Validação da órbita circular.

**Semana 2 — Evolução do protótipo** ✅
- [x] Criação de planeta, foguete e alvo a partir de parâmetros, com validação.
- [x] Motor (giro, empuxo e combustível) e eventos.
- [x] Função `passo_simulacao` e animação no matplotlib.

**Semana 3 — Integração inicial** ✅
- [x] Conversão das posições para as coordenadas da mesa da CNC.
- [x] Envio dos pontos pela Serial no formato `x;y;angulo`, sem confirmação, com o ritmo controlado pelo Python.
- [x] Função `executa_na_cnc` e teste da trajetória na CNC real.
- [x] Dimensões reais da área útil da CNC (800 × 400 mm, com o lado de 800 mm no eixo X da CNC).
- [x] Teste de jogo com comandos do jogador e GIFs (`teste_jogada.py`).

**Semana 4 — Integração com a interface e calibração**
- [x] Botões do jogador como dois inteiros (`acelerador` e `giro`) na `passo_simulacao`, sem dicionário.
- [x] Homing passado para o código do Arduino (o Python não envia mais o `H`).
- [x] Passos maiores para a CNC (`PASSOS_POR_ENVIO = 50`) e esperas calculadas pela distância.
- [ ] Interface e gráficos do jogo usando a `passo_simulacao` (colega da interface).
- [ ] Calibrar `VELOCIDADE_CNC`, `ESPERA_HOMING` e `INTERVALO_ENVIO` com a CNC real.
- [ ] Testar o eletroímã e o foguete impresso em 3D.
- [x] Até dois planetas por partida, escolhidos nas barras da interface.
- [ ] Testes com pytest (se der tempo).

**Semana 5 — Entrega (10/12)**
- [ ] Testes finais, code freeze (07/12), vídeo e README final.

---

## 📐 Modelo físico

| Decisão | Escolha | Motivo |
|---|---|---|
| Dimensões | 2D (plano XY) | A mesa é vista de cima |
| Origem (0, 0) | Centro da caixa | Simplifica a física; a conversão para a CNC é feita no envio |
| Planetas | Fixos | São peças físicas paradas na caixa |
| Foguete | Ponto (sem tamanho) | Simplifica o cálculo sem perder o comportamento |
| Nave | Sempre a mesma | Massa, força, combustível e consumo são constantes |
| Combustível | Não tem peso | Funciona como uma barra de 100% a 0% |
| Gravidade | Atua o tempo todo | Mesmo sem apertar nada, o foguete é puxado pelo planeta |

### Unidades

A simulação trabalha em **milímetros e segundos**. A força usa **milinewtons**, pois com massa em kg a conta `a = F / m` sai direto em mm/s² (1 mN = 1 kg·mm/s²).

| Grandeza | Unidade | Grandeza | Unidade |
|---|---|---|---|
| Distância | mm | Massa | kg |
| Tempo | s | Força | mN |
| Velocidade | mm/s | Combustível | L |
| Aceleração e gravidade | mm/s² | Consumo | L/s |
| μ (parâmetro gravitacional) | mm³/s² | Ângulo | rad |

### Gravidade e parâmetro gravitacional (μ)

A física usa **μ = G · M**. O usuário escolhe a **gravidade na superfície** (g), e a conversão é feita na criação do planeta: `μ = g · R²`.

O planeta padrão (Terra) foi escolhido para que uma órbita de raio 100 mm leve 10 s:

```
μ ≈ 394.800 mm³/s²      g ≈ 438,67 mm/s²      v orbital ≈ 62,83 mm/s      v escape ≈ 88,8 mm/s
```

A gravidade do `cria_planeta` está na escala do projeto (mm/s²). Para usar um valor em **m/s²** (Terra 9,8, Marte 3,7, Lua 1,6, Júpiter 24,8), basta converter: `g = 438,67 × valor / 9,81`.

---

## 🧱 Estrutura

```
Projeto/
├── execucao_da_cnc.py    # executa uma trajetória sem motor e envia para a CNC
├── teste_jogada.py       # teste de jogo: missões, comandos do jogador e GIFs
├── validacao.py          # validação da órbita circular
├── gif matplot/          # GIFs gerados pelo teste_jogada.py
└── fisica/
    ├── __init__.py
    ├── config.py         # valores da calibração da CNC e dos testes
    ├── corpos.py         # criação do planeta, do foguete e do alvo
    ├── simulacao.py      # gravidade, motor, validação, eventos e passo da simulação
    └── cnc.py            # conversão de coordenadas e comunicação Serial com a CNC
```

### `config.py` — valores da calibração

Os valores fixos da física ficam direto nas funções (veja a tabela seguinte). No `config.py` ficam só os valores que mudam na calibração da CNC e dos testes.

| Grupo | Constante | Valor | Unidade |
|---|---|---|---|
| Animação | `PASSOS_POR_QUADROS` | 10 | passos (0,1 s por quadro) |
| Comunicação | `PORTA_SERIAL` | `"COM5"` (notebook do laboratório) | — |
| | `MODO_TESTE` | `True` no repositório, `False` na CNC | — |
| | `PASSOS_POR_ENVIO` | 50 | passos (um ponto a cada 0,5 s de simulação) |
| | `INTERVALO_ENVIO` | 0.6 | s entre um ponto e outro (`execucao_da_cnc` e `teste_jogada`) |
| | `ESPERA_INICIAL` | 5.0 | s para a CNC chegar ao primeiro ponto (`execucao_da_cnc`) |
| CNC | `ESPERA_HOMING` | 10.0 | s que a CNC leva para fazer o homing sozinha ao conectar |
| | `VELOCIDADE_CNC` | 50.0 | mm/s (usada para calcular as esperas pela distância) |
| Jogo ao vivo | `PASSOS_POR_CICLO` | 5 | passos da física a cada 0,1 s da interface (10 = tempo real, 5 = câmera lenta para a CNC acompanhar) |
| | `CICLOS_POR_ENVIO` | 5 | ciclos de 0,1 s entre um ponto e outro para a CNC (5 = a cada 0,5 s) |

### Valores fixos direto nas funções

| Valor | Onde fica | O que é |
|---|---|---|
| 0,01 s | `movimenta_foguete` | Duração de cada passo da física |
| 800 × 400 mm | `dentro_do_limite` e `posicao_para_cnc` | Tamanho da mesa (de −400 a 400 no x e de −200 a 200 no y) |
| 10 mm/s² | `aplica_motor` | Aceleração do motor ligado (força 0,3 mN / massa 0,03 kg) |
| 0,25 % por passo | `aplica_motor` | Gasto de combustível com o motor ligado (25 % por segundo, o tanque dura 4 s) |
| 90° por segundo | `aplica_motor` | Velocidade do giro (π/2 × 0,01 a cada passo) |
| 0 rad e 100 % | `cria_foguete` | O foguete começa apontando para a direita e com o tanque cheio |
| 20 mm | `cria_alvo` | Tolerância do alvo |
| 9600 | `inicia_conexao` | Velocidade da Serial (bits/s) |
| raio 30 mm, g 438,67 mm/s², foguete em (100, 0) | `corpos.py` | Planeta e foguete de exemplo |

`MODO_TESTE = True` imprime as mensagens no terminal em vez de enviá-las pela Serial, permitindo testar todo o fluxo sem o Arduino.

### `corpos.py` — criação dos corpos

| Função | Recebe | Devolve |
|---|---|---|
| `cria_planeta(posicao, raio, gravidade)` | Valores escolhidos pelo usuário | Planeta com `"posicao"`, `"raio"` e `"mi"` |
| `cria_foguete(posicao, velocidade)` | Condição de lançamento | Foguete com posição, velocidade, ângulo e combustível (em %, começa em 100) |
| `cria_alvo(posicao)` | Ponto de chegada | Alvo com `"posicao"` e `"tolerancia"` |

### `simulacao.py` — regras da simulação

| Função | O que faz | Retorno |
|---|---|---|
| `aceleracao_gravitacional(foguete, planeta)` | Puxão da gravidade na posição atual | Vetor aceleração (mm/s²) |
| `aplica_motor(foguete, acelerador, giro)` | Atualiza o ângulo, gasta combustível e calcula o empuxo | Vetor aceleração do motor (mm/s²) |
| `lista_de_planetas(planetas)` | Aceita um planeta só ou uma lista com até 2 | Sempre uma lista |
| `movimenta_foguete(foguete, planetas, acelerador=0, giro=0)` | Avança um passo de 0,01 s somando a gravidade de cada planeta e o motor | O foguete atualizado |
| `dentro_do_limite(posicao)` | Confere se a posição está dentro da caixa | `True` ou `False` |
| `valida_parametros(foguete, planetas, alvo)` | Recusa parâmetros impossíveis | Mensagem de erro ou `None` |
| `verifica_eventos(foguete, planetas, alvo)` | Identifica o que está acontecendo | Nome do evento |
| `passo_simulacao(foguete, planetas, alvo, acelerador=0, giro=0)` | Passo completo: movimento + eventos | Estado do foguete |

### `cnc.py` — comunicação com a CNC

| Função | O que faz | Retorno |
|---|---|---|
| `posicao_para_cnc(posicao)` | Converte a posição da física (origem no centro) para a mesa (origem no canto) | Vetor em mm, ou `None` se estiver fora da caixa |
| `angulo_para_cnc(angulo)` | Converte o ângulo da física (radianos) para graus, sem limitar a 0–360 | Ângulo em graus |
| `cria_mensagem(posicao_cnc, angulo_cnc)` | Monta o texto no formato combinado | `"x;y;angulo\n"` |
| `inicia_conexao()` | Abre a Serial e espera o Arduino reiniciar (5 s) e a CNC fazer o homing sozinha (`ESPERA_HOMING`) | A conexão, ou `None` em modo de teste |
| `envia_posicao(conexao, mensagem, espera=INTERVALO_ENVIO)` | Envia a mensagem e espera `espera` segundos (no jogo ao vivo, usar `espera=0`) | `True` |
| `finaliza_conexao(conexao)` | Fecha a Serial | — |

### `execucao_da_cnc.py` — trajetória sem motor na mesa

**`executa_na_cnc(foguete, planeta, alvo)`** valida os parâmetros, abre a conexão e roda a simulação com o motor desligado. A cada `PASSOS_POR_ENVIO` passos, converte a posição, monta a mensagem e envia para a CNC. Para quando a partida termina ou quando uma posição sairia da mesa, envia o último ponto e espera a CNC terminar antes de fechar a conexão. Devolve o evento final, ou a mensagem de erro da validação.

O bloco de teste roda cinco cenários seguidos, com uma pausa entre eles para marcar o alvo na mesa:

| Cenário | Foguete (posição; velocidade) | Alvo | Resultado |
|---|---|---|---|
| Órbita grande | (0, 180); (46,83, 0) | (0, −180) | `alvo_atingido` |
| Elipse longa | (−60, 0); (0, 106) | (340, 0) | `alvo_atingido` |
| Queda do canto | (350, 150); (0, −10) | (−350, −150) | `colisao` |
| Fuga lateral | (−350, 180); (40, 0) | (300, −150) | `fora_da_caixa` |
| Parâmetro inválido | (0, 10); (0, 0) | (0, −100) | Mensagem de erro, sem mover a CNC |

---

## 🎮 Como a interface usa a física

A interface é do colega do grupo. Ele mesmo chama a `passo_simulacao` com os botões que estão apertados e usa o `estado` que ela devolve para desenhar o jogo. Os botões entram como **dois números inteiros**, sem nenhum dicionário.

### Entrada: `passo_simulacao(foguete, planetas, alvo, acelerador, giro)`

| Parâmetro | Tipo | Valores |
|---|---|---|
| `foguete` | dict | criado com `cria_foguete(posicao, velocidade)` |
| `planetas` | dict ou lista | um planeta criado com `cria_planeta(posicao, raio, gravidade)`, ou uma lista com até 2 |
| `alvo` | dict | criado com `cria_alvo(posicao)` |
| `acelerador` | int | `1` = CIMA apertado (motor ligado) · `0` = motor desligado |
| `giro` | int | `-1` = ESQUERDA apertado · `1` = DIREITA apertado · `0` = nenhum dos dois |

Cada chamada avança 0,01 s. Para o jogo andar em tempo real, são 100 chamadas por segundo (por exemplo, 10 chamadas a cada 100 ms).

### Saída: o `estado` (dict)

| Chave | Tipo | Significado |
|---|---|---|
| `"posicao"` | np.array `[x, y]` de float | mm, origem no centro da mesa |
| `"velocidade"` | np.array `[vx, vy]` de float | mm/s |
| `"angulo"` | float | rad, para onde o bico aponta (0 = direita, π/2 = cima) |
| `"combustivel"` | float | % de 0 a 100 |
| `"evento"` | str | `"voando"`, `"colisao"`, `"fora_da_caixa"`, `"alvo_atingido"` ou `"sem_combustivel"` |

Quem decide quando o jogo acaba é a interface, olhando o `"evento"`.

### Exemplo

```python
from fisica.corpos import cria_planeta, cria_foguete, cria_alvo
from fisica.simulacao import valida_parametros, passo_simulacao
from fisica.cnc import inicia_conexao, posicao_para_cnc, angulo_para_cnc, cria_mensagem, envia_posicao
from fisica.config import PASSOS_POR_ENVIO

planeta = cria_planeta([0, 0], 30, 438.67)
foguete = cria_foguete([-350, 150], [0, 0])
alvo = cria_alvo([300, -150])
erro = valida_parametros(foguete, planeta, alvo)   # None = tudo certo, ou uma str com o erro

conexao = inicia_conexao()
passo = 0

# a cada passo do jogo:
acelerador = 1     # CIMA apertado
giro = 0           # nem ESQUERDA nem DIREITA
estado = passo_simulacao(foguete, planeta, alvo, acelerador, giro)
passo = passo + 1

# a cada PASSOS_POR_ENVIO passos, a posição vai para a CNC
if passo % PASSOS_POR_ENVIO == 0:
    posicao_cnc = posicao_para_cnc(estado["posicao"])
    if posicao_cnc is not None:
        envia_posicao(conexao, cria_mensagem(posicao_cnc, angulo_para_cnc(estado["angulo"])), espera=0)
```

### Como o combustível funciona
A interface não mede tempo nem calcula combustível: ela só passa `acelerador = 1` enquanto CIMA estiver apertado. A física desconta em cada passo:

```
combustível (%) = máx(0, combustível − 0,25 · acelerador)
```

O foguete já guarda o combustível em %, de 100 a 0. Segurar CIMA por 1 s (100 passos) gasta 25%. Girar não gasta combustível. O valor é arredondado em 2 casas a cada passo, para não acumular erro de conta (90 fica 90.0, e não 89.99999999).

A física também protege os botões: qualquer `acelerador` maior que 0 vira 1 (senão 0), e o `giro` vira -1, 0 ou 1.

### Barras de parâmetros e 2º planeta

Antes de apertar COMEÇAR, o jogador monta o cenário com barras de opções fixas, na janela da interface. O planeta 1 fica sempre no centro, o foguete começa parado no lado esquerdo (x = −350) e o alvo fica no lado direito (x = 350).

| Barra | Opções |
|---|---|
| Planeta (e 2º planeta) | Lua, Marte, Vênus, Terra, Saturno, Netuno, Júpiter (gravidade proporcional à real, Terra = 300 mm/s²) |
| Tamanho do planeta | 20, 25, 30, 35, 40 ou 50 mm de raio |
| Partida do foguete e alvo | y = 150, 100, 50, 0, −50, −100 ou −150 mm |
| Lugar do 2º planeta | esquerda, centro ou direita, alto ou baixo |

A caixa **Usar 2º planeta** liga as barras do segundo planeta. Fora do jogo, cada mudança redesenha o cenário na hora. Todas as 520.674 combinações das barras passam na `valida_parametros`.

---

## 🕹️ Teste de jogo (`teste_jogada.py`)

Simula uma pessoa jogando, sem a interface. Cada missão tem um **roteiro de botões** (`(inicio, fim, botao)`), e a função `botoes_do_jogador` transforma os botões apertados em cada instante no `acelerador` e no `giro` da física. A cada passo a física é calculada, a cada `PASSOS_POR_ENVIO` passos a posição vai para a CNC, e o GIF de cada missão é gerado em paralelo (em outro processo) na pasta `gif matplot/`.

As missões usam a mesa inteira e **gravidade real em proporção** (Terra 9,81, Lua 1,62 e Júpiter 24,79 m/s²). Entre uma missão e outra, a CNC vai direto do fim da anterior até a partida da próxima, com a espera calculada pela distância (`VELOCIDADE_CNC`).

| Missão | Roteiro do jogador | Resultado | Combustível no fim |
|---|---|---|---|
| Júpiter: estilingue até o canto da direita | DIREITA por 0,76 s, CIMA por 0,5 s | `alvo_atingido` em 12,9 s | 87,5% |
| Terra: estilingue para o outro lado | DIREITA por 1,25 s, CIMA por 0,5 s | `alvo_atingido` em 14,2 s | 87,5% |
| Terra: volta larga ao redor do planeta | Só gira | `alvo_atingido` em 18,4 s | 100% |
| Lua (erro): foi direto sem desviar | Nenhum botão | `colisao` em 11,8 s | 100% |
| Terra (erro): freou demais no estilingue | CIMA por 2,5 s | `fora_da_caixa` em 16,6 s | 37,5% |

---

## 🔌 Comunicação com a CNC (Serial)

**Conversão de coordenadas** (origem da CNC no canto da mesa):

```
x_cnc = 400 + x        y_cnc = 200 − y
```

A mesa tem 800 × 400 mm e o lado de 800 mm é o eixo X da CNC, então o x do jogo é o X da CNC e o y do jogo é o Y da CNC. Soma a metade da mesa para a origem ir do centro para o canto, e o y entra com o sinal trocado porque o Y da CNC cresce para baixo da mesa, ao contrário do jogo.

| Posição na física | Posição na mesa |
|---|---|
| (0, 0) — centro | (400, 200) — centro da mesa |
| (100, 0) | (500, 200) |
| (−100, 0) | (300, 200) |
| (500, 0) — fora da caixa | `None` (não é enviado) |

**Protocolo:**

| Item | Definição |
|---|---|
| Mensagem | `x;y;angulo\n` — posição na mesa (mm, 2 casas decimais) e ângulo do foguete (graus, 1 casa decimal). Ex.: `300.00;400.00;90.0` |
| Ângulo | 0° = bico apontando para o X crescente da CNC (direita da tela), crescendo no sentido anti-horário. É absoluto e acumulado (pode passar de 360 ou ser negativo), para o motor girar sempre pelo caminho curto |
| Baud rate | 9600, igual nos dois lados |
| Homing | Feito pelo **código do Arduino**, sozinho, quando a conexão é aberta (o Arduino reinicia). O Python só espera `5 s + ESPERA_HOMING` |
| Ritmo | Um ponto a cada `PASSOS_POR_ENVIO` passos. Na `execucao_da_cnc` e no `teste_jogada`, com `INTERVALO_ENVIO` entre os envios; no jogo ao vivo, com `espera=0`, no ritmo do jogo |
| Confirmação | Não há. O Arduino guarda os pontos na fila (cerca de 4) e executa um de cada vez |
| Segurança | Posições fora da mesa não são enviadas |

A sintaxe da Serial segue o padrão da disciplina (`from serial import Serial` e `write(texto.encode("UTF-8"))`).

---

## ⚙️ Como o movimento é calculado

```
a_gravidade = −μ · r / |r|³              r = posição do foguete − posição do planeta
a_motor     = 10 · acelerador · (cos θ, sen θ)
combustível = máx(0, combustível − 0,25 · acelerador)   (em %)

a = a_gravidade + a_motor
v = v + a · 0,01        (primeiro a velocidade)
x = x + v · 0,01        (depois a posição, com a velocidade nova — Euler semi-implícito)
```

A gravidade é calculada em **todos** os passos, com ou sem botão apertado. Ela enfraquece com o quadrado da distância: longe do planeta o puxão é pequeno e o foguete parece andar reto; perto, a curva fica forte.

---

## ✅ Validação

### Órbita circular (`validacao.py`)

Foguete em (100, 0) mm com velocidade (0; 62,83) mm/s, sem motor, durante 30 s (3 voltas):

| Tempo (s) | 3 | 6 | 9 | 12 | 15 | 18 | 21 | 24 | 27 | 30 |
|---|---|---|---|---|---|---|---|---|---|---|
| Distância (mm) | 99,70 | 100,19 | 100,18 | 99,70 | 100,01 | 100,30 | 99,82 | 99,82 | 100,30 | 100,00 |

A distância oscilou ±0,3% sem tendência: a órbita é estável.

### Testes

| Arquivo | Testes | Resultado |
|---|---|---|
| `simulacao.py` | Validação, gravidade, motor, motor + gravidade e eventos | ✅ |
| `cnc.py` | Conversão de posições (incluindo fora da mesa) e envio de pontos | ✅ Modo de teste e CNC real |
| `execucao_da_cnc.py` | Cinco cenários (dois alvos, colisão, fuga e parâmetro inválido) | ✅ Modo de teste e CNC real |
| `teste_jogada.py` | Cinco missões com comandos do jogador e GIFs | ✅ Modo de teste |

---

## ▶️ Como executar

Todos os arquivos são executados com `python -m`, **sempre a partir da pasta `Projeto`** e **sem** o `.py` no nome. Arquivos dentro de `fisica/` levam o prefixo `fisica.`.

```bash
# ativar o ambiente
source ../.venv/bin/activate          # Codespaces (Linux)
..\.venv\Scripts\Activate.ps1         # Windows (PowerShell)

pip install -r ../requirements.txt    # numpy, matplotlib, pillow e pyserial

python -m fisica.simulacao            # testes da física
python -m fisica.cnc                  # testes da conversão e do envio
python -m validacao                   # validação da órbita circular
python -m execucao_da_cnc             # cinco cenários enviados para a CNC
python -m teste_jogada                # teste de jogo com missões e GIFs
```

**Para usar a CNC real:** rodar no computador com o Arduino conectado (o Codespaces não acessa portas USB), definir a `PORTA_SERIAL` e mudar `MODO_TESTE` para `False`. O Arduino deve usar `Serial.begin(9600)`, aceitar `x;y;angulo` (mm e graus) e fazer o homing sozinho ao ligar. Antes de fazer o commit, voltar o `MODO_TESTE` para `True`.

---

## ⚠️ Limitações e pendências

- No máximo dois planetas por partida.
- Oscilação numérica de ~0,3% na distância da órbita, causada pelo passo de tempo.
- Sem confirmação do Arduino: o Python não sabe se um ponto se perdeu. Se os pontos chegarem rápido demais, a fila do Arduino transborda e a trajetória sai deformada.
- No jogo ao vivo, o jogo roda em câmera lenta (`PASSOS_POR_CICLO = 5`) para a CNC acompanhar. Perto de planetas fortes, como Júpiter, o foguete ainda pode passar da velocidade da CNC.
- O tanque de 20 L dura só 4 s de motor, e o jogo termina quando ele acaba.
- `VELOCIDADE_CNC` e `ESPERA_HOMING` ainda são estimativas; precisam ser medidas na CNC real.
- A interface e os gráficos do jogo estão com o colega da interface.
- A massa do foguete é provisória até a peça impressa ser pesada.

---

## 📚 Referências

- Leis de Newton, Lei da Gravitação Universal e 3ª Lei de Kepler.
- NASA JPL — *Basics of Space Flight*.
- NASA — *Planetary Fact Sheet* (gravidade dos planetas).
- Documentação do NumPy, do Matplotlib, do Tkinter e do PySerial.
- Material da disciplina ENG1419 (Serial no Arduino e PySerial).