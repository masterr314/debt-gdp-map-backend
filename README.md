# Debt GDP Map Backend

This is the Flask backend for the Debt GDP Map application. It serves API endpoints to fetch years and debt data from the IMF World Economic Outlook database.

## Installation

1. Clone the repository:
   ```
   git clone <repository-url>
   cd debt-gdp-map-backend
   ```

2. Create a virtual environment (optional but recommended):
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

## Running the Server

Run the Flask app:
```
python app.py
```

The server will start on `http://127.0.0.1:5000`.

## API Endpoints

- `/api/years`: Get available years.
- `/api/data?year=<year>`: Get debt data for a specific year.
- `/api/csv`: Download the raw CSV data.

## Data Source

Data is fetched from the IMF World Economic Outlook (WEO) database for general government gross debt (% of GDP).

The data is downloaded and cached in `debt_imf.csv` on first run.

## Dependencies

See `requirements.txt` for the list of Python packages required.
