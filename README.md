# spotify-clone-dbt

A synthetic "Spotify-clone" dataset + dbt project, meant as a vibe-coding
playground for learning dbt. It's already working end to end — your job is
to break it, extend it, and rebuild it in your own way.

## What's here

```
scripts/generate_data.py   # Faker-based generator for raw CSVs
seeds/                     # raw_users, raw_artists, raw_tracks, raw_plays, raw_subscriptions
models/staging/            # 1:1 cleaned views over each seed
models/marts/
  dim_users.sql             # one row per user + their current plan
  fct_plays.sql              # one row per streaming event, enriched
  mart_user_activity.sql    # weekly listening rollup per user
  mart_top_tracks.sql       # play counts + skip rate per track
  mart_churn.sql            # churn flag based on plan status + listening recency
dbt_project.yml
profiles.yml                # points dbt at a local spotify.duckdb file
```

## Setup

```bash
pip install dbt-duckdb faker

# (re)generate the raw data — tweak --users/--tracks/--plays/--seed for a different dataset
python3 scripts/generate_data.py

export DBT_PROFILES_DIR=.
dbt seed     # load raw CSVs into DuckDB
dbt build    # run all models + tests
```

Then poke around the output:

```bash
python3 -c "
import duckdb
con = duckdb.connect('spotify.duckdb')
print(con.sql('select * from main_marts.mart_churn limit 10').df())
"
```

Or point any BI tool / Evidence / a Streamlit app at `spotify.duckdb`.

## Suggested next challenges (in rough difficulty order)

1. **Add a `mart_genre_trends` model** — plays per genre per month. Practice
   `date_trunc`, `group by`, and deciding what belongs in staging vs marts.
2. **Convert `fct_plays` to incremental** — right now it fully rebuilds every
   run. Make it an `incremental` materialization keyed on `play_id`, so
   `dbt run` only processes new plays. This is the single best exercise for
   understanding *why* incremental models exist.
3. **Add a `dbt_utils` or `dbt_expectations` test** — install the package
   (`packages.yml`), then replace a couple of your hand-rolled tests with
   `dbt_utils.accepted_range` or `expect_column_values_to_be_between`.
4. **Build a proper SCD on subscriptions** — use `dbt snapshot` on
   `raw_subscriptions` instead of hand-writing the "most recent row per user"
   logic in `dim_users`. Compare the two approaches.
5. **Write a custom singular test** — e.g. assert no user has overlapping
   subscription date ranges. Put it in `tests/`.
6. **Add exposures** — document that `mart_churn` powers a "Retention
   Dashboard" using an `exposures.yml`, then run `dbt docs generate && dbt
   docs serve` and look at the DAG.
7. **Make the generator messier** — reintroduce real-world grime: duplicate
   plays, null emails, users with no plays at all, tracks with negative
   duration. Then fix it via staging-layer defensive SQL instead of
   regenerating clean data. This is the closest thing to what real dbt work
   feels like.
8. **Add CI** — GitHub Action that runs `dbt build` on every PR against a
   fresh DuckDB file, so tests gate merges.

## Notes

- `days_since_last_play` and `is_likely_churned` in `mart_churn` are anchored
  to the most recent play in the dataset (not `today()`), so the mart stays
  meaningful even if you don't regenerate data for a while.
- Regenerating with a different `--seed` gives you a full fresh dataset —
  useful for testing that your models don't have hardcoded assumptions.
