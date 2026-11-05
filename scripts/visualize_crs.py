"""Visualize the CRS robot (CRS93/CRS97) from crs_description.

Usage:
    python scripts/visualize_crs.py [--robot crs97|crs93] [--no-hoop]
        [--start Q1 .. Q6] [--goal Q1 .. Q6] [--duration SECONDS]

Without --goal the robot is shown statically in --start configuration.
With --goal the robot moves back and forth between --start and --goal by linear
interpolation in joint space. Joint values are in radians, e.g.:
    python scripts/visualize_crs.py --start 0 0 -0.785 0 -0.785 0 --goal 1 0.5 1 0 0.5 1
"""

import argparse
from pathlib import Path

from robot_viewer import add_motion_args, load_robot, show

xacro_path = Path(__file__).parent.parent / "crs_description/urdf/crs.urdf.xacro"

parser = argparse.ArgumentParser()
parser.add_argument("--robot", choices=["crs97", "crs93"], default="crs97")
parser.add_argument("--no-hoop", action="store_true")
add_motion_args(parser)
args = parser.parse_args()

robot = load_robot(
    xacro_path,
    {"robot": args.robot, "with_hoop": str(not args.no_hoop).lower()},
)
show(robot, args)
