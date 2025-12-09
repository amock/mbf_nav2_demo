#!/usr/bin/env python3

# Copyright (c) 2024 Alexander Mock
#
# Licensed under the BSD-3-Clause License

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, SetEnvironmentVariable
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from nav2_common.launch import RewrittenYaml


def generate_launch_description():
    """
    Launch MBF navigation server with Nav2 costmaps and plugins.
    
    This includes:
    - Map server
    - AMCL localization  
    - MBF navigation server (mbf_nav2_nav)
    - Lifecycle manager
    """
    
    # Get package directory
    mbf_nav2_demo_dir = get_package_share_directory('mbf_nav2_demo')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')
    
    # Launch configuration variables
    namespace = LaunchConfiguration('namespace')
    use_sim_time = LaunchConfiguration('use_sim_time')
    autostart = LaunchConfiguration('autostart')
    params_file = LaunchConfiguration('params_file')
    map_yaml_file = LaunchConfiguration('map')
    
    # Map server uses the lifecycle manager's namespace, so we set it explicitly
    lifecycle_nodes = ['map_server', 'amcl']
    
    # Declare launch arguments
    declare_namespace_cmd = DeclareLaunchArgument(
        'namespace',
        default_value='',
        description='Top-level namespace')
    
    declare_use_sim_time_cmd = DeclareLaunchArgument(
        'use_sim_time',
        default_value='True',
        description='Use simulation clock if true')
    
    declare_autostart_cmd = DeclareLaunchArgument(
        'autostart',
        default_value='True',
        description='Automatically startup the nav2 stack')
    
    declare_params_file_cmd = DeclareLaunchArgument(
        'params_file',
        default_value=os.path.join(mbf_nav2_demo_dir, 'config', 'mbf_nav2_params.yaml'),
        description='Full path to the ROS2 parameters file to use')
    
    declare_map_yaml_cmd = DeclareLaunchArgument(
        'map',
        default_value=os.path.join(nav2_bringup_dir, 'maps', 'tb3_sandbox.yaml'),
        description='Full path to map yaml file to load')
    
    # Create our own temporary YAML with substituted values
    param_substitutions = {
        'use_sim_time': use_sim_time,
    }
    
    configured_params = RewrittenYaml(
        source_file=params_file,
        root_key=namespace,
        param_rewrites=param_substitutions,
        convert_types=True
    )
    
    # Nodes
    map_server_node = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        output='screen',
        parameters=[
            configured_params,
            {'yaml_filename': map_yaml_file}
        ]
    )
    
    amcl_node = Node(
        package='nav2_amcl',
        executable='amcl',
        name='amcl',
        output='screen',
        parameters=[configured_params]
    )
    
    mbf_nav2_node = Node(
        package='mbf_nav2_nav',
        executable='mbf_nav2_nav',
        name='mbf_nav2_nav',
        output='screen',
        parameters=[configured_params]
    )
    
    lifecycle_manager_node = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_navigation',
        output='screen',
        parameters=[
            {'use_sim_time': use_sim_time},
            {'autostart': autostart},
            {'node_names': lifecycle_nodes}
        ]
    )
    
    ld = LaunchDescription()
    
    # Set environment variables
    ld.add_action(SetEnvironmentVariable('RCUTILS_LOGGING_BUFFERED_STREAM', '1'))
    
    # Declare launch arguments
    ld.add_action(declare_namespace_cmd)
    ld.add_action(declare_use_sim_time_cmd)
    ld.add_action(declare_autostart_cmd)
    ld.add_action(declare_params_file_cmd)
    ld.add_action(declare_map_yaml_cmd)
    
    # Add nodes
    ld.add_action(map_server_node)
    ld.add_action(amcl_node)
    ld.add_action(mbf_nav2_node)
    ld.add_action(lifecycle_manager_node)
    
    return ld
