from geometry_msgs.msg import PoseStamped   # 初始化 /initialpose 话题要用到的消息接口类型
from nav2_simple_commander.robot_navigator import BasicNavigator   # 将上述 /initialpose 话题的消息接口类型 PoseStamped 转化为标准的类型
import rclpy

def main():
    rclpy.init()
    nav = BasicNavigator()
    init_pose = PoseStamped()   # 本质上是一个ros节点
    init_pose.header.frame_id = "map"
    init_pose.header.stamp = nav.get_clock().now().to_msg()
    init_pose.pose.position.x = 0.0
    init_pose.pose.position.y = 0.0
    init_pose.pose.orientation.w = 1.0
    nav.setInitialPose(init_pose)   # 转化成初始化点
    nav.waitUntilNav2Active()   # 等待导航可用
    rclpy.spin(nav)
    rclpy.shutdown()