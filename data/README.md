# Input data (not included)

The data belong to the club and are not distributed. To rerun the analysis with authorised access, place the files
below in the folders given by the environment variables (see the main README). All inputs are read-only; no notebook
modifies them.

`$MD34_CATAPULT` (default `data/catapult`): raw Catapult OpenField export, one folder per activity id with
`sensor_periods.csv` (10 Hz samples: timestamp, satellite fix, latitude, speed, acceleration, cumulative PlayerLoad,
metabolic power, period id) and the vendor period aggregates and profile files exported alongside.

`$MD34_DATA` (default `data/club`):
- `kalendarz_aktywnosci.csv`: activity calendar (date, activity type, competition, staff microcycle tag);
- `slownik_zawodniczek.csv`: mapping between questionnaire names and Catapult athlete ids;
- `panel_dzienny.csv`: daily player panel with day type, morning questionnaire items and daily session-RPE load.

`$MD34_PLAYERS` (default `data/players`):
- `data/clean/players.csv`: player list (internal id, questionnaire name, GNSS name);
- `study_mip/input/mapowanie_pozycji.csv`: staff position list (one position per player).

Every reader in `notebooks/md34_data.py` renames the original (Polish) columns and translates category values (for
example activity type `mecz` -> `match`, day type `wolne` -> `day_off`) right after loading; an unknown column or value
stops the analysis. The questionnaire items are Z (fatigue), J (sleep quality), B (muscle soreness) and O (overall mood;
column `stress` in the code).

The notebooks create `intermediate/` (intermediate files, including the local pseudonym key `key_DO_NOT_SHARE.csv`),
`population.csv`, `activities.csv`, `panel_B.csv`, the result folders `results_A/`, `results_B/`,
`results_agreement/`, `generated_figures/` and `report_*.txt`. These are excluded from version control (`.gitignore`).
