"""
真实机器人启动文件
ESP32 + SLAM + Nav2 + RViz2

WiFi 模式工作流程:
  雷达 → 串口 → 转接板 → WiFi → tcp_server → 虚拟串口 → ydlidar_node → /scan

启动命令:
  ros2 launch car_bringup real_robot.launch.py
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.substitutions import LaunchConfiguration
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    # 获取包路径
    pkg_car_description = get_package_share_directory('car_description')
    pkg_car_navigation2 = get_package_share_directory('car_navigation2')
    pkg_ydlidar = get_package_share_directory('ydlidar')
    
    # 文件路径
    urdf_file = os.path.join(pkg_car_description, 'urdf', 'car.urdf')
    nav2_params = os.path.join(pkg_car_navigation2, 'config', 'nav2_params_real.yaml')
    slam_params = os.path.join(pkg_car_navigation2, 'config', 'slam_params_real.yaml')
    rviz_config = os.path.join(pkg_car_navigation2, 'config', 'nav_slam.rviz')
    ydlidar_params = os.path.join(pkg_ydlidar, 'params', 'ydlidar.yaml')
    
    # 读取 URDF 文件内容
    with open(urdf_file, 'r') as f:
        robot_description = f.read()
    
    # Launch 参数
    tcp_port = LaunchConfiguration('tcp_port', default='8889')
    virtual_serial = LaunchConfiguration('virtual_serial', default='/tmp/tty_laser')
    
    return LaunchDescription([
         
        # 参数声明
         
        DeclareLaunchArgument('tcp_port', default_value='8889',
                              description='TCP 服务器端口'),
        DeclareLaunchArgument('virtual_serial', default_value='/tmp/tty_laser',
                              description='虚拟串口路径'),
        
         
        # 机器人描述
         
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{
                'use_sim_time': False,
                'robot_description': robot_description
            }]
        ),
        
        # Joint State Publisher - 发布轮子关节状态 (用于完整的 TF 树)
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher',
            output='screen',
            parameters=[{'use_sim_time': False}]
        ),
        
         
        # micro-ROS Agent (连接 ESP32)
         
        Node(
            package='micro_ros_agent',
            executable='micro_ros_agent',
            name='micro_ros_agent',
            arguments=['udp4', '--port', '8888'],
            output='screen'
        ),
        
        # Odom to TF
        Node(
            package='car_bringup',
            executable='odom2tf',
            name='odom2tf',
            output='screen'
        ),
        
         
        # 激光雷达 (YDLidar) - WiFi 模式
         
        
        # TCP 服务器 (接收转接板数据，创建虚拟串口)
        Node(
            package='ros_serial2wifi',
            executable='tcp_server',
            name='lidar_tcp_server',
            output='screen',
            parameters=[{
                'tcp_port': tcp_port,
                'serial_port': virtual_serial,
            }],
        ),
        
        # YDLidar 节点 (延迟启动，等待虚拟串口创建)
        TimerAction(
            period=3.0,
            actions=[
                Node(
                    package='ydlidar',
                    executable='ydlidar_node',
                    name='ydlidar_node',
                    output='screen',
                    parameters=[ydlidar_params, {'port': virtual_serial}],
                ),
            ]
        ),
        # SLAM Toolbox
        TimerAction(
            period=5.0,
            actions=[
                Node(
                    package='slam_toolbox',
                    executable='async_slam_toolbox_node',
                    name='slam_toolbox',
                    output='screen',
                    parameters=[slam_params, {'use_sim_time': False}],
                )
            ]
        ),
        
        # Nav2 导航栈
        TimerAction(
            period=8.0,
            actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        os.path.join(pkg_car_navigation2, 'launch', 'nav2_bringup.launch.py')
                    ),
                    launch_arguments={
                        'use_sim_time': 'false',
                        'params_file': nav2_params,
                        'autostart': 'true',
                    }.items(),
                ),
            ]
        ),
        
         
        # RViz2
        TimerAction(
            period=3.0,
            actions=[
                Node(
                    package='rviz2',
                    executable='rviz2',
                    name='rviz2',
                    arguments=['-d', rviz_config],
                    parameters=[{'use_sim_time': False}],
                    output='screen'
                ),
            ]
        ),
    ])
