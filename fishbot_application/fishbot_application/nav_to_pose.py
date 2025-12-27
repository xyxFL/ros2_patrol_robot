from geometry_msgs.msg import PoseStamped   # 初始化 /initialpose 话题要用到的消息接口类型
from nav2_simple_commander.robot_navigator import BasicNavigator   # 将上述 /initialpose 话题的消息接口类型 PoseStamped 转化为标准的类型
import rclpy

def main():
    rclpy.init()
    nav = BasicNavigator()
    nav.waitUntilNav2Active()   # 等待导航可用
    goal_pose = PoseStamped()   # 本质上是一个ros节点
    goal_pose.header.frame_id = "map"
    goal_pose.header.stamp = nav.get_clock().now().to_msg()
    goal_pose.pose.position.x = 2.0
    goal_pose.pose.position.y = 1.0
    goal_pose.pose.orientation.w = 1.0
    nav.goToPose(goal_pose)   # 导航到目标点
    while not nav.isTaskComplete():
        feedback = nav.getFeedback()
        nav.get_logger().info(f'剩余距离：{feedback.distance_remaining}')
    result = nav.getResult()
    nav.get_logger().info(f'导航结果：{result}')

    # rclpy.spin(nav)
    # rclpy.shutdown()