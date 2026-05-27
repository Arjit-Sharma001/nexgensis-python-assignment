import json
import math
import os
import sys


def load_data(filepath):
    """Open and parse a JSON file from disk."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize_locations(items):
    """Normalize location data into a dict mapping id -> coordinate."""
    if isinstance(items, dict):
        return items

    normalized = {}
    for item in items:
        normalized[item["id"]] = item["location"]
    return normalized


def euclidean(p1, p2):
    """Compute Euclidean distance between two 2D points."""
    return math.sqrt((p2[0] - p1[0]) ** 2 + (p2[1] - p1[1]) ** 2)


def assign_packages(agents, packages, warehouses):
    """Assign each package to the nearest agent based on warehouse distance."""
    assignments = {agent_id: [] for agent_id in agents}

    for package in packages:
        wid = package.get("warehouse") or package.get("warehouse_id")
        wloc = warehouses[wid]

        nearest_agent = None
        min_dist = float("inf")

        for agent_id, agent_loc in agents.items():
            d = euclidean(agent_loc, wloc)
            if d < min_dist:
                min_dist = d
                nearest_agent = agent_id

        assignments[nearest_agent].append(package)

    return assignments


def simulate(agents, assignments, warehouses):
    """Simulate each agent's deliveries and compute totals."""
    results = {}

    for agent_id, packages in assignments.items():
        position = list(agents[agent_id])
        total_distance = 0.0
        delivered = 0

        for package in packages:
            wid = package.get("warehouse") or package.get("warehouse_id")
            warehouse_loc = warehouses[wid]
            destination = package["destination"]

            total_distance += euclidean(position, warehouse_loc)
            total_distance += euclidean(warehouse_loc, destination)

            position = destination
            delivered += 1

        efficiency = total_distance / delivered if delivered else None

        results[agent_id] = {
            "packages_delivered": delivered,
            "total_distance": total_distance,
            "efficiency": efficiency,
        }

    return results


def find_best_agent(results):
    """Select the agent with the lowest average distance per package."""
    best_agent = None
    best_efficiency = float("inf")

    for agent_id, stats in results.items():
        eff = stats["efficiency"]
        if eff is None:
            continue
        if eff < best_efficiency:
            best_efficiency = eff
            best_agent = agent_id

    return best_agent


def write_report(results, best_agent, output_path):
    """Write a JSON report manually to preserve two decimal places."""
    lines = []

    for agent_id, stats in results.items():
        dist_str = f"{stats['total_distance']:.2f}"
        eff_str = f"{stats['efficiency']:.2f}" if stats["efficiency"] is not None else "null"
        line = (
            f'  "{agent_id}": {{"packages_delivered": {stats["packages_delivered"]}, '
            f'"total_distance": {dist_str}, "efficiency": {eff_str}}}'
        )
        lines.append(line)

    lines.append(f'  "best_agent": "{best_agent}"')
    final = "{\n" + ",\n".join(lines) + "\n}"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(final)

    print(f"report saved to {output_path}")


def run(input_path):
    """Load input, run simulation, and write the final report."""
    if not os.path.exists(input_path):
        print("file not found:", input_path)
        sys.exit(1)

    data = load_data(input_path)
    warehouses = normalize_locations(data["warehouses"])
    agents = normalize_locations(data["agents"])
    packages = data["packages"]

    assignments = assign_packages(agents, packages, warehouses)
    results = simulate(agents, assignments, warehouses)
    best_agent = find_best_agent(results)

    output_path = os.path.join(os.path.dirname(os.path.abspath(input_path)), "report.json")
    write_report(results, best_agent, output_path)

    print("\nDelivery Report:")
    for agent_id, stats in results.items():
        eff_str = f"{stats['efficiency']:.2f}" if stats["efficiency"] is not None else "null"
        print(
            f"  {agent_id} -> packages: {stats['packages_delivered']}, "
            f"distance: {stats['total_distance']:.2f}, efficiency: {eff_str}"
        )
    print(f"  best agent: {best_agent}\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python delivery_simulator.py <input.json>")
        sys.exit(1)

    run(sys.argv[1])
