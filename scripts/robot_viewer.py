"""Shared helpers for the visualization scripts: xacro loading and joint-space motion."""

import argparse
import tempfile
import time
from pathlib import Path

import numpy as np
import yourdfpy
from xacrodoc import XacroDoc


def load_robot(xacro_path: Path, subargs: dict[str, str]) -> yourdfpy.URDF:
    """Convert the xacro file to URDF (with given xacro arguments) and load it."""
    doc = XacroDoc.from_file(xacro_path, subargs=subargs)
    with tempfile.NamedTemporaryFile(mode="w", suffix=".urdf") as f:
        f.write(doc.to_urdf_string())
        f.flush()
        return yourdfpy.URDF.load(f.name)


def add_motion_args(parser: argparse.ArgumentParser, n_joints: int = 6):
    parser.add_argument("--start", type=float, nargs=n_joints, default=[0.0] * n_joints)
    parser.add_argument("--goal", type=float, nargs=n_joints, default=None)
    parser.add_argument(
        "--duration", type=float, default=3.0, help="Time of one start->goal motion [s]"
    )


def show(robot: yourdfpy.URDF, args: argparse.Namespace):
    """Show the robot in args.start configuration. If args.goal is given, the robot
    moves back and forth between args.start and args.goal by linear interpolation
    in joint space."""
    q_min = np.array([j.limit.lower for j in robot.actuated_joints])
    q_max = np.array([j.limit.upper for j in robot.actuated_joints])
    for name, q in [("start", args.start), ("goal", args.goal)]:
        if q is not None and not np.all((q_min <= q) & (q <= q_max)):
            print(f"Warning: {name} configuration {q} is outside of joint limits.")

    q_start = np.asarray(args.start)
    robot.update_cfg(q_start)

    if args.goal is None:
        robot.show()
        return

    q_goal = np.asarray(args.goal)
    t0 = time.time()

    def callback(scene):
        # s goes 0 -> 1 -> 0 -> ... (back and forth between start and goal)
        phase = ((time.time() - t0) / args.duration) % 2.0
        s = phase if phase <= 1.0 else 2.0 - phase
        robot.update_cfg(q_start + s * (q_goal - q_start))

    robot.show(callback=callback)
