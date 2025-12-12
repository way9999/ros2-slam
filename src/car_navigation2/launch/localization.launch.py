"""
定位模式启动文件
使用 SLAM Toolbox 进行定位（需要已有地图）
"""
import os
import launch
import launch_ros
from ament_index_python.packages import get_package_share_directory
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument


def generate_launch_description():
    # 获取包路径
    car_navigation2_dir = get_package_share_directory('car_navigation2')
    
    # 配置文件路径
    slam_params_file = os.path.join(
        car_navigation2_dir, 'config', 'slam_params.yaml')
    
    # Launch 参数
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')
    map_file = LaunchConfiguration('map_file', default='')
    
    return launch.LaunchDescription([
        # 声明 Launch 参数
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation clock if true'),
        
        DeclareLaunchArgument(
            'map_file',
            default_value='',
            description='Full path to the serialized map file (.posegraph)'),

        # SLAM Toolbox 定位模式
        launch_ros.actions.Node(
            package='slam_toolbox',
            executable='localization_slam_toolbox_node',
            name='slam_toolbox',
            output='screen',
            parameters=[
                slam_params_file,
                {
                    'use_sim_time': use_sim_time,
                    'mode': 'localization',
                    'map_file_name': map_file,
                    'map_start_at_dock': True,
                }
            ],
        ),

        # RViz2 可视化
        launch_ros.actions.Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', os.path.join(car_navigation2_dir, 'config', 'slam.rviz')],
            parameters=[{'use_sim_time': use_sim_time}],
            output='screen'),
    ])

