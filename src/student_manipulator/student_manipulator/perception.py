"""Depth-project the largest red blob into the robot base frame."""

import cv2
from cv_bridge import CvBridge
from geometry_msgs.msg import PointStamped
import numpy as np
from rclpy.qos import qos_profile_sensor_data
from rclpy.time import Time
from sensor_msgs.msg import CameraInfo, Image
from tf2_geometry_msgs import do_transform_point
from tf2_ros import TransformException


class CubeCamera:
    def __init__(self, node, transforms):
        self.transforms = transforms
        self.bridge = CvBridge()
        self.color = self.depth = self.info = None
        node.create_subscription(Image, '/rgbd/image', self._color, qos_profile_sensor_data)
        node.create_subscription(Image, '/rgbd/depth_image', self._depth, qos_profile_sensor_data)
        node.create_subscription(CameraInfo, '/rgbd/camera_info', self._info, qos_profile_sensor_data)

    def _color(self, msg):
        self.color = msg

    def _depth(self, msg):
        self.depth = msg

    def _info(self, msg):
        self.info = msg

    def locate(self):
        if self.color is None or self.depth is None or self.info is None:
            return None
        if abs(self.color.header.stamp.sec - self.depth.header.stamp.sec +
               (self.color.header.stamp.nanosec - self.depth.header.stamp.nanosec) * 1e-9) > .13:
            return None
        hsv = cv2.cvtColor(self.bridge.imgmsg_to_cv2(self.color, 'bgr8'), cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, (0, 120, 65), (10, 255, 255))
        mask |= cv2.inRange(hsv, (170, 120, 65), (179, 255, 255))
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return None
        outline = max(contours, key=cv2.contourArea)
        if cv2.contourArea(outline) < 35:
            return None
        region = np.zeros_like(mask)
        cv2.drawContours(region, [outline], -1, 255, cv2.FILLED)
        region = cv2.erode(region, np.ones((3, 3), np.uint8))
        depth = self.bridge.imgmsg_to_cv2(self.depth, 'passthrough')
        if depth.shape != region.shape:
            return None
        yy, xx = np.where((region > 0) & np.isfinite(depth) & (depth > .08) & (depth < 2.0))
        if len(xx) < 12:
            return None
        z = float(np.median(depth[yy, xx]))
        fx, _, cx, _, fy, cy, *_ = self.info.k
        point = PointStamped()
        point.header.frame_id = 'camera_optical'
        point.header.stamp = self.color.header.stamp
        point.point.x = (float(np.median(xx)) - cx) * z / fx
        point.point.y = (float(np.median(yy)) - cy) * z / fy
        point.point.z = z
        try:
            transform = self.transforms.lookup_transform(
                'base_link', 'camera_optical', Time())
        except TransformException:
            return None
        center = do_transform_point(point, transform)
        # The depth camera sees the near face. Add half the known cube width
        # along the approach direction to estimate the cube center.
        center.point.x += .021
        return center
