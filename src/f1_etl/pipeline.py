import argparse
from .loaders_dim import load_drivers, load_constructors, load_circuits, load_seasons, load_status
from .loaders_fact import load_races_for_season, load_results_for_race, load_quali_for_race

parser = argparse.ArgumentParser()
parser.add_argument("start", type=int)
parser.add_argument("end", type=int)

def main(start: int, end: int):
    print("Loading dimensions...")
    load_seasons(start, end)
    load_status()
    from .loaders_dim import load_drivers_by_seasons, load_constructors_by_seasons
    load_drivers_by_seasons(start, end)
    load_constructors_by_seasons(start, end)
    # load_drivers() substituido por load_drivers_by_seasons()
    # load_constructors() substituido por load_constructors_by_seasons()
    for y in range(start, end + 1):
        print(f"Season {y} ...")
        load_circuits(y)
        races = load_races_for_season(y)
        for r in races:
            s, round_ = r["season"], r["round"]
            race_id = r["race_id"]
            load_results_for_race(s, round_, race_id)
            load_quali_for_race(s, round_, race_id)
    print("Done.")

if __name__ == "__main__":
    args = parser.parse_args()
    main(args.start, args.end)
