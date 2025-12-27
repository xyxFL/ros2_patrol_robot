import rclpy
from geometry_msgs.msg import PoseStamped,Pose   # 初始化 /initialpose 话题要用到的消息接口类型
from nav2_simple_commander.robot_navigator import BasicNavigator   # 将上述 /initialpose 话题的消息接口类型 PoseStamped 转化为标准的类型
from rclpy.node import Node
import rclpy.time
from tf2_ros import TransformListener,Buffer  # 坐标监听器
from tf_transformations import euler_from_quaternion,quaternion_from_euler    # 四元数转欧拉角函数,欧拉角转四元数函数
import math # 角度转弧度函数
from autopatrol_interfaces.srv import SpeechText
from sensor_msgs.msg import Image  # 要订阅来自相机传感器的话题，所以需要导入相关的消息接口
from cv_bridge import CvBridge  # 进行图像格式的转换，把ros里的消息格式的图像转换为opencv格式的图像
import cv2  # 利用opencv进行图像的保存

class PatrolNode(BasicNavigator):
    def __init__(self, node_name='patrol_node'):
        super().__init__(node_name)
        self.declare_parameter('initial_point', [0.0, 0.0, 0.0])
        self.declare_parameter('target_points', [0.0, 0.0, 0.0, 1.0, 1.0, 1.57])
        self.declare_parameter('img_save_path', '')
        self.initial_point = self.get_parameter('initial_point').value
        self.target_points = self.get_parameter('target_points').value
        self.img_save_path = self.get_parameter('img_save_path').value
        self.buffer = Buffer()
        self.broadcaster = TransformListener(self.buffer,self)  # 把订阅的话题（监听的机器人位置坐标信息）放到缓冲区buffer里面
        self.speech_client = self.create_client(SpeechText,'speech_text')   # 创建语音播报的客户端
        self.cv_bridge = CvBridge()
        self.latest_img = None
        self.img_sub = self.create_subscription(Image, '/camera_sensor/image_raw', self.img_callback,1)

    def img_callback(self,msg):
        self.latest_img = msg

    def record_img(self):
        if self.latest_img is not None:
            pose = self.get_current_pose()
            cv_image = self.cv_bridge.imgmsg_to_cv2(self.latest_img)
            cv2.imwrite(f'{self.img_save_path}img_{pose.translation.x:3.2f}_{pose.translation.y:3.2f}.png', cv_image)

    def get_pose_by_xyyaw(self, x, y, yaw):
        """
        return PoseStamped对象
        """
        pose = PoseStamped()   # 本质上是一个ros节点
        pose.header.frame_id = "map"
        pose.pose.position.x = x
        pose.pose.position.y = y
        quat = quaternion_from_euler(0,0,yaw)
        # 返回顺序是xyzw
        pose.pose.orientation.x = quat[0]
        pose.pose.orientation.y = quat[1]
        pose.pose.orientation.z = quat[2]
        pose.pose.orientation.w = quat[3]
        return pose
        

    def init_robot_pose(self):
        """
        初始化机器人的位姿
        """
        self.initial_point = self.get_parameter('initial_point').value
        init_pose = self.get_pose_by_xyyaw(self.initial_point[0],self.initial_point[1],self.initial_point[2])
        self.setInitialPose(init_pose)   # 转化成初始化点
        self.waitUntilNav2Active()   # 等待导航可用

    def get_target_points(self):
        """
        通过参数值获取目标点的集合
        """
        points = []
        self.target_points = self.get_parameter('target_points').value
        for index in range(int(len(self.target_points)/3)):
            x = self.target_points[index*3]
            y = self.target_points[index*3+1]
            yaw = self.target_points[index*3+2]
            points.append([x,y,yaw])
            self.get_logger().info(f'获取到目标点{index}->{x},{y},{yaw}')
        return points

    def nav_to_pose(self,target_point):
        """
        导航到目标点
        """
        self.goToPose(target_point)   # 导航到目标点
        while not self.isTaskComplete():
            feedback = self.getFeedback()
            self.get_logger().info(f'剩余距离：{feedback.distance_remaining}')
        result = self.getResult()
        self.get_logger().info(f'导航结果：{result}')

    def get_current_pose(self):
        """
        获取机器人当前的位置
        """
        while rclpy.ok():
            try:
                result = self.buffer.lookup_transform('map','base_footprint',rclpy.time.Time(seconds=0),rclpy.time.Duration(seconds=1.0))
                transform = result.transform
                self.get_logger().info(f'平移：{transform.translation}')
                return transform
            except Exception as e:
                self.get_logger().warn(f'获取坐标变换失败，原因:{str(e)}')

    def speech_text(self, text):
        """
        调用服务合成语音
        """
        while not self.speech_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('语音合成服务未上线，等待中...')

        request = SpeechText.Request()
        request.text = text
        future = self.speech_client.call_async(request)
        rclpy.spin_until_future_complete(self,future)
        if future.result() is not None:
            response = future.result()
            if response.result == True:
                self.get_logger().info(f'语音合成成功{text}')
            else:
                self.get_logger().warn(f'语音合成失败{text}')
        else:
            self.get_logger().warn(f'语音合成服务响应失败')


def main():
    rclpy.init()
    patrol = PatrolNode()   # 节点
    patrol.speech_text('正在准备初始化机器人位置')
    patrol.init_robot_pose()
    patrol.speech_text('位置初始化完成')

    while rclpy.ok():
        points = patrol.get_target_points()
        for point in points:
            x,y,yaw = point[0],point[1],point[2]
            target_pose = patrol.get_pose_by_xyyaw(x,y,yaw)
            patrol.speech_text(f'正在准备前往{x},{y}目标点')
            patrol.nav_to_pose(target_pose)
            patrol.speech_text(f'已经到达目标点{x},{y}，正在准备拍照记录图像')
            patrol.record_img()
            patrol.speech_text(f'图像已记录')

    rclpy.shutdown()