# MBF Nav2 Demo

This package demonstrates Move Base Flex (MBF) integration with Nav2 plugins using Turtlebot3 simulation. It provides a Nav2 getting-started-equivalent experience but uses the MBF navigation server instead of Nav2's navigation stack.

## Overview

This demo package showcases:
- **MBF Navigation Server** (`mbf_nav2_nav`) with Nav2 plugins
- **Dual Costmap Architecture**: Independent global and local costmaps
- **Nav2 Plugin Integration**: Direct use of Nav2 planners, controllers, and recovery behaviors
- **Turtlebot3 Simulation**: Gazebo world with AMCL localization

## Prerequisites

```bash
# Install Nav2 and Turtlebot3 packages
sudo apt install ros-jazzy-navigation2 ros-jazzy-nav2-bringup \
                 ros-jazzy-turtlebot3-gazebo ros-jazzy-turtlebot3-navigation2

# Set Turtlebot3 model
export TURTLEBOT3_MODEL=waffle
echo "export TURTLEBOT3_MODEL=waffle" >> ~/.bashrc
```

## Build

```bash
cd ~/mesh_nav_ws
colcon build --packages-select mbf_nav2_demo
source install/setup.bash
```

## Usage

### Launch Simulation with MBF Navigation

```bash
ros2 launch mbf_nav2_demo mbf_tb3_simulation_launch.py headless:=False
```

This launches:
1. Gazebo simulation with Turtlebot3 in a warehouse environment
2. AMCL localization
3. Map server with pre-built map
4. MBF navigation server with Nav2 costmaps and plugins
5. RViz with MBF panels

### Navigation Workflow

1. **Set Initial Pose**: Click "2D Pose Estimate" in RViz and set the robot's approximate location
2. **Set Navigation Goal**: Click "Nav2 Goal" (or use MBF goal tool) and click a target location
3. **Monitor Progress**: Watch the robot navigate using MBF's GetPath, ExePathNav, and Recovery actions

## Architecture

### Parameter Structure

```
mbf_nav2_nav/
├── global_costmap/         # Global costmap for planning
│   ├── plugins: [static_layer, obstacle_layer, inflation_layer]
│   └── ...
├── local_costmap/          # Local costmap for control
│   ├── plugins: [voxel_layer, inflation_layer]
│   └── ...
├── planners/
│   └── GridBased/          # NavFn planner plugin
├── controllers/
│   └── DWBFollower/        # DWB controller plugin
└── recovery_behaviors/
    └── [rotate, backup, wait]
```

### Plugin Loading

MBF supports three plugin types (checked in order):
1. **nav2_core**: Native Nav2 plugins (GlobalPlanner, Controller)
2. **mbf_nav2_core**: MBF-specific Nav2 wrappers
3. **mbf_simple_core**: Simple MBF plugins

## Files

- `launch/mbf_tb3_simulation_launch.py`: Main launch file (simulation + navigation)
- `launch/mbf_navigation_launch.py`: MBF navigation server only
- `config/mbf_nav2_params.yaml`: MBF and Nav2 parameters

## Comparison with Nav2

| Feature | Nav2 | MBF Nav2 Demo |
|---------|------|---------------|
| Navigation Server | nav2_bt_navigator | mbf_nav2_nav |
| Planner Action | ComputePathToPose | GetPath |
| Controller Action | FollowPath | ExePathNav |
| Recovery Action | Behavior | Recovery |
| Costmaps | Shared lifecycle | Independent MBF-managed |
| Plugins | nav2_core | nav2_core (auto-wrapped) |

## Troubleshooting

### Plugin Loading Issues
Check plugin names in `config/mbf_nav2_params.yaml` match installed plugins:
```bash
ros2 pkg list | grep nav2_
```

### Costmap Visualization
Enable costmap topics in RViz:
- `/mbf_nav2_nav/global_costmap/costmap`
- `/mbf_nav2_nav/local_costmap/costmap`

### MBF Action Feedback
Monitor MBF actions:
```bash
ros2 action list
ros2 action info /move_base_flex/get_path
```

## References

- [Nav2 Getting Started](https://docs.nav2.org/getting_started/)
- [Move Base Flex Documentation](http://wiki.ros.org/move_base_flex)
- [MBF Nav2 Integration](../mbf_nav2_nav/README.md)
