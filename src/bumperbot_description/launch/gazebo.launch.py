import os
from ament_index_python import get_package_share_directory
from pathlib import Path
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, SetEnvironmentVariable, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    # Lấy đường dẫn tới package chứa mô hình URDF
    robot_description_dir = get_package_share_directory('bumperbot_description')
    
    # Tham số đầu vào để chọn mô hình
    model_arg = DeclareLaunchArgument(
        name='model',
        default_value=os.path.join(robot_description_dir, "urdf", 'bumperbot.urdf.xacro'),
        description='Path to the robot URDF model file'
    )

    # Chuyển xacro sang URDF
    robot_description = ParameterValue(
        Command(['xacro ', LaunchConfiguration('model')]),
        value_type=str
    )

    # Node robot_state_publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{"robot_description": robot_description}]
    )

    # Đặt đường dẫn chứa mô hình Gazebo
    gazebo_resources_path = SetEnvironmentVariable(
        name='GAZEBO_MODEL_PATH',
        value=str(Path(robot_description_dir).parent.resolve())
    )

    # Include launch file khởi động Gazebo Classic
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')
        ]),
        launch_arguments={'verbose': 'true'}.items()
    )

    # Node spawn entity vào world
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-topic', 'robot_description',
            '-entity', 'bumperbot',
        ],
        output='screen'
    )

    return LaunchDescription([
        model_arg,
        robot_state_publisher,
        gazebo_resources_path,
        gazebo,
        spawn_entity,
    ])

