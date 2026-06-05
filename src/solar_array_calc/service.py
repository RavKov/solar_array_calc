from .joint_calculator import JointCalculator
from .layout_builder import PanelLayoutBuilder
from .models import CalculationResult, RaftersConfig
from .mount_calculator import MountCalculator


class SolarArrayService:
    """Orchestrates mount and joint calculation for a solar panel array.

    Builds a structured layout from raw panel coordinates, then delegates
    to specialized calculators for mounts and joints.

    Args:
        rafters_config: Rafter spacing configuration for mount placement.
            Defaults to x_start=2.0 and x_offset=16.0.
    """

    def __init__(self, rafters_config: RaftersConfig | None = None):
        self.rafters_config = rafters_config or RaftersConfig()

    def calculate(self, panel_points: list[dict[str, float]]) -> CalculationResult:
        """Calculate mount and joint positions for the given panel coordinates.

        Args:
            panel_points: Top-left (x, y) corner of each panel.

        Returns:
            Mounts and joints for the panel array.

        Raises:
            ValueError: If panel coordinates are invalid or constraints cannot be met.
        """
        layout = PanelLayoutBuilder(panel_points).build()
        mounts = MountCalculator(self.rafters_config).calculate(layout)
        joints = JointCalculator().calculate(layout)
        return CalculationResult(mounts=mounts, joints=joints)
