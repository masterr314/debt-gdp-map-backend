from flask import jsonify, request, send_file
import pandas as pd

from .blueprint import api
from .utils import (
    ensure_data,
    DATA_CSV,
)


@api.route("/years")
def api_years():
    ensure_data()
    df = pd.read_csv(DATA_CSV)
    years = sorted(df['year'].dropna().unique().tolist())
    return jsonify(years)


@api.route("/data")
def api_data():
    """
    GET /api/data?year=2020
    returns JSON array: [{country, iso3, value}]
    """
    year = request.args.get("year", type=int)
    if year is None:
        return jsonify({"error": "specify ?year=YYYY"}), 400
    ensure_data()
    df = pd.read_csv(DATA_CSV)
    df_year = df[df['year'] == year].copy()
    # Keep iso3 and value
    out = []
    for _, row in df_year.iterrows():
        iso3 = row.get("iso3")
        if pd.isna(iso3):
            iso3 = None
        out.append({
            "country": row.get("country"),
            "iso3": iso3,
            "value": None if pd.isna(row.get("value")) else float(row.get("value"))
        })
    return jsonify(out)


@api.route("/csv")
def api_csv():
    """Download the raw CSV used by the app."""
    ensure_data()
    return send_file(DATA_CSV, as_attachment=True)

