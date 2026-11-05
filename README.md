# ROB URDFs

URDF models of the robots used in the ROB course at CTU:

| Package                       | Robot                           | Python driver                                                   |
|-------------------------------|---------------------------------|-----------------------------------------------------------------|
| `crs_description`             | CRS93 / CRS97 (A465 kinematics) | [ctu_crs](https://github.com/CTURobotics/ctu_crs)               |
| `mitsubishi_arm_description`  | Mitsubishi RV-6S                | [ctu_mitsubishi](https://github.com/CTURobotics/ctu_mitsubishi) |

The joint values and joint directions in both models are the same as in the Python drivers.
The `flange` link of each model is placed at the pose that the driver's `fk(q)` returns,
so the URDF and the driver give the same pose for the same `q`.
The joint limits are the same as the driver's limits.

## Installation

The scripts need Python 3.13+ and [uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

## CRS robot

Model: `crs_description/urdf/crs.urdf.xacro`

| Xacro argument | Values            | Default | Meaning                                       |
|----------------|-------------------|---------|-----------------------------------------------|
| `robot`        | `crs97`, `crs93`  | `crs97` | which robot's joint limits to use             |
| `with_hoop`    | `true`, `false`   | `true`  | attach the adapter and the hoop to the flange |

- Links: `base_link`, `link1` … `link6`, `flange` (and `adapter`, `hoop` if `with_hoop`).
- Joints: `joint1` … `joint6`.
- `flange` is at `CRSRobot.fk(q)` from `ctu_crs`. Its z axis points out of the tool.
- The joint limits are the software limits from `ctu_crs`. They differ slightly between
  the CRS93 and the CRS97.

### Visualization

```bash
uv run scripts/visualize_crs.py --start 0 0 -0.785 0 -0.785 0
uv run scripts/visualize_crs.py --start 0 0 -0.785 0 -0.785 0 --goal 1 0.5 1 0 0.5 1 --duration 2
```

| Option        | Meaning                                   | Default |
|---------------|-------------------------------------------|---------|
| `--robot`     | `crs97` or `crs93`                        | `crs97` |
| `--no-hoop`   | hide the adapter and the hoop             |         |

Plus the [motion options](#motion-options) shared by both scripts.

## Mitsubishi RV-6S

Model: `mitsubishi_arm_description/robots/mitsubishi_rv_6s.urdf.xacro`

| Xacro argument | Values          | Default | Meaning                            |
|----------------|-----------------|---------|------------------------------------|
| `with_table`   | `true`, `false` | `true`  | add the table the robot stands on  |
| `with_cage`    | `true`, `false` | `false` | add the safety cage                |

- Links: `world`, `base_link`, `shoulder`, `upper_arm`, `elbow`, `fore_arm`, `wrist`,
  `disc`, `flange` (and `table`, `cage` if enabled).
- Joints: `j1` … `j6`.
- `flange` is at `Rv6s.fk(q)` from `ctu_mitsubishi`. Its z axis points out of the tool.
- The joint limits are `Rv6s.q_min` and `Rv6s.q_max` from `ctu_mitsubishi`.
- The model also contains `limiting_plain`, a large thin collision box 6 cm above the
  robot base. It stands for the table top, so anything that goes below it counts as a collision.
- `planning_tip` and `last_robot_frame` are older frames at the same position as `flange`.
  They are rotated 90° about z compared to `flange`.
- `mitsubishi_arm_description/urdf/mitsubishi_rv_6s_arm.xacro` is the arm alone, without
  the world, table and cage.

### Visualization

```bash
uv run scripts/visualize_mitsubishi_rv6s.py --start 0 0 1.571 0 1.571 0
uv run scripts/visualize_mitsubishi_rv6s.py --start 0 0 1.571 0 1.571 0 --goal 1 0.5 1 0 0.5 1 --duration 2
```

| Option        | Meaning              |
|---------------|----------------------|
| `--no-table`  | hide the table       |
| `--cage`      | show the safety cage |

Plus the [motion options](#motion-options) shared by both scripts.

## Motion options

Both visualization scripts accept these options:

| Option        | Meaning                                          | Default |
|---------------|--------------------------------------------------|---------|
| `--start`     | 6 joint values [rad]                             | zeros   |
| `--goal`      | 6 joint values [rad]; without it no animation    |         |
| `--duration`  | time of one start → goal motion [s]              | `3`     |

Without `--goal` the robot stays in the `--start` configuration. With `--goal` the robot
moves back and forth between `--start` and `--goal` by linear interpolation in joint space.
If `--start` or `--goal` is outside the joint limits, the script prints a warning.

## Using the models in your own code

Convert the xacro file to URDF with [xacrodoc](https://github.com/adamheins/xacrodoc)
and load it, for example with [yourdfpy](https://github.com/clemense/yourdfpy):

```python
import tempfile
import numpy as np
import yourdfpy
from xacrodoc import XacroDoc

doc = XacroDoc.from_file(
    "crs_description/urdf/crs.urdf.xacro",
    subargs={"robot": "crs97", "with_hoop": "true"},
)
# For the Mitsubishi:
# doc = XacroDoc.from_file(
#     "mitsubishi_arm_description/robots/mitsubishi_rv_6s.urdf.xacro",
#     subargs={"with_table": "true", "with_cage": "false"},
# )

with tempfile.NamedTemporaryFile(mode="w", suffix=".urdf") as f:
    f.write(doc.to_urdf_string())
    f.flush()
    robot = yourdfpy.URDF.load(f.name)

robot.update_cfg(np.array([0, 0, -0.785, 0, -0.785, 0]))
T = robot.get_transform("flange", "base_link")  # 4x4 pose of the flange
```

Or save the URDF to a file once and use it anywhere:

```python
open("crs97.urdf", "w").write(doc.to_urdf_string())
```

The mesh paths in the saved file are absolute (`file://…`), so the file only works
on the computer where you created it.
