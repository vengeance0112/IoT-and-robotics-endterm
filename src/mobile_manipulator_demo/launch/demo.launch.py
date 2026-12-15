from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    launch = Path(get_package_share_directory('mobile_manipulator_demo')) / 'launch'
    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='false'),
        DeclareLaunchArgument('mission', default_value='true'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(launch / 'robot.launch.py')),
            launch_arguments={'gui': LaunchConfiguration('gui'),
                              'rviz': LaunchConfiguration('rviz')}.items(),
        ),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(launch / 'autonomy.launch.py'))),
        Node(package='mobile_manipulator_demo', executable='mission',
             parameters=[{'use_sim_time': True}], output='screen',
             condition=IfCondition(LaunchConfiguration('mission'))),
    ])
