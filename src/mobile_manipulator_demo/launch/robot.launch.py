from pathlib import Path
import subprocess

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    share = Path(get_package_share_directory('mobile_manipulator_demo'))
    config = share / 'config'
    description = subprocess.check_output([
        'xacro', str(share / 'description/robot.urdf.xacro'),
        f'controllers:={config / "controllers.yaml"}',
    ], text=True)
    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='false'),
        DeclareLaunchArgument('rviz', default_value='false'),
        ExecuteProcess(cmd=['gz', 'sim', '-s', '-r', str(share / 'worlds/lab.sdf')],
                       additional_env={'LIBGL_ALWAYS_SOFTWARE': '1'}, output='screen'),
        ExecuteProcess(cmd=['gz', 'sim', '-g'], condition=IfCondition(LaunchConfiguration('gui')),
                       output='screen'),
        Node(package='robot_state_publisher', executable='robot_state_publisher', respawn=True,
             parameters=[{'robot_description': description, 'use_sim_time': True}]),
        Node(package='ros_gz_sim', executable='create',
             arguments=['-world', 'lab', '-name', 'student_robot', '-topic', 'robot_description',
                        '-x', '-1.45', '-y', '-1.22', '-z', '0.006'], output='screen'),
        Node(package='ros_gz_bridge', executable='parameter_bridge', respawn=True,
             parameters=[{'config_file': str(config / 'bridge.yaml')}]),
        Node(package='controller_manager', executable='spawner',
             arguments=['joint_state_broadcaster', 'drive', 'arm_controller', 'hand_controller',
                        '--controller-manager-timeout', '60'], output='screen'),
        Node(package='rviz2', executable='rviz2', condition=IfCondition(LaunchConfiguration('rviz')),
             arguments=['-d', str(config / 'demo.rviz')], parameters=[{'use_sim_time': True}]),
    ])
