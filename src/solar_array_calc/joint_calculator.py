from .models import Joint, PanelLayout, PanelRow, PanelSegment


class JointCalculator:
    """Calculates joint positions for a panel layout.

    Joints connect adjacent panels horizontally. When rows are vertically
    adjacent, a single joint can connect up to 4 panels.

    Attributes:
        MAX_NEIGHBOUR_DISTANCE: Maximum gap that counts as adjacent for both
            horizontal panel connections and vertical row boundaries
            (vertical gap was not specified in the task description so we assume 1 unit).
    """

    MAX_NEIGHBOUR_DISTANCE = 1

    def calculate(self, layout: PanelLayout) -> list[Joint]:
        """Calculate all joint positions for the given layout.

        Horizontal joints are placed on the top and bottom edges of each row at
        the center of gaps between side-by-side panels. When two rows are
        vertically adjacent, edge joints at those connections are replaced by a
        single shared joint on the boundary between the rows.

        Args:
            layout: Structured panel arrangement built from input coordinates.

        Returns:
            Unique joint center positions, ordered top-to-bottom then left-to-right.
        """
        joints: dict[tuple[float, float], Joint] = {}
        rows = layout.panel_rows

        for row_index, row in enumerate(rows):
            connection_xs = self._row_connection_xs(row)
            top_y = self._row_top(row)
            bottom_y = self._row_bottom(row)

            adjacent_above = row_index > 0 and self._rows_are_adjacent(
                rows[row_index - 1], row
            )
            adjacent_below = row_index + 1 < len(rows) and self._rows_are_adjacent(
                row, rows[row_index + 1]
            )

            # If there are no upper/lower neighbours, add joints to the top/bottom edges of the row
            for connection_x in connection_xs:
                if not adjacent_above:
                    self._add_joint(joints, connection_x, top_y)
                if not adjacent_below:
                    self._add_joint(joints, connection_x, bottom_y)

        for row_index in range(len(rows) - 1):
            upper = rows[row_index]
            lower = rows[row_index + 1]
            if not self._rows_are_adjacent(upper, lower):
                continue

            boundary_y = (self._row_bottom(upper) + self._row_top(lower)) / 2
            connection_xs = set(self._row_connection_xs(upper)) | set(
                self._row_connection_xs(lower)
            )
            for connection_x in sorted(connection_xs):
                self._add_joint(joints, connection_x, boundary_y)

        return sorted(joints.values(), key=lambda joint: (joint.y, joint.x))

    def _row_connection_xs(self, row: PanelRow) -> list[float]:
        """Return horizontal connection x-coordinates for all segments in a row."""
        connection_xs: list[float] = []
        for segment in row.panel_segments:
            connection_xs.extend(self._segment_connection_xs(segment))
        return connection_xs

    def _segment_connection_xs(self, segment: PanelSegment) -> list[float]:
        """Return connection x-coordinates between consecutive panels in a segment."""
        connection_xs: list[float] = []
        for left, right in zip(segment.panels, segment.panels[1:]):
            connection_xs.append((left.right + right.x) / 2)
        return connection_xs

    def _row_top(self, row: PanelRow) -> float:
        """Return the top y-coordinate shared by all panels in a row."""
        return row.panel_segments[0].panels[0].y

    def _row_bottom(self, row: PanelRow) -> float:
        """Return the bottom y-coordinate shared by all panels in a row."""
        return row.panel_segments[0].panels[0].bottom

    def _rows_are_adjacent(self, upper: PanelRow, lower: PanelRow) -> bool:
        """Return True when the vertical gap between rows is less than 1 unit."""
        gap = self._row_top(lower) - self._row_bottom(upper)
        return 0 <= gap < self.MAX_NEIGHBOUR_DISTANCE

    def _add_joint(
        self,
        joints: dict[tuple[float, float], Joint],
        x: float,
        y: float,
    ) -> None:
        """Insert a joint, deduplicating by rounded coordinates."""
        key = (round(x, 10), round(y, 10))
        joints[key] = Joint(x, y)
