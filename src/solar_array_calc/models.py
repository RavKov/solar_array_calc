from dataclasses import dataclass


@dataclass
class Panel:
    x: float
    y: float

    width: float = 44.7
    height: float = 71.1

    @property
    def right(self) -> float:
        return self.x + self.width

    @property
    def bottom(self) -> float:
        return self.y + self.height

    def overlaps(self, other: "Panel", include_edges: bool = True) -> bool:
        if include_edges:
            return (
                self.right >= other.x
                and self.bottom >= other.y
                and self.x <= other.right
                and self.y <= other.bottom
            )
        return (
            self.right > other.x
            and self.bottom > other.y
            and self.x < other.right
            and self.y < other.bottom
        )

    def __repr__(self):
        return (
            f"Panel(x={self.x}, y={self.y}, width={self.width}, height={self.height})"
        )


class PanelSegment:
    panels: list[Panel]

    def __init__(self, panels: list[Panel]):
        self.panels = panels

    def __iter__(self):
        return iter(self.panels)

    def __len__(self):
        return len(self.panels)

    def __repr__(self):
        return f"PanelSegment(panels={self.panels})"


class PanelRow:
    panel_segments: list[PanelSegment]

    def __init__(self, panel_segments: list[PanelSegment]):
        self.panel_segments = panel_segments

    def __iter__(self):
        return iter(self.panel_segments)

    def __len__(self):
        return len(self.panel_segments)

    def __repr__(self):
        return f"PanelRow(panel_segments={self.panel_segments})"


class PanelLayout:
    panel_rows: list[PanelRow]

    def __init__(self, panel_rows: list[PanelRow]):
        self.panel_rows = panel_rows

    def __iter__(self):
        return iter(self.panel_rows)

    def __len__(self):
        return len(self.panel_rows)

    def __repr__(self):
        return f"PanelLayout(panel_rows={self.panel_rows})"


class RaftersConfig:
    """Configuration for the vertical rafters.

    Args:
        x_start: The x-coordinate of the first rafter.
        x_offset: The x-offset between the rafters.
    """

    def __init__(self, x_start: float = 2.0, x_offset: float = 16.0):
        self.x_start = x_start
        self.x_offset = x_offset
