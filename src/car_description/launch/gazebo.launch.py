"""
Gazebo 仿真启动文件
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, ExecuteProcess
from launch.substitutions import LaunchConfiguration, Command
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro


def generate_launch_description():
    # 获取包路径
    pkg_car_description = get_package_share_directory('car_description')
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')
    
    # URDF 文件路径
    urdf_file = os.path.join(pkg_car_description, 'urdf', 'car_gazebo.urdf')
    world_file = os.path.join(pkg_car_description, 'worlds', 'house.world')
    
    # 处理 xacro
    robot_description = Command(['xacro ', urdf_file])
    
    # Launch 参数
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    x_pose = LaunchConfiguration('x_pose', default='0.0')
    y_pose = LaunchConfiguration('y_pose', default='0.0')
    
    return LaunchDescription([
        # 声明参数
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument('x_pose', default_value='0.0'),
        DeclareLaunchArgument('y_pose', default_value='0.0'),
        
        # 启动 Gazebo
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(pkg_gazebo_ros, 'launch', 'gazebo.launch.py')
            ),
            launch_arguments={'world': world_file}.items()
        ),
        
        # 发布机器人描述
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{
                'robot_description': robot_description,
                'use_sim_time': use_sim_time
            }]
        ),
        
        # 在 Gazebo 中生成机器人
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            name='spawn_entity',
            output='screen',
            arguments=[
                '-entity', 'car',
                '-topic', 'robot_description',
                '-x', x_pose,
                '-y', y_pose,
                '-z', '0.1'
            ]
        ),
        
        # 关节发布
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher',
            parameters=[{'use_sim_time': use_sim_time}]
        ),
    ])

