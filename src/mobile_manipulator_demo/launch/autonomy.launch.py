from pathlib import Path
import subprocess

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    share = Path(get_package_share_directory('mobile_manipulator_demo'))
    config = share / 'config'
    urdf = subprocess.check_output([
        'xacro', str(share / 'description/robot.urdf.xacro'),
        f'controllers:={config / "controllers.yaml"}',
    ], text=True)
    sim = {'use_sim_time': True}
    nav = [str(config / 'nav2.yaml'), sim]
    components = [
        ('nav2_map_server', 'map_server'),
        ('nav2_amcl', 'amcl'),
        ('nav2_planner', 'planner_server'),
        ('nav2_controller', 'controller_server'),
        ('nav2_bt_navigator', 'bt_navigator'),
    ]
    nodes = []
    for package, executable in components:
        settings = nav
        if executable == 'bt_navigator':
            settings = nav + [{'default_nav_to_pose_bt_xml': str(config / 'navigate.xml')}]
        if executable == 'map_server':
            settings = nav + [{'yaml_filename': str(config / 'lab.yaml')}]
        nodes.append(Node(package=package, executable=executable, parameters=settings,
                          remappings=[('cmd_vel', '/drive/cmd_vel')], output='screen'))
    nodes.append(Node(
        package='nav2_lifecycle_manager', executable='lifecycle_manager',
        name='lifecycle_manager', parameters=[sim, {
            'autostart': True,
            'service_timeout': 15.0,
            'node_names': [executable for _, executable in components],
        }], output='screen',
    ))
    nodes.append(Node(
        package='moveit_ros_move_group', executable='move_group', respawn=True, output='screen',
        parameters=[sim, {
            'robot_description': urdf,
            'robot_description_semantic': (config / 'robot.srdf').read_text(),
            'robot_description_planning': {
                'joint_limits': {
                    joint: {'has_acceleration_limits': True, 'max_acceleration': 1.5}
                    for joint in ('yaw_joint', 'shoulder_joint', 'elbow_joint', 'wrist_joint')
                },
            },
            'planning_pipelines': ['ompl'],
            'default_planning_pipeline': 'ompl',
            'ompl': {
                'planning_plugins': ['ompl_interface/OMPLPlanner'],
                'request_adapters': [
                    'default_planning_request_adapters/ResolveConstraintFrames',
                    'default_planning_request_adapters/ValidateWorkspaceBounds',
                    'default_planning_request_adapters/CheckStartStateBounds',
                    'default_planning_request_adapters/CheckStartStateCollision',
                ],
                'response_adapters': [
                    'default_planning_response_adapters/AddTimeOptimalParameterization',
                    'default_planning_response_adapters/ValidateSolution',
                ],
            },
            'moveit_controller_manager': 'moveit_simple_controller_manager/MoveItSimpleControllerManager',
            'moveit_simple_controller_manager': {
                'controller_names': ['arm_controller'],
                'arm_controller': {'type': 'FollowJointTrajectory', 'action_ns': 'follow_joint_trajectory',
                                   'default': True,
                                   'joints': ['yaw_joint', 'shoulder_joint', 'elbow_joint', 'wrist_joint']},
            },
            'trajectory_execution': {'allowed_execution_duration_scaling': 2.0, 'allowed_goal_duration_margin': 2.0},
        }],
    ))
    return LaunchDescription(nodes)
