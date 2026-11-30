"""Acoes comuns que deixam os launches do Gazebo a prova de "mundo errado".

1. Antes de abrir, mata gzserver/gzclient que tenham sobrado de uma
   simulacao anterior (senao o novo gzserver nao sobe e a janela mostra
   o mundo antigo).
2. Fechar a janela do Gazebo encerra o launch inteiro (gui_required),
   para nao deixar gzserver orfao rodando.

Uso no launch:  ld = LaunchDescription(gazebo_seguro.acoes())
"""

import os
import socket
import subprocess
import time
from urllib.parse import urlparse

from launch.actions import LogInfo, OpaqueFunction, SetLaunchConfiguration


def _porta_gazebo():
    uri = os.environ.get('GAZEBO_MASTER_URI', 'http://localhost:11345')
    return urlparse(uri).port or 11345


def _porta_ocupada(porta):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return s.connect_ex(('127.0.0.1', porta)) == 0


def _limpa_gazebo_antigo(context):
    sobrou = subprocess.run(['pgrep', '-x', 'gzserver|gzclient'],
                            capture_output=True).returncode == 0
    if not sobrou:
        return [LogInfo(msg='[gazebo_seguro] nenhum Gazebo antigo rodando')]

    subprocess.run(['pkill', '-9', '-x', 'gzserver|gzclient'])
    porta = _porta_gazebo()
    for _ in range(50):  # espera ate 5 s a porta liberar
        if not _porta_ocupada(porta):
            break
        time.sleep(0.1)
    return [LogInfo(msg='[gazebo_seguro] Gazebo antigo encerrado')]


def acoes():
    return [
        SetLaunchConfiguration('gui_required', 'true'),
        OpaqueFunction(function=_limpa_gazebo_antigo),
    ]
