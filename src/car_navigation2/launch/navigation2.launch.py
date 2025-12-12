"""
Navigation2 高级导航启动文件
包含:Smac Hybrid A* + MPPI 控制器
"""
import os
import launch
import launch_ros
from ament_index_python.packages import get_package_share_directory
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    # 获取包路径
    car_navigation2_dir = get_package_share_directory('car_navigation2')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')
    
    # 配置文件路径
    nav2_params_file = os.path.join(
        car_navigation2_dir, 'config', 'nav2_params.yaml')
    rviz_config_dir = os.path.join(
        nav2_bringup_dir, 'rviz', 'nav2_default_view.rviz')
    
    # Launch 参数
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    map_yaml_path = LaunchConfiguration(
        'map', default=os.path.join(car_navigation2_dir, 'maps', 'room.yaml'))
    nav2_param_path = LaunchConfiguration(
        'params_file', default=nav2_params_file)
    planner = LaunchConfiguration('planner', default='SmacHybrid')

    return launch.LaunchDescription([
         
        # 声明 Launch 参数
        DeclareLaunchArgument(
            'use_sim_time', 
            default_value='true',
            description='Use simulation (Gazebo) clock if true'),
        
        DeclareLaunchArgument(
            'map', 
            default_value=map_yaml_path,
            description='Full path to map file to load'),
        
        DeclareLaunchArgument(
            'params_file', 
            default_value=nav2_param_path,
            description='Full path to param file to load'),
        
        DeclareLaunchArgument(
            'planner',
            default_value='SmacHybrid',
            description='Planner plugin to use: GridBased, SmacHybrid, or ThetaStar'),

         
        # 启动 Nav2 导航栈 
        launch.actions.IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                [nav2_bringup_dir, '/launch', '/bringup_launch.py']),
            launch_arguments={
                'map': map_yaml_path,
                'use_sim_time': use_sim_time,
                'params_file': nav2_param_path
            }.items(),
        ),
        
         
        # RViz2 可视化
        launch_ros.actions.Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config_dir],
            parameters=[{'use_sim_time': use_sim_time}],
            output='screen'),
    ])
