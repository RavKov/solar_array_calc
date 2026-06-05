from collections import defaultdict

from .models import Panel, PanelSegment, PanelRow, PanelLayout


class PanelLayoutBuilder:
    """Builder for the panel layout.

    Args:
        panel_points: List of panel points.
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

    def build(self):
        """Build the panel layout.

        Returns:
            PanelLayout: The panel layout built from the panel points.
        """
        initial_rows = self._get_initial_rows()

        panel_rows = []
        for row in initial_rows.values():
            panel_rows.append(PanelRow(self._build_panel_segments(row)))

        return PanelLayout(panel_rows)

    def _check_panel_overlaps(self):
        for panel in self.panels:
            for other_panel in self.panels:
                if panel != other_panel and panel.overlaps(other_panel):
                    raise ValueError(f"Panel {panel} overlaps with {other_panel}")

    def _get_initial_rows(self) -> dict[float, list[Panel]]:
        initial_rows = defaultdict(list)
        for panel in self.panels:
            initial_rows[panel.y].append(panel)

        return dict(initial_rows)

    def _build_panel_segments(self, row: list[Panel]) -> list[PanelSegment]:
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
