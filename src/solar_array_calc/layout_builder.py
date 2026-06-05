from collections import defaultdict

from .models import Panel, PanelLayout, PanelRow, PanelSegment


class PanelLayoutBuilder:
    """Builds a structured panel layout from raw top-left coordinates.

    Panels are grouped into rows (same y), then into horizontal segments
    where the gap between neighbours is less than 1 unit.

    Attributes:
        MAX_NEIGHBOUR_DISTANCE: Maximum horizontal gap that
            keeps panels in the same segment (default 1 unit).
    """

    MAX_NEIGHBOUR_DISTANCE = 1

    panel_points: list[dict[str, float]]
    panels: list[Panel]

    def __init__(self, panel_points: list[dict[str, float]]):
        self.panels = [
            Panel(float(p["x"]), float(p["y"]))
            for p in sorted(panel_points, key=lambda p: (p["y"], p["x"]))
        ]
        self._check_panel_overlaps()

    def build(self) -> PanelLayout:
        """Group panels into rows and segments.

        Returns:
            PanelLayout with rows ordered top to bottom and panels ordered
            left to right within each segment.
        """
        initial_rows = self._get_initial_rows()

        panel_rows = []
        for row in initial_rows.values():
            panel_rows.append(PanelRow(self._build_panel_segments(row)))

        return PanelLayout(panel_rows)

    def _check_panel_overlaps(self) -> None:
        """Raise ValueError if any panel overlaps another."""
        for panel in self.panels:
            for other_panel in self.panels:
                if panel != other_panel and panel.overlaps(other_panel):
                    raise ValueError(f"Panel {panel} overlaps with {other_panel}")

    def _get_initial_rows(self) -> dict[float, list[Panel]]:
        """Group panels by their top y-coordinate (one row per y)."""
        initial_rows = defaultdict(list)
        for panel in self.panels:
            initial_rows[panel.y].append(panel)

        return dict(initial_rows)

    def _build_panel_segments(self, row: list[Panel]) -> list[PanelSegment]:
        """Split a row into segments where consecutive panels have gap < 1."""
        segments = []
        for index, panel in enumerate(row):
            if (
                index == 0
                or panel.x - row[index - 1].right >= self.MAX_NEIGHBOUR_DISTANCE
            ):
                segments.append(PanelSegment([panel]))
            else:
                segments[-1].panels.append(panel)
        return segments
