# Comando enviado pelo no de visao ao no de controle na SUB 2026.2.

# Valores do campo sentido.
int8 NEGATIVO=-1  # girar: horario; andar: para tras; seguir: recuar
int8 PARADO=0     # seguir: dentro da faixa de referencia; parar
int8 POSITIVO=1   # girar: anti-horario; andar: para frente; seguir: avancar

# Um de: "girar", "andar", "seguir" ou "parar".
string comando

# Um dos valores acima, por exemplo ComandoSubMSG.POSITIVO.
int8 sentido

# Momento em que o no de visao criou a mensagem. Deve ser atualizado em cada
# publicacao, por exemplo com self.get_clock().now().to_msg().
builtin_interfaces/Time timestamp
