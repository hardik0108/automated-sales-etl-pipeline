# Automated Sales ETL Pipeline

## Project Overview

This project demonstrates an ETL (Extract, Transform, Load) pipeline built using Python, Pandas, and MySQL. It processes sales data from a CSV file, cleans invalid records, loads the cleaned data into MySQL, and generates sales summaries using SQL.

## Technologies Used

- Python
- Pandas
- NumPy
- MySQL
- SQL

## Project Features

- Extract sales records from CSV files
- Clean missing, duplicate, and invalid records
- Transform sales data and calculate total amounts
- Load cleaned data into a MySQL staging table
- Analyze revenue, products, and sales trends using SQL
- Log pipeline execution and errors
- Test performance with a synthetic 100,000-row dataset

## Project Structure

```text
sales pipeline/
├── data/
│   └── sales.csv
├── src/
│   ├── extract.py
│   ├── transform.py
│   └── load.py
├── logs/
├── main.py
├── reports.sql
├── requirements.txt
└── README.md
```

## Installation

1. Clone this repository.
2. Create and activate a Python virtual environment.
3. Install the dependencies:

```bash
pip install -r requirements.txt
```

4. Create the MySQL database and required tables using the project's SQL schema.
5. Configure your local MySQL connection securely.
6. Run the pipeline:

```bash
python main.py
```

## Data Analysis

The SQL reports analyze:

- Total sales revenue
- Total orders and quantities sold
- Revenue by product and category
- Daily sales trends
- Customer spending

## Performance Testing

The pipeline was tested using a synthetic sales dataset containing 100,000 raw rows. An end-to-end runtime of approximately 5.20 seconds was measured on the development machine.

The cleaned record count and runtime should be verified against the actual execution results and may vary across systems.

## Learning Outcomes

This project helped me practice ETL development, data cleaning, SQL aggregation, database integration, error handling, and basic performance testing.

## Future Improvements

- Add automated data validation
- Improve duplicate prevention
- Add detailed stage-by-stage performance metrics
- Create sales dashboards and visualizations
- Improve incremental data loading

## Author

A student project developed for learning Python, SQL, and data engineering concepts.