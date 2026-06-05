from solar_array_calc import CalculationResult, SolarArrayService


def test_sample_data_returns_mounts_and_joints(sample_data):
    result = SolarArrayService().calculate(sample_data)

    assert isinstance(result, CalculationResult)
    assert len(result.mounts) == 28
    assert len(result.joints) == 12
