from .layout_builder import PanelLayoutBuilder
from .models import RaftersConfig
from .mount_calculator import MountCalculator

# Data from the task description
sample_data = [
    {"x": 0, "y": 0},
    {"x": 45.05, "y": 0},
    {"x": 90.1, "y": 0},
    {"x": 0, "y": 71.6},
    {"x": 135.15, "y": 0},
    {"x": 135.15, "y": 71.6},
    {"x": 0, "y": 143.2},
    {"x": 45.05, "y": 143.2},
    {"x": 135.15, "y": 143.2},
    {"x": 90.1, "y": 143.2},
]


if __name__ == "__main__":
    panel_layout = PanelLayoutBuilder(sample_data).build()
    mounts = MountCalculator(RaftersConfig()).calculate(panel_layout)

    print("Layout:")
    print(panel_layout)
    print("Mounts:")
    for mount in mounts:
        print(mount)
