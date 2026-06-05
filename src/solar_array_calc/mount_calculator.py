import math

from .models import Mount, Panel, PanelLayout, PanelSegment, RaftersConfig


class MountCalculator:
    """Calculates mount positions for a panel layout.

    Mounts are placed on rafters at the top and bottom edge of each panel,
    following edge clearance, cantilever, and span limits from the spec.

    Attributes:
        EDGE_CLEARANCE: Minimum distance from a panel's left/right edge.
        CANTILEVER_LIMIT: Maximum distance from segment end to first/last support.
        SPAN_LIMIT: Maximum distance between consecutive supports along a segment.
    """

    EDGE_CLEARANCE = 2
    CANTILEVER_LIMIT = 16
    SPAN_LIMIT = 48

    def __init__(self, rafters_config: RaftersConfig):
        """Initialize the calculator with rafter spacing configuration.

        Args:
            rafters_config: Defines the first rafter x and spacing between rafters.
        """
        self.rafters_config = rafters_config

    def calculate(self, layout: PanelLayout) -> list[Mount]:
        """Calculate all mount positions for the given layout.

        Args:
            layout: Structured panel arrangement built from input coordinates.

        Returns:
            List of mount positions on the roof.
        """
        mounts: list[Mount] = []

        for row in layout.panel_rows:
            for segment in row.panel_segments:
                support_xs = self._support_x_positions(segment)

                for panel in segment.panels:
                    min_x = panel.x + self.EDGE_CLEARANCE
                    max_x = panel.right - self.EDGE_CLEARANCE

                    for x in support_xs:
                        if min_x <= x <= max_x:
                            mounts.append(Mount(x, panel.y))
                            mounts.append(Mount(x, panel.bottom))

        return mounts

    def _support_x_positions(self, segment: PanelSegment) -> list[float]:
        """Select rafter x-coordinates for a continuous panel segment."""
        first = segment.panels[0]
        last = segment.panels[-1]

        rafters = self._rafters_in_range(
            first.x + self.EDGE_CLEARANCE,
            last.right - self.EDGE_CLEARANCE,
        )
        if not rafters:
            x_start = self.rafters_config.x_start
            raise ValueError(
                f"No rafters found for segment x=[{first.x + self.EDGE_CLEARANCE}, "
                f"{last.right - self.EDGE_CLEARANCE}] with x_start={x_start}"
            )

        first_support_x = self._end_support_x(first, rafters, side="left")
        last_support_x = self._end_support_x(last, rafters, side="right")
        if first_support_x > last_support_x:
            raise ValueError(
                "Cannot place segment supports: "
                f"first ({first_support_x}) > last ({last_support_x}) "
                f"for panels x={first.x}..{last.right}"
            )

        in_range = [r for r in rafters if first_support_x <= r <= last_support_x]
        return self._apply_span_limit(in_range, first_support_x, last_support_x)

    def _rafters_in_range(self, x_min: float, x_max: float) -> list[float]:
        """Return rafter x-coordinates between x_min and x_max inclusive."""
        cfg = self.rafters_config
        if x_max < cfg.x_start:
            return []

        offset = cfg.x_offset

        # First rafter index in range that is >= x_min.
        first_index = math.ceil((x_min - cfg.x_start) / offset)
        x = cfg.x_start + first_index * offset
        rafters = []
        while x <= x_max:
            rafters.append(x)
            x += offset

        return rafters

    def _end_support_x(self, panel: Panel, rafters: list[float], side: str) -> float:
        """Return the required first or last support x within the cantilever limit."""
        if side == "left":
            min_x = panel.x + self.EDGE_CLEARANCE
            candidates = [
                r for r in rafters if min_x <= r <= panel.x + self.CANTILEVER_LIMIT
            ]
            return candidates[0] if candidates else rafters[0]

        max_x = panel.right - self.EDGE_CLEARANCE
        candidates = [
            r for r in rafters if panel.right - self.CANTILEVER_LIMIT <= r <= max_x
        ]
        return candidates[-1] if candidates else rafters[-1]

    def _apply_span_limit(
        self,
        rafters: list[float],
        first_support_x: float,
        last_support_x: float,
    ) -> list[float]:
        """Select rafters so consecutive gaps do not exceed SPAN_LIMIT."""
        selected = [first_support_x]
        if first_support_x == last_support_x:
            return selected

        while selected[-1] < last_support_x:
            current = selected[-1]
            limit = current + self.SPAN_LIMIT

            if last_support_x - current <= self.SPAN_LIMIT:
                selected.append(last_support_x)
                break

            next_rafter = max(
                (r for r in rafters if current < r <= limit), default=None
            )
            if next_rafter is None:
                raise ValueError(
                    "Cannot satisfy span limit on segment: no rafter within "
                    f"{self.SPAN_LIMIT} of x={current} "
                    f"before reaching x={last_support_x}"
                )

            selected.append(next_rafter)

        return selected
