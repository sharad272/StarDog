"""
Data Loading Script for StarDog
This script loads sample data into the Dell Assets Knowledge Graph
"""

import stardog
import sys
import os

# Add parent directory to path to import config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def load_data():
    """Load sample data into the StarDog database"""
    
    print("Connecting to StarDog database...")
    
    try:
        # Connect to the database
        with stardog.Connection(
            config.STARDOG_DB_NAME,
            endpoint=config.STARDOG_ENDPOINT,
            username=config.STARDOG_USERNAME,
            password=config.STARDOG_PASSWORD
        ) as conn:
            print(f"Connected to database '{config.STARDOG_DB_NAME}'")
            
            # Check if data file exists
            data_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), config.DATA_FILE)
            if not os.path.exists(data_path):
                print(f"Error: Data file not found at {data_path}")
                return False
            
            # Load data
            print(f"Loading data from {data_path}...")
            
            conn.begin()
            conn.add(stardog.content.File(data_path))
            conn.commit()
            
            print("Data loaded successfully!")
            
            # Verify data load
            print("\nVerifying data load...")
            count_query = """
                SELECT (COUNT(?s) AS ?total) 
                WHERE { 
                    ?s a ?type 
                }
            """
            result = conn.select(count_query)
            total_triples = result['results']['bindings'][0]['total']['value']
            print(f"Total entities loaded: {total_triples}")
            
            # Show breakdown by entity type
            type_query = """
                SELECT ?type (COUNT(?s) AS ?count)
                WHERE {
                    ?s a ?type
                }
                GROUP BY ?type
                ORDER BY DESC(?count)
            """
            type_result = conn.select(type_query)
            
            print("\nEntity breakdown:")
            for binding in type_result['results']['bindings']:
                type_uri = binding['type']['value']
                count = binding['count']['value']
                # Extract local name from URI
                type_name = type_uri.split('#')[-1] if '#' in type_uri else type_uri.split('/')[-1]
                print(f"  {type_name}: {count}")
            
            return True
        
    except Exception as e:
        print(f"Error loading data: {str(e)}")
        return False

def clear_data():
    """Clear all data from the database"""
    print("Clearing existing data...")
    
    try:
        with stardog.Connection(
            config.STARDOG_DB_NAME,
            endpoint=config.STARDOG_ENDPOINT,
            username=config.STARDOG_USERNAME,
            password=config.STARDOG_PASSWORD
        ) as conn:
            # Delete all triples (keep ontology)
            delete_query = """
                DELETE {
                    ?s ?p ?o
                }
                WHERE {
                    ?s ?p ?o
                    FILTER (!isBlank(?s))
                }
            """
            
            conn.update(delete_query)
            print("Data cleared successfully!")
            return True
        
    except Exception as e:
        print(f"Error clearing data: {str(e)}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Data Loading for Dell Assets Knowledge Graph")
    print("=" * 60)
    print()
    
    if len(sys.argv) > 1 and sys.argv[1] == '--clear':
        if clear_data():
            print("\n[OK] Data cleared successfully!")
        else:
            print("\n[ERROR] Failed to clear data")
            sys.exit(1)
    else:
        if load_data():
            print("\n[OK] Data loaded successfully!")
            print("\nNext steps:")
            print("Run 'python scripts/query_examples.py' to test queries")
            sys.exit(0)
        else:
            print("\n[ERROR] Failed to load data")
            sys.exit(1)
