# SPDX-License-Identifier: GPL-3.0-only
"""Quantity and haulage estimates in explicit SI units."""
import argparse
import math


def _number(value, name, *, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a real number")
    if not math.isfinite(value) or value < 0 or (positive and value == 0):
        raise ValueError(f"{name} must be finite and {'positive' if positive else 'non-negative'}")
    return value


def _result(value):
    if not math.isfinite(value):
        raise ValueError("Result exceeds numeric range")
    return value


def rebar_mass_kg(diameter_mm, total_length_m, density_kg_m3=7850.0):
    """Nominal circular steel bar mass; no allowance for laps or waste."""
    d = _number(diameter_mm, "diameter_mm", positive=True) / 1000
    length = _number(total_length_m, "total_length_m")
    density = _number(density_kg_m3, "density_kg_m3", positive=True)
    return _result(math.pi / 4 * d * d * length * density)


def concrete_volume_m3(length_m, width_m, depth_m):
    """Gross volume of a rectangular prism, without deductions."""
    return _result(_number(length_m, "length_m") * _number(width_m, "width_m") * _number(depth_m, "depth_m"))


def asphalt_mass_t(length_m, width_m, thickness_mm, density_t_m3):
    """Compacted asphalt mass; use the project-specific compacted density."""
    thickness = _number(thickness_mm, "thickness_mm") / 1000
    density = _number(density_t_m3, "density_t_m3", positive=True)
    return _result(concrete_volume_m3(length_m, width_m, thickness) * density)


def haulage_cost(mass_t, distance_km, rate_per_t_km):
    """Simple tonne-km cost, excluding fixed charges, taxes and return trips."""
    return _result(_number(mass_t, "mass_t") * _number(distance_km, "distance_km") * _number(rate_per_t_km, "rate_per_t_km"))


def main(argv=None):
    parser = argparse.ArgumentParser(description="OpenCivil quantity estimates (GPL-3.0-only; no warranty).")
    sub = parser.add_subparsers(dest="command", required=True)
    specs = {
        "rebar": (rebar_mass_kg, ("diameter_mm", "total_length_m"), "kg"),
        "concrete": (concrete_volume_m3, ("length_m", "width_m", "depth_m"), "m3"),
        "asphalt": (asphalt_mass_t, ("length_m", "width_m", "thickness_mm", "density_t_m3"), "t"),
        "haulage": (haulage_cost, ("mass_t", "distance_km", "rate_per_t_km"), "currency units"),
    }
    for command, (_, names, _) in specs.items():
        p = sub.add_parser(command)
        for name in names:
            p.add_argument(name, type=float)
    args = parser.parse_args(argv)
    func, names, unit = specs[args.command]
    try:
        value = func(*(getattr(args, name) for name in names))
    except ValueError as exc:
        parser.error(str(exc))
    print(f"{value:.6f} {unit}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
