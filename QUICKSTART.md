# Quick Start Guide

This guide will help you get the Dell Assets Knowledge Graph POC running in 5 simple steps.

## Step 1: Install StarDog Server

1. Download StarDog from https://www.stardog.com/download
2. Extract the downloaded file
3. Navigate to the StarDog directory and run:
   - **Windows**: `bin\stardog-admin.bat server start`
   - **Linux/Mac**: `bin/stardog-admin server start`
4. Verify it's running by visiting http://localhost:5820 in your browser

## Step 2: Install Python Dependencies

```bash
pip install -r requirements.txt
```

## Step 3: Configure Connection (Optional)

If your StarDog setup differs from defaults, edit `config.py`:

```python
STARDOG_ENDPOINT = "http://localhost:5820"  # Your StarDog URL
STARDOG_USERNAME = "admin"                   # Your username
STARDOG_PASSWORD = "admin"                   # Your password
STARDOG_DB_NAME = "dell_assets_kg"           # Database name
```

## Step 4: Set Up Database

```bash
python scripts/setup_stardog.py
```

This creates the database and loads the ontology. If asked to drop an existing database, type `y`.

## Step 5: Load Data and Run Queries

```bash
# Load sample data
python scripts/load_data.py

# Run example queries
python scripts/query_examples.py
```

## Expected Output

You should see results for all 5 business use cases:
1. Applications running on server001
2. Owner of app001
3. All databases hosted on Dell servers
4. Impact analysis if server001 fails
5. Assets connected to network001

## Troubleshooting

**"Connection refused" error**: Make sure StarDog server is running

**"Module not found" error**: Install dependencies with `pip install -r requirements.txt`

**"Database already exists"**: The setup script will ask if you want to recreate it

**No query results**: Ensure data was loaded successfully by checking the load_data.py output

## Next Steps

- Explore the SPARQL queries in `queries/use_case_queries.rq`
- Modify `data/sample_data.ttl` to add your own data
- Create custom queries in `scripts/query_examples.py`
- Check the full README.md for detailed documentation
