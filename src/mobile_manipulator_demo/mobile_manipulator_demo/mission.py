"""Navigate, pick, verify, deliver and return using feedback from ROS actions."""

from math import pi, acos, atan2, cos, hypot, sin
from time import monotonic

from action_msgs.msg import GoalStatus
from control_msgs.action import FollowJointTrajectory
from geometry_msgs.msg import PoseArray, TwistStamped
from lifecycle_msgs.srv import GetState
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import Constraints, JointConstraint, MoveItErrorCodes
from nav2_msgs.action import NavigateToPose
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from rclpy.time import Time
from std_msgs.msg import String
from tf2_ros import Buffer, TransformListener
from trajectory_msgs.msg import JointTrajectoryPoint
from visualization_msgs.msg import Marker

from mobile_manipulator_demo.perception import CubeCamera


HOME = (-1.45, -1.22)
PICKUP = (1.345, -1.22)
DROPOFF = (-1.36, 1.22)
STAND = (-1.85, 1.22)
ARM = ['yaw_joint', 'shoulder_joint', 'elbow_joint', 'wrist_joint']
TRAVEL = [0., -1.05, 1.05, 0.]


def joint_target(x, y, z):
    # With the palm horizontal, subtract its 7.3 cm grip-center offset.
    dx = x - .105
    yaw = atan2(y, dx)
    reach = hypot(dx, y) - .073
    down = .276 - z
    upper, lower = .18, .16
    cosine = (reach**2 + down**2 - upper**2 - lower**2) / (2 * upper * lower)
    if not -1 <= cosine <= 1:
        raise RuntimeError(f'Cube/target beyond arm reach: {x:.3f}, {y:.3f}, {z:.3f}')
    elbow = acos(cosine)
    shoulder = atan2(down, reach) - atan2(lower * sin(elbow), upper + lower * cos(elbow))
    return [yaw, shoulder, elbow, -shoulder - elbow]


class Mission(Node):
    def __init__(self):
        super().__init__('mission')
        self.declare_parameter('stage', 'full')
        self.transforms = Buffer()
        self.listener = TransformListener(self.transforms, self)
        self.camera = CubeCamera(self, self.transforms)
        self.nav_state = self.create_client(GetState, "/bt_navigator/get_state")
        self.navigation = ActionClient(self, NavigateToPose, '/navigate_to_pose')
        self.planner = ActionClient(self, MoveGroup, '/move_action')
        self.gripper = ActionClient(self, FollowJointTrajectory, '/hand_controller/follow_joint_trajectory')
        self.status = self.create_publisher(String, '/mission/status', 10)
        self.marker = self.create_publisher(Marker, '/cube_marker', 10)
        self.velocity = self.create_publisher(TwistStamped, '/drive/cmd_vel', 10)
        self.cube = None
        self.active_goal = None
        self.create_subscription(PoseArray, '/cube_pose', self.read_cube, 10)

    def read_cube(self, msg):
        if msg.poses:
            self.cube = msg.poses[0].position

    def report(self, state):
        self.get_logger().info(state)
        self.status.publish(String(data=state))

    def wait_for(self, condition, timeout, label):
        deadline = monotonic() + timeout
        while rclpy.ok() and monotonic() < deadline:
            result = condition()
            if result is not None and result is not False:
                return result
            rclpy.spin_once(self, timeout_sec=.10)
        raise RuntimeError(f'Timed out waiting for {label}')

    def execute(self, client, goal, label, timeout=60.):
        if not client.wait_for_server(timeout_sec=20.):
            raise RuntimeError(f'{label} action server unavailable')
        pending = client.send_goal_async(goal)
        handle = self.wait_for(lambda: pending.done() and pending.result(), 10., label + ' acceptance')
        if not handle.accepted:
            raise RuntimeError(f'{label} rejected')
        self.active_goal = handle
        pending = handle.get_result_async()
        result = self.wait_for(lambda: pending.done() and pending.result(), timeout, label + ' result')
        self.active_goal = None
        if result.status != GoalStatus.STATUS_SUCCEEDED:
            raise RuntimeError(f'{label} failed (action status {result.status}, '
                               f'error {result.result.error_code})')
        return result.result

    def navigation_ready(self):
        if not self.nav_state.service_is_ready():
            return False
        future = self.nav_state.call_async(GetState.Request())
        rclpy.spin_until_future_complete(self, future, timeout_sec=.3)
        return future.done() and future.result().current_state.label == 'active'

    def navigate(self, point, label, yaw=0.):
        self.report(label)
        goal = NavigateToPose.Goal()
        goal.pose.header.frame_id = 'map'
        goal.pose.pose.position.x, goal.pose.pose.position.y = point
        goal.pose.pose.orientation.z = sin(yaw / 2)
        goal.pose.pose.orientation.w = cos(yaw / 2)
        for attempt in range(1, 4):
            try:
                self.execute(self.navigation, goal, label, 160.)
                self.report(label + ' reached')
                return
            except RuntimeError:
                if self.active_goal is not None or attempt == 3:
                    raise
                self.report(f'{label}: retry {attempt} after an aborted goal')
                self.wait_for(self.navigation_ready, 12., 'navigator recovery')

    def arm(self, joints, label, speed=.30):
        self.report(label)
        goal = MoveGroup.Goal()
        goal.request.group_name = 'arm'
        goal.request.num_planning_attempts = 3
        goal.request.allowed_planning_time = 3.
        goal.request.max_velocity_scaling_factor = speed
        goal.request.max_acceleration_scaling_factor = .25
        constraints = Constraints()
        constraints.joint_constraints = [
            JointConstraint(joint_name=name, position=float(position),
                            tolerance_above=.003, tolerance_below=.003, weight=1.)
            for name, position in zip(ARM, joints)
        ]
        goal.request.goal_constraints = [constraints]
        goal.request.start_state.is_diff = True
        goal.planning_options.planning_scene_diff.is_diff = True
        goal.planning_options.planning_scene_diff.robot_state.is_diff = True
        result = self.execute(self.planner, goal, label, 45.)
        if result.error_code.val != MoveItErrorCodes.SUCCESS:
            raise RuntimeError(f'{label}: MoveIt error {result.error_code.val}')

    def fingers(self, position):
        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = ['left_finger_joint', 'right_finger_joint']
        point = JointTrajectoryPoint(positions=[position, position])
        point.time_from_start.sec = 1
        goal.trajectory.points = [point]
        result = self.execute(self.gripper, goal, 'Finger motion', 18.)
        if result.error_code:
            raise RuntimeError(f'Gripper controller error: {result.error_string}')

    def back_away(self, platform):
        self.report(f'Reverse clear of {platform} platform')
        start = self.transforms.lookup_transform('odom', 'base_link', Time()).transform.translation
        deadline = monotonic() + 15.
        try:
            while rclpy.ok() and monotonic() < deadline:
                position = self.transforms.lookup_transform('odom', 'base_link', Time()).transform.translation
                if hypot(position.x - start.x, position.y - start.y) >= .42:
                    return
                command = TwistStamped()
                command.header.stamp = self.get_clock().now().to_msg()
                command.twist.linear.x = -.13
                self.velocity.publish(command)
                rclpy.spin_once(self, timeout_sec=.08)
            raise RuntimeError('Reverse motion did not reach 42 cm')
        finally:
            command = TwistStamped()
            command.header.stamp = self.get_clock().now().to_msg()
            self.velocity.publish(command)

    def mark_cube(self, estimate):
        marker = Marker()
        marker.header = estimate.header
        marker.id = 1
        marker.type = Marker.SPHERE
        marker.action = Marker.ADD
        marker.pose.position = estimate.point
        marker.pose.orientation.w = 1.
        marker.scale.x = marker.scale.y = marker.scale.z = .055
        marker.color.r = marker.color.a = 1.
        marker.lifetime.sec = 20
        self.marker.publish(marker)

    def detect(self):
        estimate = self.wait_for(self.camera.locate, 12., 'red cube in live RGB-D')
        self.mark_cube(estimate)
        p = estimate.point
        self.report(f'RGB-D estimate in base frame: x={p.x:.3f}, y={p.y:.3f}, z={p.z:.3f} m')
        return p

    def align_for_pickup(self):
        # Face the cube squarely and leave room for elbow motion.
        deadline = monotonic() + 18.
        stable = 0
        try:
            while monotonic() < deadline:
                frame = self.camera.color
                self.wait_for(lambda: self.camera.color is not frame, 3., 'new camera frame')
                target = self.wait_for(self.camera.locate, 3., 'cube during alignment').point
                command = TwistStamped()
                command.header.stamp = self.get_clock().now().to_msg()
                angle = atan2(target.y, target.x)
                if abs(angle) > .012:
                    command.twist.angular.z = max(-.24, min(.24, 1.6 * angle))
                elif target.x > .438:
                    command.twist.linear.x = min(.060, .8 * (target.x - .429))
                else:
                    stable += 1
                    if stable >= 3:
                        return self.detect()
                if command.twist.angular.z or command.twist.linear.x:
                    stable = 0
                self.velocity.publish(command)
            raise RuntimeError('Unable to center the cube before closing')
        finally:
            stop = TwistStamped()
            stop.header.stamp = self.get_clock().now().to_msg()
            self.velocity.publish(stop)

    def pick(self, original_height):
        for attempt in range(1, 4):
            self.report(f'Grasp attempt {attempt}: align using RGB-D')
            self.fingers(0.)
            try:
                p = self.align_for_pickup()
            except RuntimeError as error:
                if attempt == 3:
                    raise
                self.report(f'RGB-D alignment failed on attempt {attempt}: {error}. Reapproaching pickup.')
                self.navigate(PICKUP, 'Reapproach pickup')
                continue
            grip_height = max(.147, min(p.z + .003, .154))
            self.arm(joint_target(p.x, p.y, grip_height + .055), 'Move to pre-grasp')
            self.arm(joint_target(p.x, p.y, grip_height), 'Approach the cube')
            self.report('Close fingers')
            self.fingers(.039)
            closed_at = self.get_clock().now()
            self.wait_for(
                lambda: (self.get_clock().now() - closed_at).nanoseconds >= 800_000_000,
                5., 'gripper contact to settle')
            self.arm(joint_target(p.x, p.y, grip_height + .100), 'Lift cube', speed=.16)
            try:
                lifted = self.wait_for(
                    lambda: self.cube if self.cube and self.cube.z > original_height + .065 else None,
                    3., 'physical cube lift')
            except RuntimeError:
                if attempt == 3:
                    raise
                self.report(f'Cube remained on the stand. Re-observe after attempt {attempt}')
                self.fingers(0.)
                self.arm(TRAVEL, 'Clear camera view')
                continue
            self.report(f'Cube lift verified: z={lifted.z:.3f} m on attempt {attempt}')
            return

    def run(self):
        stage = self.get_parameter('stage').value
        self.report('Waiting for localization')
        self.wait_for(lambda: self.transforms.can_transform('map', 'base_link', Time()), 45., 'map → base_link')
        self.wait_for(self.navigation_ready, 45., 'active Nav2 navigator')
        self.navigate(PICKUP, 'Navigate to pickup')
        if stage == 'vision':
            self.detect()
            return
        original = self.wait_for(lambda: self.cube, 8., 'Gazebo verification pose')
        self.pick(original.z)
        if stage == 'pickup':
            return
        self.arm(joint_target(.43, 0., .26), 'Move to carry pose')
        self.navigate(DROPOFF, 'Navigate directly to drop-off', yaw=pi)
        self.wait_for(lambda: self.cube and self.cube.z > original.z + .060 and
                      hypot(self.cube.x - STAND[0], self.cube.y - STAND[1]) < .16,
                      5., 'cube retained en route')
        self.arm(joint_target(.48, 0., .155), 'Lower cube onto the drop-off stand')
        self.report('Open fingers')
        self.fingers(0.)
        self.arm(joint_target(.42, 0., .21), 'Retract arm clear of stand')
        self.wait_for(lambda: self.cube and .124 < self.cube.z < .172 and
                      abs(self.cube.x - STAND[0]) < .13 and abs(self.cube.y - STAND[1]) < .15,
                      8., 'cube resting on the delivery stand')
        self.report(f'Delivery verified: x={self.cube.x:.3f}, y={self.cube.y:.3f}, z={self.cube.z:.3f} m')
        self.arm(TRAVEL, 'Fold arm')
        self.back_away('delivery')
        self.navigate(HOME, 'Return home')
        pose = self.transforms.lookup_transform('map', 'base_link', Time()).transform.translation
        self.report(f'MISSION COMPLETE. Localization reports home error {hypot(pose.x - HOME[0], pose.y - HOME[1]):.3f} m')

    def stop(self):
        if self.active_goal is not None:
            future = self.active_goal.cancel_goal_async()
            rclpy.spin_until_future_complete(self, future, timeout_sec=2.)
        command = TwistStamped()
        command.header.stamp = self.get_clock().now().to_msg()
        self.velocity.publish(command)


def main():
    rclpy.init()
    node = Mission()
    try:
        node.run()
    except (RuntimeError, KeyboardInterrupt) as error:
        node.report(f'MISSION FAILED: {error}')
        node.stop()
        raise SystemExit(1)
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
