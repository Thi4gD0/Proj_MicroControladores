# Projeto de Micro Controladores

# 🚀 Simulador de Órbita — Módulo de Simulação Física

> **Etapa atual:** Semana 4 — Integração e calibração (entrega em 03/12)
> **Status:** 🟢 Física, comunicação com a CNC e teste de jogo prontos · 🟢 Trajetória testada na CNC real · 🟢 Interface integrada à física e à CNC · 🟡 Animação ao vivo no matplotlib (colega da interface) e calibração final

Este módulo é o "cérebro físico" do simulador: ele calcula como o foguete se move sob a gravidade de um planeta e o empuxo do próprio motor, e envia a trajetória para a CNC, que move o foguete sobre a mesa com um eletroímã. Na interface gráfica, a pessoa escolhe o planeta, o alvo e a partida, e depois controla o foguete em tempo real com os botões.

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
- [x] Envio dos pontos pela Serial no formato `x;y`, sem confirmação, com o ritmo controlado pelo Python.
- [x] Função `executa_na_cnc` e teste da trajetória na CNC real.
- [x] Dimensões reais da área útil da CNC (400 × 800 mm).
- [x] Teste de jogo com comandos do jogador e GIFs (`teste_jogada.py`).

**Semana 4 — Integração com a interface e calibração**
- [x] Interface gráfica ligada à física e à CNC: barras de parâmetros antes do jogo e botões em tempo real.
- [x] Homing passado para o código do Arduino (o Python não envia mais o `H`).
- [x] Passos maiores para a CNC (`PASSOS_POR_ENVIO = 50`) e esperas calculadas pela distância.
- [ ] Animação ao vivo no matplotlib dentro da interface (colega da interface).
- [ ] Calibrar `VELOCIDADE_CNC`, `ESPERA_HOMING` e `INTERVALO_ENVIO` com a CNC real.
- [ ] Testar o eletroímã e o foguete impresso em 3D.
- [ ] Dois planetas e testes com pytest (se der tempo).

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

Na interface, a gravidade é escolhida em **m/s²** (Terra 9,8, Marte 3,7, Lua 1,6, Júpiter 24,8) e convertida para a escala do projeto: `g = GRAVIDADE_PLANETA × valor / 9,81`.

---

## 🧱 Estrutura

```
Projeto/
├── interface.py          # interface gráfica (Tkinter) ligada à física e à CNC
├── execucao_da_cnc.py    # executa uma trajetória sem motor e envia para a CNC
├── teste_jogada.py       # teste de jogo: missões, comandos do jogador e GIFs
├── validacao.py          # validação da órbita circular
├── gif matplot/          # GIFs gerados pelo teste_jogada.py
└── fisica/
    ├── __init__.py
    ├── config.py         # constantes do modelo + velocidade_orbital()
    ├── corpos.py         # criação do planeta, do foguete e do alvo
    ├── simulacao.py      # gravidade, motor, validação, eventos e passo da simulação
    └── cnc.py            # conversão de coordenadas e comunicação Serial com a CNC
```

### `config.py` — constantes

| Grupo | Constante | Valor | Unidade |
|---|---|---|---|
| Planeta | `POSICAO_PLANETA` | (0.0, 0.0) | mm |
| | `RAIO_PLANETA` | 30 | mm |
| | `GRAVIDADE_PLANETA` | 438.67 | mm/s² |
| Simulação | `DELTA_T` | 0.01 | s |
| Caixa (área útil da CNC) | `LARGURA_CAIXA` (eixo x) | 400.0 | mm |
| | `ALTURA_CAIXA` (eixo y) | 800.0 | mm |
| Nave | `MASSA_FOGUETE` | 0.03 | kg |
| | `FORCA_MAX` | 0.3 | mN |
| | `COMBUSTIVEL_MAX` | 20.0 | L |
| | `CONSUMO_MAX` | 5.0 | L/s (o tanque dura 4 s de motor) |
| | `VELOCIDADE_GIRO` | π/2 | rad/s (90° por segundo) |
| Lançamento | `POSICAO_INICIAL` / `ANGULO_INICIAL` | (100.0, 0.0) / 0.0 | mm / rad |
| Alvo | `TOLERANCIA_ALVO` | 20.0 | mm |
| Animação | `PASSOS_POR_QUADROS` | 10 | passos (0,1 s por quadro) |
| Comunicação | `PORTA_SERIAL` | `"COM5"` (notebook do laboratório) | — |
| | `BAUD_RATE` | 9600 | bits/s |
| | `MODO_TESTE` | `True` no repositório, `False` na CNC | — |
| | `PASSOS_POR_ENVIO` | 50 | passos (um ponto a cada 0,5 s de simulação) |
| | `INTERVALO_ENVIO` | 0.6 | s entre um ponto e outro (`execucao_da_cnc` e `teste_jogada`) |
| | `ESPERA_INICIAL` | 5.0 | s para a CNC chegar ao primeiro ponto (`execucao_da_cnc`) |
| CNC | `ESPERA_HOMING` | 10.0 | s que a CNC leva para fazer o homing sozinha ao conectar |
| | `VELOCIDADE_CNC` | 50.0 | mm/s (usada para calcular as esperas pela distância) |
| Jogo na interface | `PASSOS_POR_CICLO` | 10 | passos a cada 100 ms (10 = tempo real, 5 = metade da velocidade) |
| | `TEMPO_MAXIMO_JOGO` | 60.0 | s |

`MODO_TESTE = True` imprime as mensagens no terminal em vez de enviá-las pela Serial, permitindo testar todo o fluxo sem o Arduino.

### `corpos.py` — criação dos corpos

| Função | Recebe | Devolve |
|---|---|---|
| `cria_planeta(posicao, raio, gravidade)` | Valores escolhidos pelo usuário | Planeta com `"posicao"`, `"raio"` e `"mi"` |
| `cria_foguete(posicao, velocidade)` | Condição de lançamento | Foguete com posição, velocidade, ângulo, combustível, massa, força e consumo |
| `cria_alvo(posicao)` | Ponto de chegada | Alvo com `"posicao"` e `"tolerancia"` |

### `simulacao.py` — regras da simulação

| Função | O que faz | Retorno |
|---|---|---|
| `aceleracao_gravitacional(foguete, planeta)` | Puxão da gravidade na posição atual | Vetor aceleração (mm/s²) |
| `aplica_comando(foguete, comando, dt)` | Atualiza o ângulo, gasta combustível e calcula o empuxo | Vetor aceleração do motor (mm/s²) |
| `movimenta_foguete(foguete, planeta, dt, comando=None)` | Avança um passo somando gravidade e motor | O foguete atualizado |
| `dentro_do_limite(posicao)` | Confere se a posição está dentro da caixa | `True` ou `False` |
| `valida_parametros(foguete, planeta, alvo)` | Recusa parâmetros impossíveis | Mensagem de erro ou `None` |
| `verifica_eventos(foguete, planeta, alvo)` | Identifica o que está acontecendo | Nome do evento |
| `passo_simulacao(foguete, planeta, alvo, comando=None)` | Passo completo: movimento + eventos | Estado do foguete |

### `cnc.py` — comunicação com a CNC

| Função | O que faz | Retorno |
|---|---|---|
| `posicao_para_cnc(posicao)` | Converte a posição da física (origem no centro) para a mesa (origem no canto) | Vetor em mm, ou `None` se estiver fora da caixa |
| `cria_mensagem(posicao_cnc)` | Monta o texto no formato combinado | `"x;y\n"` |
| `inicia_conexao()` | Abre a Serial e espera o Arduino reiniciar (5 s) e a CNC fazer o homing sozinha (`ESPERA_HOMING`) | A conexão, ou `None` em modo de teste |
| `envia_posicao(conexao, mensagem, espera=INTERVALO_ENVIO)` | Envia a mensagem e espera `espera` segundos (a interface usa `espera=0`) | `True` |
| `finaliza_conexao(conexao)` | Fecha a Serial | — |

### `execucao_da_cnc.py` — trajetória sem motor na mesa

**`executa_na_cnc(foguete, planeta, alvo)`** valida os parâmetros, abre a conexão e roda a simulação com o motor desligado. A cada `PASSOS_POR_ENVIO` passos, converte a posição, monta a mensagem e envia para a CNC. Para quando a partida termina ou quando uma posição sairia da mesa, envia o último ponto e espera a CNC terminar antes de fechar a conexão. Devolve o evento final, ou a mensagem de erro da validação.

O bloco de teste roda cinco cenários seguidos, com uma pausa entre eles para marcar o alvo na mesa:

| Cenário | Foguete (posição; velocidade) | Alvo | Resultado |
|---|---|---|---|
| Órbita grande | (180, 0); (0, 46,83) | (−180, 0) | `alvo_atingido` |
| Elipse longa | (0, −60); (106, 0) | (0, 340) | `alvo_atingido` |
| Queda do canto | (150, 350); (−10, 0) | (−150, −350) | `colisao` |
| Fuga lateral | (180, −350); (0, 40) | (−150, 300) | `fora_da_caixa` |
| Parâmetro inválido | (10, 0); (0, 0) | (−100, 0) | Mensagem de erro, sem mover a CNC |

---

## 🎮 Interface gráfica (`interface.py`)

A interface foi feita pelo colega do grupo (Tkinter) e integrada à física e à CNC mantendo a organização original dele.

### Antes de começar: barras de parâmetros
Só podem ser mudadas antes do jogo; durante a partida ficam travadas.

| Barra | Faixa |
|---|---|
| Gravidade do planeta | 0,5 a 25 m/s² |
| Raio do planeta | 10 a 60 mm |
| Posição do planeta (x, y) | ±150, ±300 mm |
| Posição do alvo (x, y) | ±180, ±380 mm |
| Posição inicial do foguete (x, y) | ±180, ±380 mm |

O foguete começa **parado**: só a gravidade e o motor mexem nele. Se os parâmetros forem impossíveis, a mensagem da `valida_parametros` aparece em vermelho e o jogo não começa.

### Durante o jogo: botões em tempo real

| Botão | Comando para a física |
|---|---|
| CIMA | `"acelerador": 1` (liga o motor e gasta combustível) |
| ESQUERDA | `"girar": 1` (gira o bico no sentido anti-horário) |
| DIREITA | `"girar": -1` (gira o bico no sentido horário) |

### Como uma partida funciona
1. **COMEÇAR** lê as barras, cria o planeta, o foguete e o alvo, confere os parâmetros e trava as barras.
2. Em segundo plano (para a janela não travar), a `prepara_cnc` abre a conexão, espera o homing automático e leva a CNC até a partida. O jogo só começa quando ela chega.
3. A cada **100 ms**, a `checagem` vê quais botões estão apertados, monta o `comando` e chama a `roda_fisica`, que calcula `PASSOS_POR_CICLO` passos da física. A cada `PASSOS_POR_ENVIO` passos, a posição vai para a CNC.
4. O jogo termina com `alvo_atingido` (VOCÊ GANHOU), `colisao`, `fora_da_caixa`, `sem_combustivel` ou depois de `TEMPO_MAXIMO_JOGO`. As barras são liberadas para jogar de novo.

### Como o combustível funciona
A interface não mede tempo nem calcula combustível: ela só informa, a cada ciclo, se CIMA está apertado. A física desconta em cada passo:

```
combustível = máx(0, combustível − CONSUMO_MAX · acelerador · DELTA_T)
```

Como cada ciclo de 100 ms roda 10 passos, segurar CIMA por 1 s gasta 5 L (25% do tanque de 20 L). Girar não gasta combustível. A interface mostra o `estado["combustivel"]` devolvido pela física.

### Ligação com a animação do matplotlib
O global **`estado_atual`** guarda o último estado da física (`posicao`, `velocidade`, `angulo`, `combustivel` e `evento`) e é atualizado a cada passo. A animação ao vivo só precisa ler esse global (e os globais `planeta` e `alvo`) para desenhar o foguete. A interface **não** importa o `teste_jogada.py`, porque ele usa o backend `Agg` do matplotlib, que não abre janelas.

---

## 🕹️ Teste de jogo (`teste_jogada.py`)

Simula uma pessoa jogando, sem a interface. Cada missão tem um **roteiro de botões** (`(inicio, fim, botao)`), e a função `comando_do_jogador` transforma os botões apertados em cada instante no `comando` da física. A cada passo a física é calculada, a cada `PASSOS_POR_ENVIO` passos a posição vai para a CNC, e o GIF de cada missão é gerado em paralelo (em outro processo) na pasta `gif matplot/`.

As missões usam a mesa inteira e **gravidade real em proporção** (Terra 9,81, Lua 1,62 e Júpiter 24,79 m/s²). Entre uma missão e outra, a CNC vai direto do fim da anterior até a partida da próxima, com a espera calculada pela distância (`VELOCIDADE_CNC`).

| Missão | Roteiro do jogador | Resultado | Combustível no fim |
|---|---|---|---|
| Júpiter: estilingue até o canto de cima | DIREITA por 0,76 s, CIMA por 0,5 s | `alvo_atingido` em 12,9 s | 87,5% |
| Terra: estilingue para o outro lado | DIREITA por 1,25 s, CIMA por 0,5 s | `alvo_atingido` em 14,2 s | 87,5% |
| Terra: volta larga ao redor do planeta | Só gira | `alvo_atingido` em 18,4 s | 100% |
| Lua (erro): foi direto sem desviar | Nenhum botão | `colisao` em 11,8 s | 100% |
| Terra (erro): freou demais no estilingue | CIMA por 2,5 s | `fora_da_caixa` em 16,6 s | 37,5% |

---

## 🔌 Comunicação com a CNC (Serial)

**Conversão de coordenadas** (origem da CNC no canto da mesa):

```
x_cnc = x + LARGURA_CAIXA / 2        y_cnc = y + ALTURA_CAIXA / 2
```

| Posição na física | Posição na mesa |
|---|---|
| (0, 0) — centro | (200, 400) — centro da mesa |
| (100, 0) | (300, 400) |
| (−100, 0) | (100, 400) |
| (500, 0) — fora da caixa | `None` (não é enviado) |

**Protocolo:**

| Item | Definição |
|---|---|
| Mensagem | `x;y\n` — posição na mesa (mm), com 2 casas decimais. Ex.: `300.00;400.00` |
| Baud rate | 9600, igual nos dois lados |
| Homing | Feito pelo **código do Arduino**, sozinho, quando a conexão é aberta (o Arduino reinicia). O Python só espera `5 s + ESPERA_HOMING` |
| Ritmo | Um ponto a cada `PASSOS_POR_ENVIO` passos. Na `execucao_da_cnc` e no `teste_jogada`, com `INTERVALO_ENVIO` entre os envios; na interface, no ritmo do relógio de 100 ms |
| Confirmação | Não há. O Arduino guarda os pontos na fila (cerca de 4) e executa um de cada vez |
| Segurança | Posições fora da mesa não são enviadas |

A sintaxe da Serial segue o padrão da disciplina (`from serial import Serial` e `write(texto.encode("UTF-8"))`).

---

## ⚙️ Como o movimento é calculado

```
a_gravidade = −μ · r / |r|³              r = posição do foguete − posição do planeta
a_motor     = (forca_max · acelerador / massa) · (cos θ, sen θ)
combustível = máx(0, combustível − consumo_max · acelerador · dt)

a = a_gravidade + a_motor
v = v + a · dt          (primeiro a velocidade)
x = x + v · dt          (depois a posição, com a velocidade nova — Euler semi-implícito)
```

A gravidade é calculada em **todos** os passos, com ou sem comando do jogador. Ela enfraquece com o quadrado da distância: longe do planeta o puxão é pequeno e o foguete parece andar reto; perto, a curva fica forte.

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
| `interface.py` | Parâmetro inválido, partida com botões, fim de jogo e jogar de novo | ✅ Modo de teste |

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
python -m interface                   # interface gráfica (só no notebook)
```

A **interface não abre no Codespaces**, porque ele não tem tela (`no display name`). Ela deve ser rodada no notebook.

**Para usar a CNC real:** rodar no computador com o Arduino conectado (o Codespaces não acessa portas USB), definir a `PORTA_SERIAL` e mudar `MODO_TESTE` para `False`. O Arduino deve usar `Serial.begin(9600)`, aceitar `x;y` em mm e fazer o homing sozinho ao ligar. Antes de fazer o commit, voltar o `MODO_TESTE` para `True`.

---

## ⚠️ Limitações e pendências

- Apenas um planeta por partida.
- Oscilação numérica de ~0,3% na distância da órbita, causada pelo passo de tempo.
- Sem confirmação do Arduino: o Python não sabe se um ponto se perdeu. Se os pontos chegarem rápido demais, a fila do Arduino transborda e a trajetória sai deformada.
- No jogo ao vivo, o foguete anda na velocidade real da física e pode passar de 200 mm/s perto de planetas fortes. Se a CNC não acompanhar, usar `PASSOS_POR_CICLO = 5` (metade da velocidade).
- O tanque de 20 L dura só 4 s de motor, e o jogo termina quando ele acaba.
- `VELOCIDADE_CNC` e `ESPERA_HOMING` ainda são estimativas; precisam ser medidas na CNC real.
- O teste do combustível no `simulacao.py` ainda espera 99,95; com o tanque de 20 L, o valor certo é 19,95.
- A animação ao vivo no matplotlib está com o colega da interface.
- A massa do foguete é provisória até a peça impressa ser pesada.

---

## 📚 Referências

- Leis de Newton, Lei da Gravitação Universal e 3ª Lei de Kepler.
- NASA JPL — *Basics of Space Flight*.
- NASA — *Planetary Fact Sheet* (gravidade dos planetas).
- Documentação do NumPy, do Matplotlib, do Tkinter e do PySerial.
- Material da disciplina ENG1419 (Serial no Arduino e PySerial).