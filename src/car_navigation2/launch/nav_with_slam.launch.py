"""
SLAM + Navigation2 同时启动文件
实现边建图边导航功能

工作流程:
  SLAM Toolbox 实时建图 → 提供 /map → Nav2 导航

使用方法:
  ros2 launch car_navigation2 nav_with_slam.launch.py
  ros2 launch car_navigation2 nav_with_slam.launch.py use_sim_time:=true
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    # 获取包路径
    car_navigation2_dir = get_package_share_directory('car_navigation2')
    
    # 配置文件路径
    slam_params_file = os.path.join(
        car_navigation2_dir, 'config', 'slam_params.yaml')
    nav2_params_file = os.path.join(
        car_navigation2_dir, 'config', 'nav2_params.yaml')
    rviz_config_file = os.path.join(
        car_navigation2_dir, 'config', 'nav_slam.rviz')
    
    # Launch 参数
    use_sim_time = LaunchConfiguration('use_sim_time')
    slam_params = LaunchConfiguration('slam_params')
    nav2_params = LaunchConfiguration('nav2_params')
    
    return LaunchDescription([
        # 参数声明
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation clock if true'),
        
        DeclareLaunchArgument(
            'slam_params',
            default_value=slam_params_file,
            description='Full path to SLAM parameters file'),

        DeclareLaunchArgument(
            'nav2_params',
            default_value=nav2_params_file,
            description='Full path to Nav2 parameters file'),

        # SLAM Toolbox - 实时建图
        Node(
            package='slam_toolbox',
            executable='async_slam_toolbox_node',
            name='slam_toolbox',
            output='screen',
            parameters=[
                slam_params,
                {'use_sim_time': use_sim_time}
            ],
        ),

        # Nav2 导航栈 (复用共享模块)
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(car_navigation2_dir, 'launch', 'nav2_bringup.launch.py')
            ),
            launch_arguments={
                'use_sim_time': use_sim_time,
                'params_file': nav2_params,
                'autostart': 'true',
            }.items(),
        ),

        # RViz2 可视化
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config_file],
            parameters=[{'use_sim_time': use_sim_time}],
            output='screen'),
    ])
