# FastBox Delivery Simulator

A simple Python simulator for the FastBox delivery assignment.

## What it does
- Reads an input JSON file containing warehouses, agents, and packages
- Normalizes warehouse and agent location formats
- Assigns each package to the nearest agent based on the distance from agent to warehouse
- Simulates each agent traveling from their start location to the warehouse and then to the package destination
- Computes total distance traveled and average efficiency per agent
- Saves the result to `report.json`

## Files
- `delivery_simulator.py` — simulator script
- `base_case.json` — example input file
- `report.json` — generated output report
- `README.md` — this usage guide

## Usage
Run the simulator from the project folder with the input file path:

```bash
python delivery_simulator.py base_case.json
```

If you omit the input file, the script will try to use `data.json` by default.

## Output
The simulator writes `report.json` with a structure like this:

```json
{
  "A1": {"packages_delivered": 2, "total_distance": 121.21, "efficiency": 60.61},
  "A2": {"packages_delivered": 2, "total_distance": 79.21, "efficiency": 39.60},
  "A3": {"packages_delivered": 1, "total_distance": 14.14, "efficiency": 14.14},
  "best_agent": "A3"
}
```

## Notes
- The script supports both input formats seen in the workspace:
  - `{"W1": [0, 0]}` for warehouses and agents
  - `[{"id": "W1", "location": [0, 0]}]` for warehouses and agents
- Efficiency is calculated as average distance per delivered package.
- If no packages are assigned to an agent, their efficiency is reported as `null`.
