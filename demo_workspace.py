# SPDX-License-Identifier: GPL-3.0-only
"""Generate a new, entirely synthetic road-project workspace outside the source tree."""
import argparse
from contextlib import closing
from pathlib import Path

from pricing import Pricing
from registers import save
from workspace import Workspace


def create_demo(destination):
    path = Path(destination).expanduser().resolve()
    if path.is_relative_to(Path(__file__).resolve().parent):
        raise ValueError("Choose a destination outside the source tree")
    # Exclusive creation: never open, alter or overwrite an existing workspace.
    path.touch(mode=0o600, exist_ok=False)
    try:
        with closing(Workspace(path)) as w:
            project = w.create_project("ÖRNEK — Kurgusal yol projesi")
            cut = w.add_item(project, "DEMO-01", "Toprak işi (örnek)", "m3")
            asphalt = w.add_item(project, "DEMO-02", "Asfalt (örnek)", "t")
            contract = w.add_price(project, cut, "contract", "20", "Synthetic example")
            wearing = w.add_price(project, asphalt, "contract", "100", "Synthetic example")
            pricing = Pricing(w, project)
            labor = pricing.add_rate("DEMO-L", "Illustrative labour", "labor", "h",
                                     "Synthetic example", "50")
            plant = pricing.add_rate("DEMO-E", "Illustrative equipment", "equipment", "h",
                                     "Synthetic example", "100")
            revision = pricing.save(cut, [
                {"rate_id": labor, "coefficient": "0.1"},
                {"rate_id": plant, "coefficient": "0.15"},
            ], "10")
            proposed = pricing.propose(revision["id"])
            a = w.create_estimate(project, "A — İlk keşif")
            b = w.create_estimate(project, "B — Alternatif keşif")
            w.set_quantity(project, a, cut, contract, "1000")
            w.set_quantity(project, a, asphalt, wearing, "100")
            w.set_quantity(project, b, cut, proposed, "1100")
            w.set_quantity(project, b, asphalt, wearing, "100")
            save(w, project, "route", ["DEMO", "0+000", "0+500", "Örnek", "", "Taslak"])
            return project, a, b
    except Exception:
        # Remove only the newly created file on failure.
        path.unlink(missing_ok=True)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New SQLite file in an existing private directory")
    args = parser.parse_args()
    try:
        create_demo(args.destination)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print("Synthetic workspace created. Set OPENCIVIL_DB to its path before starting Studio.")
