"""Input layer of the MD34 analysis: folder layout, input paths and readers for the club's source files.

The club's files keep their original (Polish) file names, column names and category values: they are data and are
never modified. Each reader below renames the columns and translates the category values to English immediately
after loading, so that all downstream code works with English names only. A column or category value that is not in
the dictionaries raises an error instead of passing through untranslated.

Input folders are set with environment variables (see README.md and data/README.md):
  MD34_DATA      club files (activity calendar, Catapult athlete dictionary, daily player panel, questionnaires)
  MD34_PLAYERS   player list and staff position list
  MD34_CATAPULT  raw Catapult OpenField export, one folder per activity
"""
from pathlib import Path
import json
import os
import types
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLUB = Path(os.environ.get("MD34_DATA", ROOT / "data" / "club"))
PLAYERS = Path(os.environ.get("MD34_PLAYERS", ROOT / "data" / "players"))
CATAPULT = Path(os.environ.get("MD34_CATAPULT", ROOT / "data" / "catapult"))

# ---------------------------------------------------------------- output layout (created by the notebooks)
INTERMEDIATE = ROOT / "intermediate"
KEY_FILE = INTERMEDIATE / "key_DO_NOT_SHARE.csv"         # pseudonym <-> athlete id <-> questionnaire name; local only
UNITS_FILE = INTERMEDIATE / "units_10hz.csv"
RESULTS_A = ROOT / "results_A"
RESULTS_B = ROOT / "results_B"
RESULTS_AGREEMENT = ROOT / "results_agreement"
FIGURES = ROOT / "generated_figures"
REPRODUCIBILITY = ROOT / "reproducibility"
REFERENCE = REPRODUCIBILITY / "reference"

# ---------------------------------------------------------------- original input file names (data: not translated)
CALENDAR_FILE = CLUB / "kalendarz_aktywnosci.csv"
CATAPULT_DICTIONARY_FILE = CLUB / "slownik_zawodniczek.csv"
DAILY_PANEL_FILE = CLUB / "panel_dzienny.csv"
PLAYER_LIST_FILE = PLAYERS / "data" / "clean" / "players.csv"
POSITION_LIST_FILE = PLAYERS / "study_mip" / "input" / "mapowanie_pozycji.csv"

# ---------------------------------------------------------------- dictionaries: original name -> English name
CALENDAR_COLUMNS = {
    "activity_id": "activity_id", "data": "date", "sezon": "season", "start": "start", "koniec": "end",
    "czas_min": "duration_min", "nazwa": "name", "typ": "type", "zespol": "team", "rywal": "opponent",
    "gospodarz": "host", "rozgrywki": "competition", "md_tag": "md_tag", "faza": "phase", "uwaga": "note",
    "zrodlo_typu": "type_source", "dowod": "evidence", "n_zawodniczek": "n_players", "n_periodow": "n_periods",
    "periody": "periods", "n_plikow": "n_files", "kompletna": "complete", "w_analizie": "in_analysis",
}
CALENDAR_VALUES = {
    "type": {"mecz": "match", "trening": "training", "trening indywidualny": "individual training",
             "wykluczona": "excluded", "test": "test"},
    "team": {"pierwszy": "first", "rezerwy": "reserves", "CLJ": "CLJ", "rezerwy/CLJ": "reserves/CLJ",
             "nieznany": "unknown"},
    "competition": {"liga": "league", "puchar": "cup", "sparing": "friendly"},
    "phase": {"przygotowawczy": "preparatory", "roztrenowanie": "transition"},
}
CATAPULT_DICTIONARY_COLUMNS = {
    "athlete_id": "athlete_id", "imie_catapult": "first_name_catapult", "nazwisko_catapult": "last_name_catapult",
    "jersey": "jersey", "pozycja": "position_catapult", "usunieta": "deleted", "zawodniczka_ankiety": "survey_name",
    "dopasowanie": "matching", "n_aktywnosci": "n_activities", "pierwsza": "first_activity", "ostatnia": "last_activity",
}
DAILY_PANEL_COLUMNS = {
    "data": "date", "sezon": "season", "zawodniczka": "player_name", "dzien_sezonu": "season_day", "burn_in": "burn_in",
    "typ_dnia": "day_type", "md": "md", "dni_do_meczu": "days_to_match", "dni_od_meczu": "days_since_match",
    "druzyna_bez_zawodniczki": "team_without_player", "nie_grala_w_meczu": "did_not_play_match",
    "nieobecnosc_zalozona": "absence_assumed", "mala_zmiennosc_Z": "low_var_fatigue",
    # morning questionnaire items (1-5): Z fatigue, J sleep quality, B muscle soreness, O stress, M menstruation
    "Z": "fatigue", "J": "sleep", "B": "soreness", "O": "stress", "M": "menstruation", "hooper": "hooper",
    "Z_nast": "fatigue_next", "B_nast": "soreness_next", "hooper_nast": "hooper_next",
    "srpe_status": "srpe_status", "srpe": "srpe", "czas_srpe": "srpe_duration", "n_sesji": "n_sessions",
    "n_brak_srpe": "n_missing_srpe", "n_meczow": "n_matches", "mecz_bez_pomiaru_srpe": "match_without_srpe",
    "ext_status": "ext_status", "n_akt_cat": "n_activities_catapult", "ext_qc_ok": "ext_qc_ok",
    "mecz_bez_pomiaru_ext": "match_without_ext",
    # external load from an earlier project (other thresholds); dropped by 05_panel_B.ipynb and replaced by 10 Hz metrics
    "minuty": "minutes", "dystans": "distance", "hsr": "hsr", "sprint": "sprint", "player_load": "player_load",
    "akc_n": "acc_n", "dec_n": "dec_n", "trimp_v": "trimp_v", "energia_kjkg": "energy_kjkg",
    "mp_wysoka_min": "mp_high_min", "vmax": "vmax", "szczyt_1m_mpm": "peak_1m_mpm", "trimp_hr": "trimp_hr",
    "pl_na_m_trucht": "pl_per_m_jog", "as_S0": "as_S0", "as_a_przy5": "as_a_at5", "srpe_na_m": "srpe_per_m",
}
STATUS_VALUES = {"pomiar": "measured", "odpoczynek": "rest", "brak": "missing"}
DAILY_PANEL_VALUES = {
    "day_type": {"mecz": "match", "trening": "training", "wolne": "day_off", "nieobecna": "absent"},
    "srpe_status": STATUS_VALUES,
    "ext_status": STATUS_VALUES,
}
POSITION_LIST_COLUMNS = {"pseudonim": "pseudonym", "pozycja": "position"}


def _translate(df, columns, values, name):
    unknown = [c for c in df.columns if c not in columns]
    if unknown:
        raise ValueError(f"{name}: columns without an English name: {unknown}")
    df = df.rename(columns=columns)
    for col, mapping in values.items():
        bad = sorted(set(df[col].dropna().unique()) - set(mapping))
        if bad:
            raise ValueError(f"{name}: values of '{col}' without an English name: {bad}")
        df[col] = df[col].map(mapping, na_action="ignore")
    return df


def read_calendar(parse_dates=False):
    """Activity calendar: one row per activity (date, type, team, competition, staff microcycle tag, periods)."""
    df = pd.read_csv(CALENDAR_FILE)
    df = _translate(df, CALENDAR_COLUMNS, CALENDAR_VALUES, CALENDAR_FILE.name)
    if parse_dates:
        df["date"] = pd.to_datetime(df["date"])
    return df


def read_catapult_dictionary():
    """Mapping between Catapult athlete ids and the names used in the questionnaires (contains names: never output)."""
    return _translate(pd.read_csv(CATAPULT_DICTIONARY_FILE), CATAPULT_DICTIONARY_COLUMNS, {},
                      CATAPULT_DICTIONARY_FILE.name)


def read_daily_panel():
    """Daily player panel: full grid of player-days, day type, morning questionnaire, daily sRPE (contains names)."""
    df = pd.read_csv(DAILY_PANEL_FILE)
    df = _translate(df, DAILY_PANEL_COLUMNS, DAILY_PANEL_VALUES, DAILY_PANEL_FILE.name)
    df["date"] = pd.to_datetime(df["date"])
    return df


def read_player_list():
    """Player list (already in English): player_id (P_nn), survey_name, gps_name."""
    return pd.read_csv(PLAYER_LIST_FILE)


def read_position_list():
    """Staff position list: pseudonym (A_nn) and one position per player (positions are already in English)."""
    return _translate(pd.read_csv(POSITION_LIST_FILE), POSITION_LIST_COLUMNS, {}, POSITION_LIST_FILE.name)


def read_key():
    """Local pseudonym key written by 02_population.ipynb (never part of any output)."""
    return pd.read_csv(KEY_FILE)


def load_notebook(name, file):
    """Loads the definition cells of another notebook (all code cells without the tag "run") as a module."""
    module = types.ModuleType(name)
    nb = json.loads((ROOT / "notebooks" / file).read_text(encoding="utf-8"))
    for cell in nb["cells"]:
        if cell["cell_type"] == "code" and "run" not in cell["metadata"].get("tags", []):
            exec(compile("".join(cell["source"]), file, "exec"), module.__dict__)
    return module


_LOADED = {}


def call_notebook(file, function, *args):
    """Calls a function defined in a notebook; used by worker processes, which cannot import from a running notebook."""
    if file not in _LOADED:
        _LOADED[file] = load_notebook(file.split(".")[0], file)
    return getattr(_LOADED[file], function)(*args)
