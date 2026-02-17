-- schema
create schema if not exists f1;

-- dimensões
create table if not exists f1.drivers (
  driver_id text primary key,
  code text,
  permanent_number int,
  given_name text not null,
  family_name text not null,
  date_of_birth date,
  nationality text,
  url text,
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);

create table if not exists f1.constructors (
  constructor_id text primary key,
  name text not null,
  nationality text,
  url text,
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);

create table if not exists f1.circuits (
  circuit_id text primary key,
  name text not null,
  locality text,
  country text,
  latitude numeric,
  longitude numeric,
  url text,
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);

create table if not exists f1.seasons (
  season int primary key,
  url text,
  created_at timestamptz default now()
);

create table if not exists f1.status (
  status_id int primary key,
  status text not null
);

-- eventos
create table if not exists f1.races (
  race_id bigserial primary key,
  season int not null references f1.seasons(season),
  round int not null,
  circuit_id text not null references f1.circuits(circuit_id),
  name text not null,
  race_date date,
  race_time time,
  url text,
  unique (season, round)
);

-- fatos
create table if not exists f1.results (
  race_id bigint not null references f1.races(race_id),
  driver_id text not null references f1.drivers(driver_id),
  constructor_id text not null references f1.constructors(constructor_id),
  car_number int,
  grid int,
  position int,
  position_text text,
  points numeric,
  laps int,
  status text,
  time_millis bigint,
  fastest_lap_rank int,
  fastest_lap_lap int,
  fastest_lap_time text,
  primary key (race_id, driver_id)
);

create table if not exists f1.qualifying (
  race_id bigint not null references f1.races(race_id),
  driver_id text not null references f1.drivers(driver_id),
  constructor_id text not null references f1.constructors(constructor_id),
  position int,
  q1 text,
  q2 text,
  q3 text,
  primary key (race_id, driver_id)
);

create table if not exists f1.sprint_results (
  race_id bigint not null references f1.races(race_id),
  driver_id text not null references f1.drivers(driver_id),
  constructor_id text not null references f1.constructors(constructor_id),
  car_number int,
  grid int,
  position int,
  position_text text,
  points numeric,
  laps int,
  status text,
  time_millis bigint,
  fastest_lap_rank int,
  fastest_lap_lap int,
  fastest_lap_time text,
  primary key (race_id, driver_id)
);

create table if not exists f1.driver_standings (
  season int not null,
  round int not null,
  driver_id text not null references f1.drivers(driver_id),
  position int,
  points numeric,
  wins int,
  primary key (season, round, driver_id)
);

create table if not exists f1.constructor_standings (
  season int not null,
  round int not null,
  constructor_id text not null references f1.constructors(constructor_id),
  position int,
  points numeric,
  wins int,
  primary key (season, round, constructor_id)
);

create table if not exists f1.lap_times (
  race_id bigint not null references f1.races(race_id),
  driver_id text not null references f1.drivers(driver_id),
  lap int not null,
  position int,
  time text,
  milliseconds int,
  primary key (race_id, driver_id, lap)
);

create table if not exists f1.pit_stops (
  race_id bigint not null references f1.races(race_id),
  driver_id text not null references f1.drivers(driver_id),
  stop int not null,
  lap int,
  time text,
  duration text,
  milliseconds int,
  primary key (race_id, driver_id, stop)
);

-- índices úteis
create index if not exists idx_results_constructor on f1.results(constructor_id);
create index if not exists idx_results_position on f1.results(position);
create index if not exists idx_qualifying_position on f1.qualifying(position);
create index if not exists idx_laps_driver on f1.lap_times(driver_id);
