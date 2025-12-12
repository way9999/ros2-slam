# 🖥️ ROS2 SLAM - 上位机导航系统

ROS2 Humble 导航工作空间，集成 SLAM、Nav2 和激光雷达驱动。

## 📋 功能

- **SLAM 建图** - SLAM Toolbox 实时建图
- **自主导航** - Nav2 + MPPI 控制器
- **激光雷达** - YDLidar 驱动 (WiFi 模式)
- **micro-ROS** - ESP32 底盘通信
- **Gazebo 仿真** - 完整仿真环境

## 📁 包结构

```
ros2_slam/src/
├── car_bringup/         # 启动文件入口
│   ├── launch/
│   │   ├── real_robot.launch.py    # 真实机器人 (WiFi 雷达)
│   │   └── simulation.launch.py    # Gazebo 仿真
│   └── src/
│       └── odom2tf.cpp             # 里程计转 TF
│
├── car_description/     # URDF 机器人模型
│   └── urdf/
│       ├── car.urdf                # 真实机器人
│       └── car_gazebo.urdf         # 仿真机器人
│
├── car_navigation2/     # Nav2 导航配置
│   ├── config/
│   │   ├── nav2_params.yaml        # 仿真参数 (use_sim_time: true)
│   │   ├── nav2_params_real.yaml   # 真实机器人参数 (use_sim_time: false)
│   │   ├── slam_params.yaml        # SLAM 仿真参数
│   │   └── slam_params_real.yaml   # SLAM 真实机器人参数
│   └── launch/
│       ├── slam.launch.py           # 纯建图 测试用例
│       ├── nav_with_slam.launch.py  # 边建图边导航
│       ├── navigation2.launch.py    # 预存地图导航
│       └── localization.launch.py   # 定位模式
│
├── micro-ROS-Agent/     # micro-ROS Agent
├── ros_serial2wifi/     # 串口转WiFi工具
└── ydlidar_ros2/        # YDLidar 驱动
```

## 📦 依赖安装

```bash
# ROS2 Humble
sudo apt install ros-humble-desktop

# Nav2
sudo apt install ros-humble-nav2-bringup \
                 ros-humble-nav2-bt-navigator \
                 ros-humble-nav2-controller \
                 ros-humble-nav2-planner \
                 ros-humble-nav2-behaviors \
                 ros-humble-nav2-costmap-2d \
                 ros-humble-nav2-smac-planner \
                 ros-humble-nav2-mppi-controller

# SLAM
sudo apt install ros-humble-slam-toolbox

# Gazebo
sudo apt install ros-humble-gazebo-ros-pkgs

# 其他
sudo apt install ros-humble-robot-state-publisher \
                 ros-humble-joint-state-publisher \
                 ros-humble-teleop-twist-keyboard
```

## 🚀 编译运行

```bash
cd ~/ros2_car/ros2_slam

# 编译
colcon build --symlink-install

# 加载环境
source install/setup.bash
```

## 🎮 Launch 文件

### 仿真模式

```bash
cd ~/ros2_car/ros2_slam
source install/setup.bash

# Gazebo + SLAM + Nav2 + RViz
ros2 launch car_bringup simulation.launch.py

# 虚拟机环境（需要软件渲染，避免 Gazebo 崩溃）
export LIBGL_ALWAYS_SOFTWARE=1
ros2 launch car_bringup simulation.launch.py
```

**仿真启动顺序：**
| 组件 | 延迟 | 说明 |
|------|------|------|
| Gazebo | 立即 | 3D 仿真环境 + 机器人 |
| RViz2 | 3秒 | 可视化界面 |
| SLAM Toolbox | 5秒 | 建图 |
| Nav2 导航栈 | 8秒 | 路径规划和控制 |

### 真实机器人

```bash
cd ~/ros2_car/ros2_slam
source install/setup.bash

# 启动 (WiFi 雷达模式)
ros2 launch car_bringup real_robot.launch.py
```

**真实机器人启动顺序：**
| 组件 | 延迟 | 说明 |
|------|------|------|
| robot_state_publisher | 立即 | 发布机器人模型 |
| joint_state_publisher | 立即 | 发布关节状态 |
| micro_ros_agent | 立即 | 连接 ESP32 (UDP:8888) |
| odom2tf | 立即 | 里程计转 TF |
| tcp_server | 立即 | 雷达 WiFi 服务 (TCP:8889) |
| ydlidar_node | 3秒 | 雷达驱动 |
| RViz2 | 3秒 | 可视化 |
| SLAM Toolbox | 5秒 | 建图 |
| Nav2 导航栈 | 8秒 | 导航 |

### 导航模式

```bash
# 纯 SLAM 建图
ros2 launch car_navigation2 slam.launch.py

# 边建图边导航
ros2 launch car_navigation2 nav_with_slam.launch.py

# 使用已有地图
ros2 launch car_navigation2 navigation2.launch.py map:=/path/to/map.yaml
```

### Launch 参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `tcp_port` | `8889` | 雷达 WiFi TCP 端口 |
| `virtual_serial` | `/tmp/tty_laser` | 虚拟串口路径 |

## 🔌 激光雷达配置 (WiFi 模式)

雷达通过 WiFi 转接板连接，工作流程：

```
雷达 → 串口 → 转接板 → WiFi → tcp_server → 虚拟串口(/tmp/tty_laser) → ydlidar_node → /scan
```

**转接板配置要求：**
- 工作模式: **TCP Client**
- 目标 IP: 上位机 IP
- 目标端口: **8889**
- 波特率: 115200

## ⚙️ 导航参数

### 真实机器人配置

配置文件: `src/car_navigation2/config/nav2_params_real.yaml`

关键参数：
- `use_sim_time: false` - 使用系统真实时间
- `robot_base_frame: base_footprint` - 机器人基础坐标系
- `footprint` - 机器人轮廓（用于碰撞检测）

### 仿真配置

配置文件: `src/car_navigation2/config/nav2_params.yaml`

关键参数：
- `use_sim_time: true` - 使用仿真时间

### 机器人尺寸

```yaml
local_costmap:
  robot_radius: 0.12      # 机器人半径 (m)
  inflation_radius: 0.35  # 膨胀半径 (m)
  footprint: "[ [0.12, 0.0], [0.08, 0.08], ... ]"  # 八边形轮廓
```

### MPPI 控制器

```yaml
FollowPath:
  vx_max: 0.5             # 最大线速度
  wz_max: 2.0             # 最大角速度
  ObstaclesCritic:
    critical_weight: 20.0 # 障碍物权重
    collision_cost: 10000.0
```

### 超声波集成

```yaml
range_sensor_layer:
  topics: ["/ultrasonic/front"]
  mark_threshold: 0.8
```

## 🗺️ 地图管理

### 保存地图

```bash
ros2 run nav2_map_server map_saver_cli -f ~/maps/my_map
```

### 加载地图

```bash
ros2 launch car_navigation2 navigation2.launch.py \
    map:=/home/user/maps/my_map.yaml
```

## 🎯 发送导航目标

### 方法 1: 命令行

```bash
ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose "
pose:
  header:
    frame_id: 'map'
  pose:
    position:
      x: 1.0
      y: 0.5
      z: 0.0
    orientation:
      w: 1.0
"
```

### 方法 2: RViz2

在 RViz2 工具栏中点击 **"2D Goal Pose"** 按钮，然后在地图上点击目标位置。

## 🔍 调试命令

```bash
# 检查话题
ros2 topic list
ros2 topic echo /scan --once
ros2 topic hz /odom

# 检查 TF
ros2 run tf2_tools view_frames

# 检查节点
ros2 node list

# 键盘遥控
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

## ❗ 常见问题

### micro-ROS Agent 启动失败

```bash
# 手动启动
ros2 run micro_ros_agent micro_ros_agent udp4 --port 8888

# 检查端口占用
ss -ulnp | grep 8888
```

### 雷达无数据

```bash
# 检查 TCP 服务器
ss -tlnp | grep 8889

# 检查虚拟串口
ls -la /tmp/tty_laser

# 检查话题
ros2 topic hz /scan
```

### 导航不工作

```bash
# 检查 TF 树完整性
ros2 run tf2_tools view_frames

# 应该看到: map → odom → base_footprint → base_link → ...

# 检查 Nav2 状态
ros2 lifecycle list /controller_server

# 设置初始位姿 (在 RViz2 中使用 2D Pose Estimate)
```

### SLAM 效果差

1. 降低移动速度
2. 检查里程计: `ros2 topic echo /odom`
3. 调整 `slam_params.yaml` 中的 `minimum_travel_distance`

### Gazebo 崩溃（虚拟机环境）

```bash
# 使用软件渲染
export LIBGL_ALWAYS_SOFTWARE=1
export SVGA_VGPU10=0
ros2 launch car_bringup simulation.launch.py
```

## 📚 配置文件说明

| 文件 | 说明 |
|------|------|
| `nav2_params.yaml` | 仿真 Nav2 参数 (use_sim_time: true) |
| `nav2_params_real.yaml` | 真实机器人 Nav2 参数 (use_sim_time: false) |
| `slam_params.yaml` | 仿真 SLAM 参数 |
| `slam_params_real.yaml` | 真实机器人 SLAM 参数 |
| `car.urdf` | 真实机器人 URDF 模型 |
| `car_gazebo.urdf` | 仿真机器人 URDF 模型 (包括 Gazebo 插件) |
