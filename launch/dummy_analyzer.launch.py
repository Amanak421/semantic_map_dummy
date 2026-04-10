import os
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    ld = LaunchDescription()

    # UAV Name for namespacing
    uav_name = LaunchConfiguration('uav_name')
    ld.add_action(DeclareLaunchArgument(
        'uav_name',
        default_value=os.getenv('UAV_NAME', 'uav1'),
        description="The uav name used for namespacing",
    ))

    # Log Level
    ld.add_action(DeclareLaunchArgument(
        'log_level', 
        default_value='info',
        description="Logging level (info, debug, etc.)"
    ))

    # The Dummy Analyzer Node
    # Note: Since this is a Python node, we use launch_ros.actions.Node
    dummy_analyzer_node = Node(
        package='semantic_dummy',
        executable='dummy_analyzer', # This must match the name in setup.py entry_points
        name='semantic_dummy_analyzer',
        namespace=uav_name,
        output='screen',
        arguments=['--ros-args', '--log-level', LaunchConfiguration('log_level')],
        # Remapping the internal service names to the ones the BT executor expects
        remappings=[
            ('analyze_semantic_map', 'dummy_analyzer/where_is_object_in_map'),
            ('semantic_analysis_result', 'dummy_analyzer/object_detection'),
            ('semantic_map_markers', 'dummy_analyzer/vis_markers')
        ]
    )

    ld.add_action(dummy_analyzer_node)

    return ld
