"""
build_national_data.py

One-off script that reads the raw CDC/NCHS natality files (NatYYYYus.zip,
one fixed-width record per US birth) and writes small monthly summaries for
adult mothers (18+) for the Time Series tab's United States charts. The raw
files are not committed; re-run this only if they change.

Run in terminal with:
python scripts/build_national_data.py <folder containing Nat2014us.zip ... Nat2024us.zip>

Field positions follow the NCHS natality user guide (same for 2014-2024).
Mother's race uses MRACE6 at position 107 (1 White, 2 Black, 3 AIAN,
4 Asian, 5 NHOPI, 6 More than one race). Positions 108-109 hold MRACE15,
a more detailed recode where 04-06 are Asian Indian, Chinese and Filipino.

"""

# importing libraries

import os
import sys
import subprocess
import zipfile
from collections import Counter
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NATIONAL_DIR = os.path.join(BASE_DIR, 'data', 'time_series', 'national')

YEARS = range(2014, 2025)

# adult age groups used in the CDC National Trends Race and Age notebook
AGE_GROUPS = [(18, 24, '18-24'), (25, 29, '25-29'), (30, 34, '30-34'), (35, 39, '35-39'), (40, 65, '40+')]

# 0-indexed slices into each record (user guide positions are 1-indexed)
FIELDS = {
    'month': slice(12, 14),                     # DOB_MM, positions 13-14
    'mager': slice(74, 76),                     # MAGER, positions 75-76
    'race': slice(106, 107),                    # MRACE6, position 107
    'trimester': slice(226, 227),               # PRECARE5, position 227
    'pre_pregnancy_diabetes': slice(312, 313),  # RF_PDIAB, position 313
    'gestational_diabetes': slice(313, 314),    # RF_GDIAB, position 314
    'chronic_hypertension': slice(314, 315),    # RF_CHYPE, position 315
    'gestational_hypertension': slice(315, 316),  # RF_PHYPE, position 316
    'birth_weight': slice(503, 507),            # DBWT, positions 504-507
}

CONDITIONS = ['pre_pregnancy_diabetes', 'gestational_diabetes', 'chronic_hypertension', 'gestational_hypertension']


def age_group(age):
    for low, high, label in AGE_GROUPS:
        if low <= age <= high:
            return label
    return None


def summarize_year(zip_path, year, births, ages, prenatal, conditions):
    """ streams one year's raw file and adds its records to the running counts

    Parameters
    ----------
    zip_path : str
        path to NatYYYYus.zip
    year : int
        the data year
    births, ages, prenatal, conditions : Counter
        running counts, updated in place

    Returns
    -------
    None.
    """

    # extract to a pipe so the ~5 GB text file never touches the disk. The NCHS zips use three
    # compression methods: deflate64 (method 9), which only unzip reads; PPMd (method 98, the
    # 2015 file), which only bsdtar (macOS tar) reads; and plain deflate (8), which both read
    method = zipfile.ZipFile(zip_path).infolist()[0].compress_type
    command = ['unzip', '-p', zip_path] if method == 9 else ['tar', '-xOf', zip_path]
    proc = subprocess.Popen(command, stdout=subprocess.PIPE)
    records = 0
    for raw in proc.stdout:
        records += 1
        line = raw.decode('latin1')
        try:
            age = int(line[FIELDS['mager']])
        except ValueError:
            continue
        group = age_group(age)
        race = line[FIELDS['race']]
        if group is None or race not in '123456':
            continue

        # skip births recorded without any of the four condition items (only in 2014 and 2015), which
        # appear to come from the older birth certificate. Its race categories aren't comparable: in
        # 2015 it puts about 2,500 births under NHOPI's "Other Pacific Islander" code. Most 2014
        # births like this have no MRACE6 at all, so skipping them in 2015 treats both years alike
        if all(line[FIELDS[condition]] == ' ' for condition in CONDITIONS):
            continue

        key = (year, int(line[FIELDS['month']]), '0' + race, group)
        births[key] += 1
        ages[key] += age
        prenatal[key + (line[FIELDS['trimester']],)] += 1

        for condition in CONDITIONS:
            conditions[key + (condition, line[FIELDS[condition]])] += 1

        # low birth weight is under 2,500 grams; 9999 means not stated
        try:
            weight = int(line[FIELDS['birth_weight']])
        except ValueError:
            weight = 9999
        status = 'U' if weight >= 9999 else ('Y' if weight < 2500 else 'N')
        conditions[key + ('low_birth_weight', status)] += 1
    proc.wait()

    # stop instead of silently writing summaries with a year missing
    if proc.returncode != 0 or records == 0:
        raise RuntimeError(f"could not read {zip_path} ({command[0]} exit code {proc.returncode}, {records} records)")
    print(f"  {records:,} records", flush=True)


def build_national(folder):
    """ writes national_births.csv, national_prenatal.csv and national_conditions.csv

    Parameters
    ----------
    folder : str
        folder holding Nat2014us.zip through Nat2024us.zip

    Returns
    -------
    None.
    """

    births, ages, prenatal, conditions = Counter(), Counter(), Counter(), Counter()
    for year in YEARS:
        print(f"reading {year}", flush=True)
        summarize_year(os.path.join(folder, f'Nat{year}us.zip'), year, births, ages, prenatal, conditions)

    keys = ['year', 'month', 'race', 'age_group']
    os.makedirs(NATIONAL_DIR, exist_ok=True)

    out = pd.DataFrame([k + (n, ages[k]) for k, n in births.items()], columns=keys + ['births', 'age_sum'])
    out.sort_values(keys).to_csv(os.path.join(NATIONAL_DIR, 'national_births.csv'), index=False)

    out = pd.DataFrame([k + (n,) for k, n in prenatal.items()], columns=keys + ['trimester', 'births'])
    out.sort_values(keys + ['trimester']).to_csv(os.path.join(NATIONAL_DIR, 'national_prenatal.csv'), index=False)

    out = pd.DataFrame([k + (n,) for k, n in conditions.items()], columns=keys + ['condition', 'status', 'births'])
    out.sort_values(keys + ['condition', 'status']).to_csv(
        os.path.join(NATIONAL_DIR, 'national_conditions.csv'), index=False)
    print("done", flush=True)


if __name__ == '__main__':
    build_national(sys.argv[1])
