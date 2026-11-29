#!/usr/bin/env python3
"""
run_track_waypoints.py

Aracin, sag serit keepout mask'i ile kisitlanmis Nav2 costmap uzerinde,
belirtilen waypoint sirasini takip etmesini saglar. Trafik isigi
noktasinda (128,12 piksel = harita koordinatinda yaklasik -4.90, 0.12)
yaklasik 7 saniye bekler.

CALISTIRMADAN ONCE:
    1. Nav2 bringup'i (map_server, amcl, nav2 stack) ayri bir terminalde
       calistirin - bu script sadece hedefleri gonderir, Nav2'yi baslatmaz:

       ros2 launch nav2_bringup bringup_launch.py \\
           map:=/path/to/yarisma_pisti.yaml \\
           params_file:=/path/to/nav2_params_duzeltilmis.yaml \\
           use_sim_time:=True

    2. RViz'de "2D Pose Estimate" ile aracin baslangic konumunu verin
       (AMCL localization icin), yoksa navigasyon calismaz.

    3. Bu scripti calistirin:
       python3 run_track_waypoints.py
"""

import time
import math

import rclpy
from rclpy.duration import Duration
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from geometry_msgs.msg import PoseStamped


# =====================================================================
# WAYPOINT'LER (harita/world koordinatlarinda, piksel'den donusturuldu)
# Format: (x, y, "stop_here_seconds" - eger burada duracaksa saniye, yoksa None)
# =====================================================================
WAYPOINTS = [
    (-0.10, 0.12, None),
    (-4.90, 0.12, 7.0),   # TRAFIK ISIGI - burada ~7 saniye bekle
    (-7.95, 0.12, None),
    (-7.95, -5.28, None),
    (-9.75, -5.28, None),
    (-9.75, -7.43, None),
    (-8.25, -7.43, None),
    (-8.05, -7.78, None),
    (-7.30, -7.43, None),
    (-3.40, -7.53, None),
    (-3.30, -6.78, None),
    (-2.85, -2.98, None),
    (-0.05, -2.98, None),
]


def compute_yaw(x1, y1, x2, y2):
    """Bir sonraki noktaya bakacak sekilde yaw (radyan) hesapla."""
    return math.atan2(y2 - y1, x2 - x1)


def make_pose(navigator, x, y, yaw):
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = navigator.get_clock().now().to_msg()
    pose.pose.position.x = x
    pose.pose.position.y = y
    pose.pose.position.z = 0.0
    pose.pose.orientation.z = math.sin(yaw / 2.0)
    pose.pose.orientation.w = math.cos(yaw / 2.0)
    return pose


def main():
    rclpy.init()
    navigator = BasicNavigator()

    # Nav2'nin tamamen ayaga kalkmasini bekle
    navigator.waitUntilNav2Active()

    n = len(WAYPOINTS)
    for i, (x, y, stop_seconds) in enumerate(WAYPOINTS):
        # Yaw'i bir sonraki noktaya gore hesapla (son noktada bir onceki
        # yonu kullan)
        if i < n - 1:
            nx, ny, _ = WAYPOINTS[i + 1]
        else:
            nx, ny, _ = WAYPOINTS[0]
        yaw = compute_yaw(x, y, nx, ny)

        goal_pose = make_pose(navigator, x, y, yaw)

        print(f'[{i+1}/{n}] Hedefe gidiliyor: ({x:.2f}, {y:.2f})')
        navigator.goToPose(goal_pose)

        while not navigator.isTaskComplete():
            time.sleep(0.2)

        result = navigator.getResult()
        if result == TaskResult.SUCCEEDED:
            print(f'  -> Hedefe ulasildi.')
        elif result == TaskResult.CANCELED:
            print(f'  -> Hedef iptal edildi, cikiliyor.')
            break
        elif result == TaskResult.FAILED:
            print(f'  -> Hedefe ULASILAMADI, bir sonrakine geciliyor.')

        if stop_seconds:
            print(f'  -> Trafik isigi: {stop_seconds} saniye bekleniyor...')
            time.sleep(stop_seconds)

    print('Rota tamamlandi.')
    navigator.lifecycleShutdown()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
