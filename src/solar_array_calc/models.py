from dataclasses import dataclass


@dataclass
class Panel:
    """A solar panel defined by its top-left corner and fixed dimensions.

    All panels in an array share the same width and height.

    Attributes:
        x: Top-left x-coordinate on the roof.
        y: Top-left y-coordinate on the roof.
        width: Panel width (default 44.7).
        height: Panel height (default 71.1).
    """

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
        """Check if the panel overlaps with another panel.

        Args:
            other: The other panel to check for overlap.
            include_edges: Whether to include the edges in the overlap check.

        Returns:
            True if the panels overlap, False otherwise.
        """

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
    """A continuous horizontal run of side-by-side panels within one row.

    Consecutive panels belong to the same segment when their horizontal gap
    is less than 1 unit (joints are required in that case).

    Attributes:
        panels: Panels in the segment, ordered left to right.
    """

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
    """A horizontal row of panels that share the same top y-coordinate.

    A row may contain multiple segments separated by gaps of 1 unit or more.

    Attributes:
        panel_segments: Segments in the row, ordered left to right.
    """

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
    """The full panel arrangement on the roof, organized into horizontal rows.

    Rows are ordered top to bottom. Vertical gaps between rows may allow
    shared joints where borders are adjacent.

    Attributes:
        panel_rows: Rows in the layout, ordered top to bottom.
    """

    panel_rows: list[PanelRow]

    def __init__(self, panel_rows: list[PanelRow]):
        self.panel_rows = panel_rows

    def __iter__(self):
        return iter(self.panel_rows)

    def __len__(self):
        return len(self.panel_rows)

    def __repr__(self):
        return f"PanelLayout(panel_rows={self.panel_rows})"


@dataclass(frozen=True)
class Mount:
    """A support position where the panel system attaches to a rafter.

    Attributes:
        x: Horizontal position on the roof (aligned with a rafter).
        y: Vertical position on the roof.
    """

    x: float
    y: float


@dataclass(frozen=True)
class Joint:
    """The center position of a connector between adjacent panels.

    Attributes:
        x: Horizontal center of the joint.
        y: Vertical center of the joint.
    """

    x: float
    y: float


@dataclass
class CalculationResult:
    """Structured output of a mount and joint calculation.

    Attributes:
        mounts: Positions where the panel system attaches to rafters.
        joints: Unique center positions of connectors between panels.
    """

    mounts: list[Mount]
    joints: list[Joint]


class RaftersConfig:
    """Configuration for vertical roof rafters.

    Rafters are vertical lines spaced at a fixed interval. The first rafter
    x-coordinate is chosen by the caller.

    Args:
        x_start: X-coordinate of the first rafter (default 2.0).
        x_offset: Spacing between rafters in units (default 16.0).
    """

    def __init__(self, x_start: float = 2.0, x_offset: float = 16.0):
        self.x_start = x_start
        self.x_offset = x_offset
