import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from nav2_common.launch import RewrittenYaml


def generate_launch_description():
    base_dir = os.path.dirname(os.path.abspath(__file__))

    gazebo_ros_dir = get_package_share_directory('gazebo_ros')
    tb3_gazebo_dir = get_package_share_directory('turtlebot3_gazebo')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')

    tb3_models_dir = os.path.join(tb3_gazebo_dir, 'models')
    existing_model_path = os.environ.get('GAZEBO_MODEL_PATH', '')
    model_paths = [p for p in [base_dir, tb3_models_dir, existing_model_path] if p]

    world_file = os.path.join(base_dir, 'pist.world')
    map_file = os.path.join(base_dir, 'yarisma_pisti.yaml')
    params_file = os.path.join(base_dir, 'nav2_params_duzeltilmis.yaml')
    keepout_file = os.path.join(base_dir, 'keepout_mask.yaml')

    configured_params = RewrittenYaml(
        source_file=params_file,
        root_key='',
        param_rewrites={
            'filter_mask_server.ros__parameters.yaml_filename': keepout_file,
        },
        convert_types=True,
    )

    return LaunchDescription([
        SetEnvironmentVariable('TURTLEBOT3_MODEL', 'waffle'),
        SetEnvironmentVariable('GAZEBO_MODEL_PATH', os.pathsep.join(model_paths)),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(gazebo_ros_dir, 'launch', 'gazebo.launch.py')
            ),
            launch_arguments={'world': world_file}.items(),
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(tb3_gazebo_dir, 'launch', 'robot_state_publisher.launch.py')
            ),
            launch_arguments={'use_sim_time': 'True'}.items(),
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(nav2_bringup_dir, 'launch', 'bringup_launch.py')
            ),
            launch_arguments={
                'map': map_file,
                'params_file': configured_params,
                'use_sim_time': 'True',
            }.items(),
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(nav2_bringup_dir, 'launch', 'rviz_launch.py')
            ),
            launch_arguments={'use_sim_time': 'True'}.items(),
        ),
    ])
