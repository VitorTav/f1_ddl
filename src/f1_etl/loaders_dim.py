from .ergast_client import ErgastClient
from .db import get_engine, upsert_many

client = ErgastClient()
engine = get_engine()

SQL_UPSERT_DRIVERS = """
insert into f1.drivers (driver_id, code, permanent_number, given_name, family_name, date_of_birth, nationality, url, updated_at)
values (:driver_id, :code, :permanent_number, :given_name, :family_name, :date_of_birth, :nationality, :url, now())
on conflict (driver_id) do update set
  code = excluded.code,
  permanent_number = excluded.permanent_number,
  given_name = excluded.given_name,
  family_name = excluded.family_name,
  date_of_birth = excluded.date_of_birth,
  nationality = excluded.nationality,
  url = excluded.url,
  updated_at = now();
"""

SQL_UPSERT_CONSTRUCTORS = """
insert into f1.constructors (constructor_id, name, nationality, url, updated_at)
values (:constructor_id, :name, :nationality, :url, now())
on conflict (constructor_id) do update set
  name = excluded.name,
  nationality = excluded.nationality,
  url = excluded.url,
  updated_at = now();
"""

SQL_UPSERT_CIRCUITS = """
insert into f1.circuits (circuit_id, name, locality, country, latitude, longitude, url, updated_at)
values (:circuit_id, :name, :locality, :country, :latitude, :longitude, :url, now())
on conflict (circuit_id) do update set
  name = excluded.name,
  locality = excluded.locality,
  country = excluded.country,
  latitude = excluded.latitude,
  longitude = excluded.longitude,
  url = excluded.url,
  updated_at = now();
"""

SQL_UPSERT_SEASONS = """
insert into f1.seasons (season, url) values (:season, :url)
on conflict (season) do nothing;
"""

SQL_UPSERT_STATUS = """
insert into f1.status (status_id, status) values (:status_id, :status)
on conflict (status_id) do update set status = excluded.status;
"""

def load_drivers():
    rows = []
    for page in client.paginate("drivers"):
        for d in page["MRData"]["DriverTable"]["Drivers"]:
            rows.append({
                "driver_id": d["driverId"],
                "code": d.get("code"),
                "permanent_number": int(d["permanentNumber"]) if d.get("permanentNumber") else None,
                "given_name": d.get("givenName"),
                "family_name": d.get("familyName"),
                "date_of_birth": d.get("dateOfBirth"),
                "nationality": d.get("nationality"),
                "url": d.get("url"),
            })
    return upsert_many(engine, SQL_UPSERT_DRIVERS, rows)

def load_constructors():
    rows = []
    for page in client.paginate("constructors"):
        for c in page["MRData"]["ConstructorTable"]["Constructors"]:
            rows.append({
                "constructor_id": c["constructorId"],
                "name": c.get("name"),
                "nationality": c.get("nationality"),
                "url": c.get("url"),
            })
    return upsert_many(engine, SQL_UPSERT_CONSTRUCTORS, rows)

def load_circuits(season: int | None = None):
    rows = []
    path = f"{season}/circuits" if season else "circuits"
    for page in client.paginate(path):
        for c in page["MRData"]["CircuitTable"]["Circuits"]:
            loc = c.get("Location", {})
            rows.append({
                "circuit_id": c["circuitId"],
                "name": c.get("circuitName"),
                "locality": loc.get("locality"),
                "country": loc.get("country"),
                "latitude": float(loc["lat"]) if loc.get("lat") else None,
                "longitude": float(loc["long"]) if loc.get("long") else None,
                "url": c.get("url"),
            })
    return upsert_many(engine, SQL_UPSERT_CIRCUITS, rows)

def load_seasons(start: int, end: int):
    rows = []
    for page in client.paginate("seasons", params={"limit": 1000}):
        for s in page["MRData"]["SeasonTable"]["Seasons"]:
            year = int(s["season"])
            if start <= year <= end:
                rows.append({"season": year, "url": s.get("url")})
    return upsert_many(engine, SQL_UPSERT_SEASONS, rows)

def load_status():
    rows = []
    for page in client.paginate("status", params={"limit": 1000}):
        for s in page["MRData"]["StatusTable"]["Status"]:
            rows.append({"status_id": int(s["statusId"]), "status": s["status"]})
    return upsert_many(engine, SQL_UPSERT_STATUS, rows)

# ---- ADIÇÕES: loaders por faixa de temporadas ----

def load_drivers_by_seasons(start: int, end: int):
    """Carrega drivers percorrendo temporadas (1990..2025) para cobrir históricos como 'senna'."""
    rows_map = {}
    for season in range(start, end + 1):
        for page in client.paginate(f"{season}/drivers"):
            for d in page["MRData"]["DriverTable"]["Drivers"]:
                driver_id = d["driverId"]
                rows_map[driver_id] = {
                    "driver_id": driver_id,
                    "code": d.get("code"),
                    "permanent_number": int(d["permanentNumber"]) if d.get("permanentNumber") else None,
                    "given_name": d.get("givenName"),
                    "family_name": d.get("familyName"),
                    "date_of_birth": d.get("dateOfBirth"),
                    "nationality": d.get("nationality"),
                    "url": d.get("url"),
                }
    return upsert_many(engine, SQL_UPSERT_DRIVERS, list(rows_map.values()))

def load_constructors_by_seasons(start: int, end: int):
    """Carrega construtores percorrendo temporadas para cobrir históricos completos."""
    rows_map = {}
    for season in range(start, end + 1):
        for page in client.paginate(f"{season}/constructors"):
            for c in page["MRData"]["ConstructorTable"]["Constructors"]:
                cid = c["constructorId"]
                rows_map[cid] = {
                    "constructor_id": cid,
                    "name": c.get("name"),
                    "nationality": c.get("nationality"),
                    "url": c.get("url"),
                }
    return upsert_many(engine, SQL_UPSERT_CONSTRUCTORS, list(rows_map.values()))
