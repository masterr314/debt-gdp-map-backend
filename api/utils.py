import os
from datetime import datetime

import requests
import pandas as pd
import pycountry
import io


def iso2_to_iso3(code):
    try:
        if not code or code.lower() == 'aggregates':
            return None
        country = pycountry.countries.get(alpha_2=code.upper())
        if country:
            return country.alpha_3
    except Exception:
        pass
    return None


DATA_CSV = "debt_imf.csv"
INDICATOR = "GGXWDG_NGDP"   # IMF: general government gross debt (% of GDP)
START_YEAR = 1980
END_YEAR = datetime.now().year   # up to current year


def download_imf_weo_debt(indicator=INDICATOR, start=START_YEAR, end=END_YEAR):
    """
    Downloads general government gross debt (% of GDP) from IMF WEO database.
    Returns a pandas DataFrame with columns: country, countryiso2, year, value, iso3
    """
    years_to_try = list(range(datetime.now().year, datetime.now().year - 5, -1))
    release_months = ['October', 'April']
    df = None

    for year in years_to_try:
        for release in release_months:
            url = f"https://www.imf.org/-/media/files/publications/weo/weo-database/{year}/{release}/weo{release[:3].lower()}{year}all.xls".lower()
            print("Requesting IMF WEO:", url)
            r = requests.get(url)
            if r.status_code == 200:
                try:
                    df = pd.read_csv(io.StringIO(r.text), delimiter='\t', thousands=',', encoding='latin1', low_memory=False, on_bad_lines='warn')
                    if 'WEO Subject Code' not in df.columns:
                        df = None
                        continue
                    break
                except Exception as e:
                    print(f"Error reading {url}: {e}")
                    df = None
                    continue
        if df is not None:
            break

    if df is None:
        raise RuntimeError("Failed to download IMF WEO data.")

    # Filter for the indicator
    df = df[(df['WEO Subject Code'] == indicator)]

    # Melt the year columns
    value_cols = [str(y) for y in range(start, end + 1) if str(y) in df.columns]
    df_melt = pd.melt(df, id_vars=['Country', 'ISO'], value_vars=value_cols, var_name='year', value_name='value')

    # Convert types
    df_melt['year'] = df_melt['year'].astype(int)
    df_melt['value'] = pd.to_numeric(df_melt['value'], errors='coerce')

    # Set iso3
    df_melt['iso3'] = df_melt['ISO'].apply(lambda x: x if isinstance(x, str) and len(x.strip()) == 3 else None)

    # Set countryiso2 to None for compatibility
    df_melt['countryiso2'] = None

    # Rename columns
    df_melt = df_melt.rename(columns={'Country': 'country'})

    return df_melt[['country', 'countryiso2', 'year', 'value', 'iso3']]


def ensure_data():
    if not os.path.exists(DATA_CSV):
        print("Data CSV not found locally — downloading from IMF WEO...")
        df = download_imf_weo_debt()
        df.to_csv(DATA_CSV, index=False)
        print("Saved", DATA_CSV)
    else:
        # quick check: load and ensure covers up to END_YEAR; re-download if not
        df = pd.read_csv(DATA_CSV)
        if df['year'].max() < END_YEAR:
            print("Local data older than current year; re-downloading...")
            df = download_imf_weo_debt()
            df.to_csv(DATA_CSV, index=False)

