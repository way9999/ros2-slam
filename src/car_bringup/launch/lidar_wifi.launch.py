"""
YDLidar X2 WiFi 无线雷达启动文件 (测试)

工作流程:
  雷达 → 串口 → 转接板 → WiFi → tcp_server → 虚拟串口 → ydlidar_node → /scan

使用方法:
  ros2 launch car_bringup lidar_wifi.launch.py
  ros2 launch car_bringup lidar_wifi.launch.py tcp_port:=8889
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, TimerAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg_ydlidar = get_package_share_directory('ydlidar')
    ydlidar_params = os.path.join(pkg_ydlidar, 'params', 'ydlidar.yaml')
    
    tcp_port = LaunchConfiguration('tcp_port')
    serial_port = LaunchConfiguration('serial_port')
    
    return LaunchDescription([
        DeclareLaunchArgument('tcp_port', default_value='8889',
                              description='TCP 服务器端口'),
        DeclareLaunchArgument('serial_port', default_value='/tmp/tty_laser',
                              description='虚拟串口路径'),
        
        # TCP Server (转接板驱动)
        Node(
            package='ros_serial2wifi',
            executable='tcp_server',
            name='lidar_tcp_server',
            output='screen',
            parameters=[{'tcp_port': tcp_port, 'serial_port': serial_port}],
        ),
        
        # YDLidar 驱动
        TimerAction(
            period=2.0,
            actions=[
                Node(
                    package='ydlidar',
                    executable='ydlidar_node',
                    name='ydlidar_node',
                    output='screen',
                    parameters=[ydlidar_params, {'port': serial_port}],
                ),
            ]
        ),
    ])

