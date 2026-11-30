#!/usr/bin/env python3
#
# Copyright 2019 ROBOTIS CO., LTD.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# Authors: Joep Tool

import os, random

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


# random choose the starting position of the robot, but mantining the orientation
# A = random.choice([0, 1])
# if A == 0:
#     Y = -2
#     yaw = 1.566463
# else:
#     Y = 2
#     yaw = -1.566463

# andom choose the starting position of the robot and the orientation
# X = random.choice([3.04, -3.04])
# yaw = random.choice([0, 3.14])

import os as _os
import sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.realpath(__file__)))
import gazebo_seguro  # noqa: E402


def generate_launch_description():
    launch_file_dir = os.path.join(get_package_share_directory('my_gazebo'), 'launch')
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')

    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    x_pose = LaunchConfiguration('x_pose', default='0.0')
    y_pose = LaunchConfiguration('y_pose', default='-2.0')
    yaw_pose = LaunchConfiguration('yaw_pose', default=1.56463)

    world = os.path.join(
        get_package_share_directory('my_gazebo'),
        'worlds',
        'pistaoval.world'
    )

    gzserver_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gzserver.launch.py')
        ),
        launch_arguments={'world': world}.items()
    )

    gzclient_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gzclient.launch.py')
        )
    )

    robot_state_publisher_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(launch_file_dir, 'robot_state_publisher.launch.py')
        ),
        launch_arguments={'use_sim_time': use_sim_time}.items()
    )

    spawn_turtlebot_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(launch_file_dir, 'spawn_turtlebot3.launch.py')
        ),
        launch_arguments={
            'x_pose': x_pose,
            'y_pose': y_pose,
            'yaw_pose': yaw_pose
        }.items()
    )
    # pacote relativo a deteccoes - AprilTag e Yolo
    gazebo_aux_cmd_dir = os.path.join(get_package_share_directory('gazebo_aux'), 'launch')
    deteccoes = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_aux_cmd_dir, 'deteccoes.launch.py')
        ),
        launch_arguments={'use_sim_time': use_sim_time}.items()
    )

    gamemaster_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_aux_cmd_dir, 'gamemaster.launch.py')
        )
    )


    ld = LaunchDescription(gazebo_seguro.acoes())

    # Add the commands to the launch description
    ld.add_action(gzserver_cmd)
    ld.add_action(gzclient_cmd)
    ld.add_action(robot_state_publisher_cmd)
    ld.add_action(spawn_turtlebot_cmd)
    
    # launchdescription do deteccoes - AprilTag e Yolo
    ld.add_action(deteccoes)

    # handler Prof. Diego
    ld.add_action(gamemaster_cmd)

    return ld