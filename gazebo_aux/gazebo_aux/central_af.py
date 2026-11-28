"""Central da Questao 2 (Derruba e Leva) da AF 2026.2.

Conversa com o robo do aluno:

    robo:    estado=READY
    central: cor_creeper="verde", cor_area="ciano"
    robo:    estado=DERRUBEI, cor="verde"
    robo:    estado=CHEGUEI,  cor="ciano"
    robo:    estado=VOLTEI
    ... segunda rodada com creeper e area diferentes ...
    central: fim=true

A Central publica ``CentralAFMSG`` em ``/comando`` e le ``RoboAFMSG`` em
``/resposta``. O estado do robo e um codigo ``int8`` (constantes de
``RoboAFMSG``) e a cor vai em texto no campo ``cor``. Assim como o
Comandante da AI, usa uma maquina de estados acionada por timer e nunca
bloqueia o executor.
"""

from __future__ import annotations

import random
from collections import deque

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from robcomp_interfaces.msg import CentralAFMSG, RoboAFMSG

CORES_CREEPER = ("vermelho", "verde", "azul")
CORES_AREA = ("magenta", "ciano", "amarelo")
RODADAS = 2
NOMES_ESTADO = {
    RoboAFMSG.READY: "READY",
    RoboAFMSG.DERRUBEI: "DERRUBEI",
    RoboAFMSG.CHEGUEI: "CHEGUEI",
    RoboAFMSG.VOLTEI: "VOLTEI",
}


def _descrever(estado: int, cor: str) -> str:
    nome = NOMES_ESTADO.get(estado, f"codigo {estado}")
    return f"{nome} {cor!r}" if cor else nome


class CentralAF(Node):
    """Sorteia os pares de cores e acompanha as respostas do robo."""

    def __init__(self) -> None:
        super().__init__("central_af_node")

        qos = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)
        self.comando_pub = self.create_publisher(
            CentralAFMSG, "/comando", qos
        )
        self.resposta_sub = self.create_subscription(
            RoboAFMSG, "/resposta", self.resposta_callback, qos
        )
        self.timer = self.create_timer(0.1, self.control)

        # Semente negativa = sorteio diferente a cada execucao.
        self.declare_parameter("semente", -1)
        seed = int(self.get_parameter("semente").value)
        self.rng = random.Random(None if seed < 0 else seed)

        self.robot_state = "aguarda_ready"
        self.state_machine = {
            "aguarda_ready": self.aguarda_ready,
            "envia_cores": self.envia_cores,
            "aguarda_derrubei": self.aguarda_derrubei,
            "aguarda_area": self.aguarda_area,
            "aguarda_voltei": self.aguarda_voltei,
            "envia_fim": self.envia_fim,
            "finalizado": self.finalizado,
        }

        self.respostas: deque[RoboAFMSG] = deque()
        self.nome_aluno = ""
        self.pares: list[tuple[str, str]] = []
        self.rodada = 0
        self.get_logger().info("Central aguardando READY do robo.")

    # ------------------------------------------------------------------ util

    @property
    def par_atual(self) -> tuple[str, str]:
        return self.pares[self.rodada]

    def resposta_callback(self, msg: RoboAFMSG) -> None:
        """Apenas armazena respostas; as decisoes ficam na maquina de estados."""

        self.respostas.append(msg)

    def _publicar_comando(
        self, cor_creeper: str = "", cor_area: str = "", fim: bool = False
    ) -> None:
        msg = CentralAFMSG()
        msg.cor_creeper = cor_creeper
        msg.cor_area = cor_area
        msg.fim = fim
        msg.timestamp = self.get_clock().now().to_msg()
        self.comando_pub.publish(msg)
        texto = "fim" if fim else f"creeper {cor_creeper}, area {cor_area}"
        self.get_logger().info(f"Comando enviado: {texto}")

    def _sortear_pares(self) -> list[tuple[str, str]]:
        """Dois pares sem repetir creeper nem area entre as rodadas."""

        creepers = self.rng.sample(CORES_CREEPER, RODADAS)
        areas = self.rng.sample(CORES_AREA, RODADAS)
        return list(zip(creepers, areas))

    def _iniciar_execucao(self, ready: RoboAFMSG) -> None:
        self.nome_aluno = ready.aluno
        self.respostas.clear()
        self.pares = self._sortear_pares()
        self.rodada = 0
        self.robot_state = "envia_cores"
        self.get_logger().info(
            f"READY recebido de {self.nome_aluno!r}; pares sorteados: "
            f"{self.pares}."
        )

    def _ready_pendente(self) -> bool:
        """READY tem prioridade e reinicia a Central em qualquer estado."""

        for msg in tuple(self.respostas):
            if msg.estado == RoboAFMSG.READY:
                self.respostas.remove(msg)
                self._iniciar_execucao(msg)
                return True
        return False

    def _retirar_resposta(self, estado: int, cor: str = "") -> RoboAFMSG | None:
        """Retira a primeira resposta do aluno com o estado (e a cor) esperados."""

        while self.respostas:
            msg = self.respostas.popleft()
            if self.nome_aluno and msg.aluno != self.nome_aluno:
                self.get_logger().warning(
                    f"Resposta ignorada de outro aluno: {msg.aluno!r}."
                )
                continue
            if not msg.aluno.strip():
                self.get_logger().warning("Resposta sem nome do aluno.")
            if msg.estado == estado and (
                not cor or msg.cor.strip().lower() == cor
            ):
                return msg
            self.get_logger().warning(
                f"Resposta ignorada: {_descrever(msg.estado, msg.cor)}; "
                f"esperado {_descrever(estado, cor)}."
            )
        return None

    # ------------------------------------------------------------- estados

    def aguarda_ready(self) -> None:
        # O READY e tratado em _ready_pendente; aqui so descarta o resto.
        while self.respostas:
            msg = self.respostas.popleft()
            self.get_logger().warning(
                f"Resposta ignorada: {_descrever(msg.estado, msg.cor)}; "
                "esperado READY."
            )

    def envia_cores(self) -> None:
        creeper, area = self.par_atual
        self.robot_state = "aguarda_derrubei"
        self._publicar_comando(creeper, area)

    def aguarda_derrubei(self) -> None:
        creeper, _ = self.par_atual
        if self._retirar_resposta(RoboAFMSG.DERRUBEI, creeper) is not None:
            self.get_logger().info(f"Rodada {self.rodada + 1}: derrubou {creeper}.")
            self.robot_state = "aguarda_area"

    def aguarda_area(self) -> None:
        _, area = self.par_atual
        if self._retirar_resposta(RoboAFMSG.CHEGUEI, area) is not None:
            self.get_logger().info(f"Rodada {self.rodada + 1}: chegou na area {area}.")
            self.robot_state = "aguarda_voltei"

    def aguarda_voltei(self) -> None:
        if self._retirar_resposta(RoboAFMSG.VOLTEI) is None:
            return
        self.get_logger().info(f"Rodada {self.rodada + 1}: voltou ao centro.")
        self.rodada += 1
        if self.rodada < RODADAS:
            self.robot_state = "envia_cores"
        else:
            self.robot_state = "envia_fim"

    def envia_fim(self) -> None:
        self.robot_state = "finalizado"
        self._publicar_comando(fim=True)
        self.get_logger().info(f"Sequencia de {self.nome_aluno!r} finalizada.")

    def finalizado(self) -> None:
        # Permanece aqui ate um novo READY reiniciar a sequencia.
        self.respostas.clear()

    def control(self) -> None:
        """Executa uma etapa curta da maquina de estados a cada tick."""

        if self._ready_pendente():
            return
        state = self.state_machine.get(self.robot_state)
        if state is None:
            self.get_logger().error(f"Estado invalido: {self.robot_state!r}")
            self.robot_state = "aguarda_ready"
            return
        state()


def main(args=None) -> None:
    rclpy.init(args=args)
    node = CentralAF()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
