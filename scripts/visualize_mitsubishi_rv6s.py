"""Visualize the Mitsubishi RV-6S robot from mitsubishi_arm_description.

Usage:
    python scripts/visualize_mitsubishi_rv6s.py [--no-table] [--cage]
        [--start Q1 .. Q6] [--goal Q1 .. Q6] [--duration SECONDS]

Without --goal the robot is shown statically in --start configuration.
With --goal the robot moves back and forth between --start and --goal by linear
interpolation in joint space. Joint values are in radians, e.g.:
    python scripts/visualize_mitsubishi_rv6s.py --start 0 0 1.571 0 1.571 0 --goal 1 0.5 1 0 0.5 1
"""

import argparse
from pathlib import Path

from robot_viewer import add_motion_args, load_robot, show

xacro_path = (
    Path(__file__).parent.parent
    / "mitsubishi_arm_description/robots/mitsubishi_rv_6s.urdf.xacro"
)

parser = argparse.ArgumentParser()
parser.add_argument("--no-table", action="store_true")
parser.add_argument("--cage", action="store_true")
add_motion_args(parser)
args = parser.parse_args()

robot = load_robot(
    xacro_path,
    {
        "with_table": str(not args.no_table).lower(),
        "with_cage": str(args.cage).lower(),
    },
)
show(robot, args)
