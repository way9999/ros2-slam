#!/bin/bash
# =============================================================================
# Car Navigation2 依赖安装脚本
# 用于安装高级导航功能所需的 ROS2 包
# =============================================================================

set -e

echo "=============================================="
echo "  Car Navigation2 依赖安装脚本"
echo "=============================================="

# 检测 ROS2 版本
if [ -z "$ROS_DISTRO" ]; then
    echo "错误: 未检测到 ROS2 环境，请先 source ROS2 setup.bash"
    exit 1
fi

echo "检测到 ROS2 版本: $ROS_DISTRO"
echo ""

echo "正在更新软件源..."
sudo apt update

echo ""
echo "正在安装 Nav2 核心组件..."
sudo apt install -y \
    ros-${ROS_DISTRO}-nav2-bringup \
    ros-${ROS_DISTRO}-nav2-bt-navigator \
    ros-${ROS_DISTRO}-nav2-controller \
    ros-${ROS_DISTRO}-nav2-planner \
    ros-${ROS_DISTRO}-nav2-behaviors \
    ros-${ROS_DISTRO}-nav2-costmap-2d \
    ros-${ROS_DISTRO}-nav2-lifecycle-manager \
    ros-${ROS_DISTRO}-nav2-map-server \
    ros-${ROS_DISTRO}-nav2-waypoint-follower \
    ros-${ROS_DISTRO}-nav2-velocity-smoother \
    ros-${ROS_DISTRO}-nav2-smoother \
    ros-${ROS_DISTRO}-nav2-collision-monitor \
    ros-${ROS_DISTRO}-nav2-amcl

echo ""
echo "正在安装高级路径规划器..."
sudo apt install -y \
    ros-${ROS_DISTRO}-nav2-smac-planner \
    ros-${ROS_DISTRO}-nav2-theta-star-planner \
    ros-${ROS_DISTRO}-nav2-navfn-planner

echo ""
echo "正在安装 MPPI 控制器..."
sudo apt install -y ros-${ROS_DISTRO}-nav2-mppi-controller || {
    echo "警告: MPPI 控制器可能不可用于 $ROS_DISTRO"
    echo "将使用 DWB 控制器作为后备方案"
}

echo ""
echo "正在安装 SLAM Toolbox..."
sudo apt install -y ros-${ROS_DISTRO}-slam-toolbox

echo ""
echo "正在安装可视化工具..."
sudo apt install -y ros-${ROS_DISTRO}-rviz2

echo ""
echo "=============================================="
echo "  安装完成！"
echo "=============================================="
echo ""
echo "使用方法："
echo ""
echo "1. 仅 SLAM 建图："
echo "   ros2 launch car_navigation2 slam.launch.py"
echo ""
echo "2. SLAM + 导航（边建图边导航）："
echo "   ros2 launch car_navigation2 nav_with_slam.launch.py"
echo ""
echo "3. 使用已有地图导航："
echo "   ros2 launch car_navigation2 navigation2.launch.py map:=/path/to/map.yaml"
echo ""
echo "4. 定位模式（使用已保存的 SLAM 地图）："
echo "   ros2 launch car_navigation2 localization.launch.py map_file:=/path/to/map.posegraph"
echo ""

