"""
Query Execution Script for Dell Assets Knowledge Graph
This script demonstrates executing SPARQL queries for the business use cases
"""

import stardog
import sys
import os

# Add parent directory to path to import config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def execute_query(conn, query_name, query):
    """Execute a SPARQL query and display results"""
    print(f"\n{'=' * 60}")
    print(f"Query: {query_name}")
    print(f"{'=' * 60}")
    print(f"\nSPARQL Query:\n{query}\n")
    
    try:
        result = conn.select(query)
        bindings = result['results']['bindings']
        
        if not bindings:
            print("No results found.")
            return
        
        # Display results in a table format
        if bindings:
            # Get column headers
            headers = list(bindings[0].keys())
            
            # Calculate column widths
            col_widths = {}
            for header in headers:
                col_widths[header] = max(len(header), 
                                        max(len(str(binding[header]['value'])) 
                                            for binding in bindings))
            
            # Print header
            header_line = " | ".join(header.ljust(col_widths[header]) for header in headers)
            print(header_line)
            print("-" * len(header_line))
            
            # Print rows
            for binding in bindings:
                row = " | ".join(str(binding[header]['value']).ljust(col_widths[header]) 
                               for header in headers)
                print(row)
            
            print(f"\nTotal results: {len(bindings)}")
        
    except Exception as e:
        print(f"Error executing query: {str(e)}")

def get_applications_on_server(conn, server_id):
    """Use Case 1: Which applications are running on a Dell server?"""
    query = f"""
    PREFIX dell: <http://example.org/dell-assets#>
    
    SELECT ?application ?applicationName ?server ?serverId ?serverModel
    WHERE {{
        ?application a dell:DellApplication ;
                    dell:applicationName ?applicationName ;
                    dell:runsOn ?server .
        
        ?server a dell:DellServer ;
                dell:serverId ?serverId ;
                dell:serverModel ?serverModel .
        
        FILTER(?server = dell:{server_id})
    }}
    ORDER BY ?applicationName
    """
    execute_query(conn, f"Applications on Server {server_id}", query)

def get_asset_owner(conn, asset_id):
    """Use Case 2: Who owns a specific Dell asset?"""
    query = f"""
    PREFIX dell: <http://example.org/dell-assets#>
    
    SELECT ?owner ?ownerName ?department ?asset ?assetName
    WHERE {{
        ?owner a dell:Owner ;
               dell:ownerName ?ownerName ;
               dell:ownerDepartment ?department ;
               dell:owns ?asset .
        
        ?asset dell:applicationName ?assetName .
        
        FILTER(?asset = dell:{asset_id})
    }}
    """
    execute_query(conn, f"Owner of Asset {asset_id}", query)

def get_databases_on_servers(conn):
    """Use Case 3: Which databases are hosted on Dell servers?"""
    query = """
    PREFIX dell: <http://example.org/dell-assets#>
    
    SELECT ?database ?databaseName ?databaseType ?server ?serverId ?serverModel
    WHERE {
        ?database a dell:DellDatabase ;
                  dell:databaseName ?databaseName ;
                  dell:databaseType ?databaseType ;
                  dell:hostedOn ?server .
        ?server a dell:DellServer ;
                dell:serverId ?serverId ;
                dell:serverModel ?serverModel .
    }
    ORDER BY ?serverId ?databaseName
    """
    execute_query(conn, "Databases Hosted on Dell Servers", query)

def get_impact_analysis(conn, server_id):
    """Use Case 4: What applications are impacted if a Dell server fails?"""
    query = f"""
    PREFIX dell: <http://example.org/dell-assets#>
    
    SELECT ?application ?applicationName ?server ?serverId ?impactedDatabase ?databaseName
    WHERE {{
        ?application a dell:DellApplication ;
                    dell:applicationName ?applicationName ;
                    dell:runsOn ?server .
        
        ?server a dell:DellServer ;
                dell:serverId ?serverId .
        
        FILTER(?server = dell:{server_id})
        
        OPTIONAL {{
            ?application dell:uses ?impactedDatabase .
            ?impactedDatabase dell:databaseName ?databaseName .
        }}
    }}
    ORDER BY ?applicationName
    """
    execute_query(conn, f"Impact Analysis for Server {server_id} Failure", query)

def get_assets_on_network(conn, network_id):
    """Use Case 5: Which Dell assets are connected to a specific network?"""
    query = f"""
    PREFIX dell: <http://example.org/dell-assets#>
    
    SELECT ?server ?serverId ?serverModel ?network ?networkName ?subnet ?application ?appName
    WHERE {{
        ?server a dell:DellServer ;
                dell:serverId ?serverId ;
                dell:serverModel ?serverModel ;
                dell:connectedTo ?network .
        
        ?network a dell:DellNetwork ;
                 dell:networkName ?networkName ;
                 dell:networkSubnet ?subnet .
        
        FILTER(?network = dell:{network_id})
        
        OPTIONAL {{
            ?application dell:runsOn ?server .
            ?application dell:applicationName ?appName .
        }}
    }}
    ORDER BY ?serverId
    """
    execute_query(conn, f"Assets Connected to Network {network_id}", query)

def get_asset_inventory(conn):
    """Additional: Complete asset inventory"""
    query = """
    PREFIX dell: <http://example.org/dell-assets#>
    
    SELECT ?assetType ?assetId ?name ?status
    WHERE {
        {
            ?asset a dell:DellServer .
            BIND("Server" AS ?assetType)
            ?asset dell:serverId ?assetId .
            OPTIONAL { ?asset dell:serverModel ?name }
        } UNION {
            ?asset a dell:DellApplication .
            BIND("Application" AS ?assetType)
            ?asset dell:applicationName ?name .
            BIND(?name AS ?assetId)
        } UNION {
            ?asset a dell:DellDatabase .
            BIND("Database" AS ?assetType)
            ?asset dell:databaseName ?name .
            BIND(?name AS ?assetId)
        } UNION {
            ?asset a dell:DellNetwork .
            BIND("Network" AS ?assetType)
            ?asset dell:networkName ?name .
            BIND(?name AS ?assetId)
        }
        OPTIONAL { ?asset dell:status ?status }
    }
    ORDER BY ?assetType ?assetId
    """
    execute_query(conn, "Complete Asset Inventory", query)

def main():
    """Main function to run all query examples"""
    
    print("=" * 60)
    print("Dell Assets Knowledge Graph - Query Examples")
    print("=" * 60)
    
    try:
        # Connect to StarDog
        print("Connecting to StarDog database...")
        with stardog.Connection(
            config.STARDOG_DB_NAME,
            endpoint=config.STARDOG_ENDPOINT,
            username=config.STARDOG_USERNAME,
            password=config.STARDOG_PASSWORD
        ) as conn:
            print(f"Connected to database '{config.STARDOG_DB_NAME}'")
            
            # Run all business use case queries
            print("\n" + "=" * 60)
            print("BUSINESS USE CASE QUERIES")
            print("=" * 60)
            
            # Use Case 1: Applications on a specific server
            get_applications_on_server(conn, "server001")
            
            # Use Case 2: Owner of a specific asset
            get_asset_owner(conn, "app001")
            
            # Use Case 3: Databases on Dell servers
            get_databases_on_servers(conn)
            
            # Use Case 4: Impact analysis for server failure
            get_impact_analysis(conn, "server001")
            
            # Use Case 5: Assets on a specific network
            get_assets_on_network(conn, "network001")
            
            # Additional queries
            print("\n" + "=" * 60)
            print("ADDITIONAL QUERIES")
            print("=" * 60)
            
            get_asset_inventory(conn)
            
            print("\n" + "=" * 60)
            print("All queries executed successfully!")
            print("=" * 60)
        
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
