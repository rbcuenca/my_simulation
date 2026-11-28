# Mensagem do robo para a Central da AF (Derruba e Leva).

# Codigos do campo estado.
# O 0 nao e usado, para que um estado esquecido (valor padrao) nao valha nada.
int8 DERRUBEI=1  # derrubou o creeper; cor = cor do creeper
int8 CHEGUEI=2   # parou sobre a area; cor = cor da area
int8 VOLTEI=3    # voltou ao centro (cor vazia)
int8 READY=4     # robo pronto, publicado uma unica vez no inicio (cor vazia)

# Nome completo do aluno. Deve ser preenchido em todas as publicacoes.
string aluno

# Um dos codigos acima, por exemplo RoboAFMSG.DERRUBEI.
int8 estado

# Cor a que o estado se refere, por exemplo "verde".
string cor

# Momento em que o robo criou a mensagem. Deve ser atualizado em cada
# publicacao, por exemplo com self.get_clock().now().to_msg().
builtin_interfaces/Time timestamp
