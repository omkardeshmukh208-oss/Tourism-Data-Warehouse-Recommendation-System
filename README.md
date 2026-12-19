# Tourism Data Warehouse and Recommendation Engine

## Objective

This project builds a complete Tourism Data Warehouse system that stores tourist visit information and applies data mining techniques to recommend destinations based on previous travel patterns.

## Features

- Synthetic tourism dataset with 2,400 trip records.
- MySQL star schema with one fact table and five dimension tables.
- ETL pipeline for cleaning, transforming, and loading CSV data.
- Apriori association-rule mining for destination combinations.
- Collaborative filtering using cosine similarity.
- Modern Streamlit dashboard with sidebar navigation and filters.
- Analytics, warehouse documentation, recommendations, reports, and downloadable CSV outputs.

## Tech Stack

- Python
- Streamlit
- MySQL
- Pandas
- Scikit-learn
- Mlxtend
- Plotly / Matplotlib

## Project Structure

```text
tourism-recommendation-system/
├── dataset/
│   ├── generate_dataset.py
│   └── tourism_data.csv
├── database/
│   ├── schema.sql
│   └── mysql_connection.py
├── etl/
│   └── etl.py
├── models/
│   ├── apriori_model.py
│   ├── collaborative_filtering.py
│   └── saved_models/
├── dashboard/
│   ├── app.py
│   ├── analytics.py
│   ├── recommendations.py
│   ├── reports.py
│   └── warehouse_view.py
├── notebooks/
│   └── analysis.ipynb
├── screenshots/
├── README.md
└── requirements.txt
```

## Installation

```bash
cd tourism-recommendation-system
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS or Linux, activate the virtual environment with:

```bash
source .venv/bin/activate
```

## Dataset

The generated CSV is stored at:

```text
dataset/tourism_data.csv
```

To regenerate it:

```bash
python dataset/generate_dataset.py
```

Dataset columns:

- tourist_id
- tourist_name
- age
- gender
- city
- state
- country
- season
- travel_type
- destination
- budget
- hotel_rating
- travel_date
- days_spent
- trip_rating

## Database Setup

1. Start MySQL.
2. Create the warehouse schema:

```bash
mysql -u root -p < database/schema.sql
```

3. Optional environment variables:

```bash
set MYSQL_HOST=localhost
set MYSQL_PORT=3306
set MYSQL_USER=root
set MYSQL_PASSWORD=your_password
set MYSQL_DATABASE=tourism_dw
```

PowerShell users can set them like this:

```powershell
$env:MYSQL_HOST="localhost"
$env:MYSQL_USER="root"
$env:MYSQL_PASSWORD="your_password"
$env:MYSQL_DATABASE="tourism_dw"
```

## Run ETL

```bash
python etl/etl.py
```

The ETL script:

- Reads `dataset/tourism_data.csv`
- Cleans missing and invalid values
- Loads dimension tables
- Loads `FactTouristVisits`

## Train Recommendation Models

```bash
python models/apriori_model.py
python models/collaborative_filtering.py
```

Saved model outputs are written to:

```text
models/saved_models/
```

## Run Streamlit App

```bash
streamlit run dashboard/app.py
```

On Windows, you can also start it with:

```bat
.\run_dashboard.bat
```

The launcher creates the virtual environment and installs dependencies if they
are missing.

Open the app at:

```text
http://localhost:8501
```

Do not run this project with VS Code Live Server. Live Server opens port `5500`
and shows a static folder listing; it cannot run this Python Streamlit dashboard.

The dashboard includes:

- Home Page
- Analytics Dashboard
- Recommendation System
- Data Warehouse Page
- Reports Page

## Data Warehouse Design

Fact table:

- `FactTouristVisits`

Dimension tables:

- `DimTourist`
- `DimLocation`
- `DimSeason`
- `DimTravelType`
- `DimTime`

The schema uses surrogate keys in dimensions and foreign keys in the fact table.

## Sample OLAP Queries

Top destinations:

```sql
SELECT dl.destination, COUNT(*) AS total_visits, ROUND(AVG(f.trip_rating), 2) AS avg_rating
FROM FactTouristVisits f
JOIN DimLocation dl ON f.location_key = dl.location_key
GROUP BY dl.destination
ORDER BY total_visits DESC;
```

Seasonal budget trend:

```sql
SELECT ds.season_name, COUNT(*) AS visits, ROUND(AVG(f.budget), 2) AS avg_budget
FROM FactTouristVisits f
JOIN DimSeason ds ON f.season_key = ds.season_key
GROUP BY ds.season_name
ORDER BY visits DESC;
```

Yearly destination performance:

```sql
SELECT dt.year_number, dl.destination, COUNT(*) AS visits, ROUND(AVG(f.trip_rating), 2) AS avg_rating
FROM FactTouristVisits f
JOIN DimTime dt ON f.time_key = dt.time_key
JOIN DimLocation dl ON f.location_key = dl.location_key
GROUP BY dt.year_number, dl.destination
ORDER BY dt.year_number, visits DESC;
```

## Screenshots

Add screenshots of your running dashboard in the `screenshots/` folder:

- Home page
- Analytics dashboard
- Recommendation system
- Data warehouse page
- Reports page

## Future Improvements

- Add user authentication for administrators.
- Schedule ETL using Airflow or cron.
- Connect the dashboard directly to MySQL for live reporting.
- Add content-based recommendation using destination metadata.
- Deploy the Streamlit app to Streamlit Community Cloud or an internal server.


## Project Screenshots

### 1. Main Dashboard
![Tourism Dashboard](screenshots/dashboard.png)

### 2. Recommendation Engine
![Recommendation Engine](screenshots/recommendations.png)

### 3. Tourism Analytics
![Tourism Analytics](screenshots/analytics.png)

## Author

**Omkar Anant Deshmukh**

- GitHub: [omkardeshmukh208-oss](https://github.com/omkardeshmukh208-oss)
- LinkedIn: [Omkar Deshmukh](https://www.linkedin.com/in/omkar-deshmukh-b4381131b/)
- Email: omkardeshmukh208@gmail.com