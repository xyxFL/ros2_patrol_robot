from geometry_msgs.msg import PoseStamped   # 初始化 /initialpose 话题要用到的消息接口类型
from nav2_simple_commander.robot_navigator import BasicNavigator   # 将上述 /initialpose 话题的消息接口类型 PoseStamped 转化为标准的类型
import rclpy

def main():
    rclpy.init()
    nav = BasicNavigator()
    nav.waitUntilNav2Active()   # 等待导航可用
    goal_poses = []
    goal_pose1 = PoseStamped()   # 本质上是一个ros节点
    goal_pose1.header.frame_id = "map"
    goal_pose1.header.stamp = nav.get_clock().now().to_msg()
    goal_pose1.pose.position.x = 2.0
    goal_pose1.pose.position.y = 1.0
    goal_pose1.pose.orientation.w = 1.0
    goal_poses.append(goal_pose1)
    goal_pose2 = PoseStamped()   # 本质上是一个ros节点
    goal_pose2.header.frame_id = "map"
    goal_pose2.header.stamp = nav.get_clock().now().to_msg()
    goal_pose2.pose.position.x = 0.0
    goal_pose2.pose.position.y = 1.0
    goal_pose2.pose.orientation.w = 1.0
    goal_poses.append(goal_pose2)
    goal_pose3 = PoseStamped()   # 本质上是一个ros节点
    goal_pose3.header.frame_id = "map"
    goal_pose3.header.stamp = nav.get_clock().now().to_msg()
    goal_pose3.pose.position.x = 0.0
    goal_pose3.pose.position.y = 0.0
    goal_pose3.pose.orientation.w = 1.0
    goal_poses.append(goal_pose3)

    nav.followWaypoints(goal_poses)   # 路点导航到目标点
    while not nav.isTaskComplete():
        feedback = nav.getFeedback()
        nav.get_logger().info(f'路点编号：{feedback.current_waypoint}')
        # nav.cancelTask()  # 超时取消
    result = nav.getResult()
    nav.get_logger().info(f'导航结果：{result}')

    # rclpy.spin(nav)
    # rclpy.shutdown()