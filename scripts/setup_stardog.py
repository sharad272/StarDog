"""
StarDog Database Setup Script
This script connects to StarDog server and creates the database for the Dell Assets Knowledge Graph
"""

import stardog
import sys
import os

# Add parent directory to path to import config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def setup_database():
    """Create and configure the StarDog database"""
    
    print("Connecting to StarDog server...")
    
    try:
        # Connect to StarDog admin
        with stardog.Admin(
            endpoint=config.STARDOG_ENDPOINT,
            username=config.STARDOG_USERNAME,
            password=config.STARDOG_PASSWORD
        ) as admin:
            print(f"Connected to StarDog at {config.STARDOG_ENDPOINT}")
            
            # Check if database already exists
            if config.STARDOG_DB_NAME in [db.name for db in admin.databases()]:
                print(f"Database '{config.STARDOG_DB_NAME}' already exists.")
                print("Using existing database.")
                return True
            
            # Create new database
            print(f"Creating database '{config.STARDOG_DB_NAME}'...")
            
            # Database options
            options = {
                'search.enabled': 'true',
                'edge.properties': 'true',
                'index.literals': 'true',
                'index.literal.datatypes': 'true'
            }
            
            admin.new_database(config.STARDOG_DB_NAME, options=options)
            
            print(f"Database '{config.STARDOG_DB_NAME}' created successfully!")
        
            # Load ontology
            print("Loading ontology...")
            # Adjust path since script is in scripts/ subdirectory
            ontology_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), config.ONTOLOGY_FILE)
            if os.path.exists(ontology_path):
                # Create a connection to load data
                with stardog.Connection(
                    config.STARDOG_DB_NAME,
                    endpoint=config.STARDOG_ENDPOINT,
                    username=config.STARDOG_USERNAME,
                    password=config.STARDOG_PASSWORD
                ) as conn:
                    conn.begin()
                    conn.add(stardog.content.File(ontology_path))
                    conn.commit()
                print("Ontology loaded successfully!")
            else:
                print(f"Warning: Ontology file not found at {ontology_path}")
            
            print("\nDatabase setup completed successfully!")
            print(f"Database name: {config.STARDOG_DB_NAME}")
            print(f"Endpoint: {config.STARDOG_ENDPOINT}")
            
            return True
        
    except Exception as e:
        print(f"Error setting up database: {str(e)}")
        return False

def test_connection():
    """Test the database connection"""
    print("\nTesting database connection...")
    
    try:
        with stardog.Connection(
            config.STARDOG_DB_NAME,
            endpoint=config.STARDOG_ENDPOINT,
            username=config.STARDOG_USERNAME,
            password=config.STARDOG_PASSWORD
        ) as conn:
            # Run a simple test query
            result = conn.select('SELECT ?s WHERE { ?s a ?type } LIMIT 1')
            print("Connection test successful!")
            print(f"Database contains data: {len(result['results']['bindings']) > 0}")
            return True
        
    except Exception as e:
        print(f"Connection test failed: {str(e)}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("StarDog Database Setup for Dell Assets Knowledge Graph")
    print("=" * 60)
    print()
    
    if setup_database():
        if test_connection():
            print("\n[OK] Setup completed successfully!")
            print("\nNext steps:")
            print("1. Run 'python scripts/load_data.py' to load sample data")
            print("2. Run 'python scripts/query_examples.py' to test queries")
            sys.exit(0)
        else:
            print("\n[OK] Database created but connection test failed")
            sys.exit(1)
    else:
        print("\n[ERROR] Database setup failed")
        sys.exit(1)
