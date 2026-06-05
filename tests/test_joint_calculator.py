from solar_array_calc.joint_calculator import JointCalculator
from solar_array_calc.layout_builder import PanelLayoutBuilder


def _joint_coords(joints):
    return {(round(joint.x, 3), round(joint.y, 3)) for joint in joints}


def test_sample_data_joint_positions(sample_data):
    layout = PanelLayoutBuilder(sample_data).build()
    joints = JointCalculator().calculate(layout)

    assert _joint_coords(joints) == {
        (44.875, 0.0),
        (89.925, 0.0),
        (134.975, 0.0),
        (44.875, 71.35),
        (89.925, 71.35),
        (134.975, 71.35),
        (44.875, 142.95),
        (89.925, 142.95),
        (134.975, 142.95),
        (44.875, 214.3),
        (89.925, 214.3),
        (134.975, 214.3),
    }


def test_shared_joints_replace_row_edge_joints():
    layout = PanelLayoutBuilder(
        [
            {"x": 0, "y": 0},
            {"x": 45.05, "y": 0},
            {"x": 0, "y": 71.6},
            {"x": 45.05, "y": 71.6},
        ]
    ).build()
    joints = JointCalculator().calculate(layout)

    assert _joint_coords(joints) == {
        (44.875, 0.0),
        (44.875, 71.35),
        (44.875, 142.7),
    }
