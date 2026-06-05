import pytest

from solar_array_calc.layout_builder import PanelLayoutBuilder
from solar_array_calc.models import RaftersConfig
from solar_array_calc.mount_calculator import MountCalculator


def test_single_panel_mounts_at_top_and_bottom_edges():
    layout = PanelLayoutBuilder([{"x": 0, "y": 0}]).build()
    mounts = MountCalculator(RaftersConfig()).calculate(layout)

    coords = {(round(m.x, 3), round(m.y, 3)) for m in mounts}
    assert coords == {(2.0, 0.0), (2.0, 71.1), (34.0, 0.0), (34.0, 71.1)}


def test_raises_when_no_rafters_in_segment_range():
    layout = PanelLayoutBuilder([{"x": -100, "y": 0}]).build()
    segment = layout.panel_rows[0].panel_segments[0]
    calculator = MountCalculator(RaftersConfig())

    with pytest.raises(ValueError, match="No rafters found"):
        calculator._support_x_positions(segment)
