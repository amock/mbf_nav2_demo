#!/usr/bin/env python3

# Copyright (c) 2024 Alexander Mock
#
# Licensed under the BSD-3-Clause License

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    """
    Launch Turtlebot3 simulation with MBF navigation.
    
    This is equivalent to Nav2's tb3_simulation_launch.py but uses MBF instead.
    """
    
    # Get package directories
    mbf_nav2_demo_dir = get_package_share_directory('mbf_nav2_demo')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')
    turtlebot3_gazebo_dir = get_package_share_directory('turtlebot3_gazebo')
    
    # Paths to configuration files
    map_yaml_file = os.path.join(nav2_bringup_dir, 'maps', 'tb3_sandbox.yaml')
    nav2_params_file = os.path.join(mbf_nav2_demo_dir, 'config', 'mbf_nav2_params.yaml')
    rviz_config_file = os.path.join(mbf_nav2_demo_dir, 'config', 'mbf_nav2.rviz')
    
    # Check if custom RViz config exists, otherwise use nav2_bringup default
    if not os.path.exists(rviz_config_file):
        rviz_config_file = os.path.join(nav2_bringup_dir, 'rviz', 'nav2_default_view.rviz')
    
    world_file = os.path.join(turtlebot3_gazebo_dir, 'worlds', 'turtlebot3_world.world')
    
    # Launch configuration variables
    headless = LaunchConfiguration('headless')
    use_sim_time = LaunchConfiguration('use_sim_time')
    use_simulator = LaunchConfiguration('use_simulator')
    world = LaunchConfiguration('world')
    
    # Declare launch arguments
    declare_headless_cmd = DeclareLaunchArgument(
        'headless',
        default_value='False',
        description='Whether to execute gzclient (GUI)')
    
    declare_use_sim_time_cmd = DeclareLaunchArgument(
        'use_sim_time',
        default_value='True',
        description='Use simulation clock if true')
    
    declare_use_simulator_cmd = DeclareLaunchArgument(
        'use_simulator',
        default_value='True',
        description='Whether to start the simulator')
    
    declare_world_cmd = DeclareLaunchArgument(
        'world',
        default_value=world_file,
        description='Full path to world model file to load')
    
    # Launch Gazebo simulator
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(turtlebot3_gazebo_dir, 'launch', 'turtlebot3_world.launch.py')
        ),
        condition=IfCondition(use_simulator),
        launch_arguments={
            'headless': headless,
            'use_sim_time': use_sim_time,
        }.items()
    )
    
    # Launch MBF navigation
    mbf_navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(mbf_nav2_demo_dir, 'launch', 'mbf_navigation_launch.py')
        ),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'params_file': nav2_params_file,
            'map': map_yaml_file,
        }.items()
    )
    
    # Launch RViz
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_file],
        parameters=[{'use_sim_time': use_sim_time}],
        output='screen'
    )
    
    ld = LaunchDescription()
    
    # Declare launch arguments
    ld.add_action(declare_headless_cmd)
    ld.add_action(declare_use_sim_time_cmd)
    ld.add_action(declare_use_simulator_cmd)
    ld.add_action(declare_world_cmd)
    
    # Add nodes
    ld.add_action(gazebo)
    ld.add_action(mbf_navigation)
    ld.add_action(rviz)
    
    return ld
