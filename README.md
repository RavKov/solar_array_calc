# Solar Array Calculator

Python service for calculating **mount** (structural support) and **joint** (inter-panel connector) positions for a solar panel array on a roof.

Given a list of panel top-left coordinates, the service returns precise `(x, y)` locations where the panel system attaches to rafters and where connectors join adjacent panels.

## Clarified task specifications

In a work project, I would ask the right person for more detailed information, but for this task, I had to make the following decisions:

- The example image in the task description was my primary source of truth. If I had any doubts while reading the description, I would do my best to make the final result as close to the image as possible.
- I couldn't find out how far away panels can be vertically to be considered adjacent, so I assumed 1 unit, just like with horizontal connections.
- The **Span Limit** of 48 units per panel seems strange when the panel's width is 44.7 units, so the condition can never be met. This is why I decided it is related to a continuous panel segment.


## Requirements

- Python **3.10+** (uses modern type hints)
- **pytest** for the test suite (see `requirements.txt`)

## Setup

1. Clone the repository and enter the project directory:

```bash
git clone <repository-url>
cd backend_solar
```

1. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux / macOS
# .venv\Scripts\activate   # Windows
```

2. Install test dependencies:

```bash
pip install -r requirements.txt
```

## Running the application

Run the included example using the sample data from the task specification:

```bash
PYTHONPATH=src python3 -m solar_array_calc.main
```

Expected output: two sections — **Mounts** and **Joints** — each listing coordinate pairs for the example layout.

For the sample data in `main.py`, the service produces **28 mounts** and **12 joints**.

## Programmatic usage

```python
from solar_array_calc import SolarArrayService, RaftersConfig

panel_points = [
    {"x": 0, "y": 0},
    {"x": 45.05, "y": 0},
    # ...
]

# Default rafter config: first rafter at x=2.0, spacing 16.0
result = SolarArrayService().calculate(panel_points)

# Or with custom rafter configuration
result = SolarArrayService(RaftersConfig(x_start=2.0, x_offset=16.0)).calculate(panel_points)

for mount in result.mounts:
    print(f"Mount at ({mount.x}, {mount.y})")

for joint in result.joints:
    print(f"Joint at ({joint.x}, {joint.y})")
```

## Running tests

With the virtual environment activated and dependencies installed:

```bash
pytest
```

The tests cover layout building, mount placement, joint placement, and the `SolarArrayService` using the sample data from the task specification.

## Linting and formatting

Check code style locally (same checks as CI):

```bash
ruff check src tests
ruff format --check src tests
```

Auto-format:

```bash
ruff format src tests
```

## Pre-commit

Install git hooks to run the same checks automatically before each commit:

```bash
pip install -r requirements.txt
pre-commit install
```

On every commit, pre-commit runs:

- trailing whitespace / end-of-file fixes
- **Ruff** — lint (with auto-fix) and format
- **Pytest** — test suite

Run all hooks manually without committing:

```bash
pre-commit run --all-files
```

## CI

GitHub Actions runs on every push and pull request:

- **Ruff** — lint and format check
- **Pytest** — test suite

Workflow file: [`.github/workflows/ci.yml`](.github/workflows/ci.yml). Tested on Python 3.10 and 3.12.

## Project structure

```
src/solar_array_calc/
├── models.py           # Domain models (Panel, Mount, Joint, CalculationResult, …)
├── layout_builder.py   # Groups panels into rows and horizontal segments
├── mount_calculator.py # Mount positions on rafters (edge clearance, cantilever, span)
├── joint_calculator.py # Joint positions (horizontal connections, shared joints)
├── service.py          # SolarArrayService — orchestrates the full calculation
└── main.py             # Example entry point with sample data (we run tests anyway so it can be removed in the future)

tests/
├── conftest.py         # Shared fixtures (sample data)
├── test_layout_builder.py
├── test_joint_calculator.py
├── test_mount_calculator.py
└── test_service.py
```

## Calculation overview

### Input

- **Panel list** — `(x, y)` top-left corner of each panel (all panels share width `44.7` and height `71.1`)
- **Rafter config** — vertical lines spaced `16` units apart; first rafter x-coordinate defaults to `2.0`

### Mounts

Placed on rafters at the top and bottom edge of each panel, respecting:

- Rafter alignment (supports only on rafter x-coordinates)
- Edge clearance (≥ 2 units from panel left/right edge)
- Cantilever limit (≤ 16 units from segment end to first/last support)
- Span limit (≤ 48 units between consecutive supports)

### Joints

Placed at the center of horizontal gaps between side-by-side panels (gap < 1 unit):

- On the **top and bottom edges** of each row at connection x-coordinates
- As **shared connections** on the boundary between vertically adjacent rows (vertical gap < 1), replacing separate edge joints at those positions
