# Imports
import yourdfpy
# RE-ADDED: We need these for manual xacro processing
import tempfile
import os
from xacrodoc import XacroDoc
from pathlib import Path


base_dir = Path(__file__).parent.parent
xacro_file_path = base_dir / "mitsubishi_arm_description/urdf/mitsubishi_rv_6s_arm.xacro"
# xacro_file_path = base_dir / "mitsubishi_arm_description/robots/mitsubishi_rv_6s.urdf.xacro"

# RE-ADDED: Define temp_urdf_path outside the try block for the finally clause
temp_urdf_path = None

try:
    # CHANGED: Manually process the xacro file first
    print(f"Converting {xacro_file_path} to URDF using xacrodoc...")
    doc = XacroDoc.from_file(xacro_file_path)
    urdf_content = doc.to_urdf_string()

    # RE-ADDED: Store the URDF in a temporary file
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix=".urdf") as temp_urdf_file:
        temp_urdf_file.write(urdf_content)
        temp_urdf_path = temp_urdf_file.name

    print(f"URDF saved to temporary file: {temp_urdf_path}")

    # CHANGED: Load the temporary URDF file (not the xacro)
    print(f"Loading and visualizing {temp_urdf_path} with yourdfpy...")
    robot = yourdfpy.URDF.load(temp_urdf_path)

    print("Loading complete. Showing visualization...")
    robot.show()

    print("Visualization complete. You can close the visualization window.")

except FileNotFoundError:
    print(f"Error: Xacro file not found at {xacro_file_path}")
    print("Please double-check the path.")
except Exception as e:
    # This will catch errors from the xacro processing or visualization
    print(f"An error occurred: {e}")
finally:
    # RE-ADDED: The finally block to clean up the temp file
    if temp_urdf_path and os.path.exists(temp_urdf_path):
        os.remove(temp_urdf_path)
        print(f"Temporary URDF file {temp_urdf_path} removed.")

