import pytest

from solar_array_calc.layout_builder import PanelLayoutBuilder


def test_sample_data_layout(sample_data):
    layout = PanelLayoutBuilder(sample_data).build()

    assert len(layout.panel_rows) == 3
    assert len(layout.panel_rows[0].panel_segments) == 1
    assert len(layout.panel_rows[0].panel_segments[0].panels) == 4
    assert len(layout.panel_rows[1].panel_segments) == 2


def test_panels_are_sorted_left_to_right_in_row():
    layout = PanelLayoutBuilder(
        [{"x": 90.1, "y": 0}, {"x": 0, "y": 0}, {"x": 45.05, "y": 0}]
    ).build()

    panels = layout.panel_rows[0].panel_segments[0].panels
    assert [panel.x for panel in panels] == [0, 45.05, 90.1]


def test_raises_when_panels_overlap():
    with pytest.raises(ValueError, match="overlaps"):
        PanelLayoutBuilder([{"x": 0, "y": 0}, {"x": 10, "y": 0}]).build()
