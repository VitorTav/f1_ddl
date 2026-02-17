from .ergast_client import ErgastClient
from .db import get_engine
from sqlalchemy import text

client = ErgastClient()
engine = get_engine()

SQL_UPSERT_RACES = text("""
insert into f1.races (season, round, circuit_id, name, race_date, race_time, url)
values (:season, :round, :circuit_id, :name, :race_date, :race_time, :url)
on conflict (season, round) do update set
  circuit_id = excluded.circuit_id,
  name = excluded.name,
  race_date = excluded.race_date,
  race_time = excluded.race_time,
  url = excluded.url;
""")

SQL_UPSERT_RESULTS = text("""
insert into f1.results (race_id, driver_id, constructor_id, car_number, grid, position, position_text, points, laps, status, time_millis, fastest_lap_rank, fastest_lap_lap, fastest_lap_time)
values (:race_id, :driver_id, :constructor_id, :car_number, :grid, :position, :position_text, :points, :laps, :status, :time_millis, :fastest_lap_rank, :fastest_lap_lap, :fastest_lap_time)
on conflict (race_id, driver_id) do update set
  constructor_id = excluded.constructor_id,
  car_number = excluded.car_number,
  grid = excluded.grid,
  position = excluded.position,
  position_text = excluded.position_text,
  points = excluded.points,
  laps = excluded.laps,
  status = excluded.status,
  time_millis = excluded.time_millis,
  fastest_lap_rank = excluded.fastest_lap_rank,
  fastest_lap_lap = excluded.fastest_lap_lap,
  fastest_lap_time = excluded.fastest_lap_time;
""")

SQL_UPSERT_QUALI = text("""
insert into f1.qualifying (race_id, driver_id, constructor_id, position, q1, q2, q3)
values (:race_id, :driver_id, :constructor_id, :position, :q1, :q2, :q3)
on conflict (race_id, driver_id) do update set
  constructor_id = excluded.constructor_id,
  position = excluded.position,
  q1 = excluded.q1,
  q2 = excluded.q2,
  q3 = excluded.q3;
""")

def _rows_races(data):
    rows = []
    for r in data["MRData"]["RaceTable"]["Races"]:
        race_time = (r.get("time") or None)
        circ = r.get("Circuit", {})
        rows.append({
            "season": int(r["season"]),
            "round": int(r["round"]),
            "circuit_id": circ.get("circuitId"),
            "name": r.get("raceName"),
            "race_date": r.get("date"),
            "race_time": race_time.split("Z")[0] if race_time else None,
            "url": r.get("url"),
        })
    return rows

def load_races_for_season(season: int):
    pages = list(client.paginate(f"{season}"))
    race_rows = []
    for p in pages:
        race_rows.extend(_rows_races(p))
    with engine.begin() as conn:
        # 1) UPSERT (executemany) sem RETURNING
        conn.execute(SQL_UPSERT_RACES, race_rows)
        # 2) Seleciona o mapeamento (garantido para a temporada)
        res = conn.execute(
            text("select race_id, season, round from f1.races where season = :season"),
            {"season": season}
        )
        inserted = [dict(r) for r in res.mappings().all()]
    return inserted

def load_results_for_race(season: int, round_: int, race_id: int):
    data = client.get(f"{season}/{round_}/results")
    rows = []
    races = data["MRData"]["RaceTable"]["Races"]
    if not races:
        return 0
    for r in races[0]["Results"]:
        fl = r.get("FastestLap") or {}
        time = (r.get("Time") or {}).get("millis")
        rows.append({
            "race_id": race_id,
            "driver_id": r["Driver"]["driverId"],
            "constructor_id": r["Constructor"]["constructorId"],
            "car_number": int(r.get("number") or 0) or None,
            "grid": int(r.get("grid") or 0) or None,
            "position": int(r.get("position") or 0) or None,
            "position_text": r.get("positionText"),
            "points": float(r.get("points") or 0),
            "laps": int(r.get("laps") or 0) or None,
            "status": r.get("status"),
            "time_millis": int(time) if time else None,
            "fastest_lap_rank": int(fl.get("rank") or 0) or None,
            "fastest_lap_lap": int((fl.get("lap") or 0)) or None,
            "fastest_lap_time": ((fl.get("Time") or {}).get("time"))
        })
    with engine.begin() as conn:
        conn.execute(SQL_UPSERT_RESULTS, rows)
    return len(rows)

def load_quali_for_race(season: int, round_: int, race_id: int):
    data = client.get(f"{season}/{round_}/qualifying")
    if int(data["MRData"].get("total", 0)) == 0:
        return 0
    rows = []
    races = data["MRData"]["RaceTable"]["Races"]
    if not races:
        return 0
    for q in races[0]["QualifyingResults"]:
        rows.append({
            "race_id": race_id,
            "driver_id": q["Driver"]["driverId"],
            "constructor_id": q["Constructor"]["constructorId"],
            "position": int(q.get("position") or 0) or None,
            "q1": q.get("Q1"),
            "q2": q.get("Q2"),
            "q3": q.get("Q3"),
        })
    with engine.begin() as conn:
        conn.execute(SQL_UPSERT_QUALI, rows)
    return len(rows)
