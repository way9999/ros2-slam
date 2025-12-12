"""
使用方法:
  export LIBGL_ALWAYS_SOFTWARE=1
  ros2 launch car_bringup simulation.launch.py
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
    
    # 文件路径
    slam_params = os.path.join(pkg_car_navigation2, 'config', 'slam_params.yaml')
    nav2_params = os.path.join(pkg_car_navigation2, 'config', 'nav2_params.yaml')
    rviz_config = os.path.join(pkg_car_navigation2, 'config', 'nav_slam.rviz')
    
    # Launch 参数
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    
    return LaunchDescription([
        # 参数声明
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        
       
        # Gazebo 仿真 (复用 car_description/launch/gazebo.launch.py)
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(pkg_car_description, 'launch', 'gazebo.launch.py')
            ),
            launch_arguments={
                'use_sim_time': use_sim_time,
            }.items()
        ),
        
        # SLAM Toolbox - 延迟 5 秒启动
        TimerAction(
            period=5.0,
            actions=[
                Node(
                    package='slam_toolbox',
                    executable='async_slam_toolbox_node',
                    name='slam_toolbox',
                    output='screen',
                    parameters=[slam_params, {'use_sim_time': use_sim_time}],
                )
            ]
        ),
        
        # Nav2 导航栈 - 延迟 8 秒启动 (复用共享模块)
        TimerAction(
            period=8.0,
            actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        os.path.join(pkg_car_navigation2, 'launch', 'nav2_bringup.launch.py')
                    ),
                    launch_arguments={
                        'use_sim_time': use_sim_time,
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
                    parameters=[{'use_sim_time': use_sim_time}],
                    output='screen'
                ),
            ]
        ),
    ])
