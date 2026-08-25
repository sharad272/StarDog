"""
Setup Script for Stardog Designer/Studio
This script helps configure the database for better visualization in Stardog Designer
"""

import stardog
import sys
import os

# Add parent directory to path to import config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def setup_labels_and_display():
    """Add rdfs:labels and improve display properties for Designer"""
    
    with stardog.Connection(
        config.STARDOG_DB_NAME,
        endpoint=config.STARDOG_ENDPOINT,
        username=config.STARDOG_USERNAME,
        password=config.STARDOG_PASSWORD
    ) as conn:
        
        print("Adding labels and display properties for Designer...")
        
        # Add labels for entities
        label_updates = """
        PREFIX dell: <http://example.org/dell-assets#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        
        INSERT {
            ?entity rdfs:label ?label .
        }
        WHERE {
            {
                ?entity a dell:DellServer ;
                        dell:serverId ?serverId .
                BIND(CONCAT("Server ", ?serverId) AS ?label)
            } UNION {
                ?entity a dell:DellApplication ;
                        dell:applicationName ?appName .
                BIND(?appName AS ?label)
            } UNION {
                ?entity a dell:DellDatabase ;
                        dell:databaseName ?dbName .
                BIND(?dbName AS ?label)
            } UNION {
                ?entity a dell:DellNetwork ;
                        dell:networkName ?netName .
                BIND(?netName AS ?label)
            } UNION {
                ?entity a dell:Owner ;
                        dell:ownerName ?ownerName .
                BIND(?ownerName AS ?label)
            }
        }
        """
        
        conn.update(label_updates)
        print("[OK] Added rdfs:labels for all entities")
        
        # Add comments/descriptions for better Designer experience
        comment_updates = """
        PREFIX dell: <http://example.org/dell-assets#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        
        INSERT DATA {
            dell:DellServer rdfs:comment "A Dell physical server machine" .
            dell:DellApplication rdfs:comment "Software application running on Dell infrastructure" .
            dell:DellDatabase rdfs:comment "Database hosted on Dell servers" .
            dell:DellNetwork rdfs:comment "Network infrastructure connecting Dell assets" .
            dell:Owner rdfs:comment "Person or department responsible for Dell assets" .
            
            dell:serverId rdfs:comment "Unique identifier for the server" .
            dell:serverModel rdfs:comment "Dell server model name" .
            dell:applicationName rdfs:comment "Name of the application" .
            dell:databaseName rdfs:comment "Name of the database" .
            dell:networkName rdfs:comment "Name of the network" .
            dell:ownerName rdfs:comment "Name of the asset owner" .
            
            dell:runsOn rdfs:comment "Application runs on this server" .
            dell:hostedOn rdfs:comment "Database is hosted on this server" .
            dell:connectedTo rdfs:comment "Server is connected to this network" .
            dell:owns rdfs:comment "Owner owns this asset" .
            dell:uses rdfs:comment "Application uses this database" .
        }
        """
        
        conn.update(comment_updates)
        print("[OK] Added rdfs:comments for classes and properties")
        
        print("\nDesigner setup complete!")
        print("Now you can:")
        print("1. Open Stardog Studio")
        print("2. Go to the Designer tab")
        print("3. You'll see labeled entities with descriptions")

def create_shape_schema():
    """Create SHACL shapes for better Designer validation"""
    
    with stardog.Connection(
        config.STARDOG_DB_NAME,
        endpoint=config.STARDOG_ENDPOINT,
        username=config.STARDOG_USERNAME,
        password=config.STARDOG_PASSWORD
    ) as conn:
        
        print("\nCreating SHACL shapes for Designer...")
        
        shacl_shapes = """
        PREFIX dell: <http://example.org/dell-assets#>
        PREFIX sh: <http://www.w3.org/ns/shacl#>
        PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
        
        INSERT DATA {
            dell:DellServerShape a sh:NodeShape ;
                sh:targetClass dell:DellServer ;
                sh:property [
                    sh:path dell:serverId ;
                    sh:datatype xsd:string ;
                    sh:minCount 1 ;
                    sh:name "Server ID" ;
                ] ;
                sh:property [
                    sh:path dell:serverModel ;
                    sh:datatype xsd:string ;
                    sh:minCount 1 ;
                    sh:name "Server Model" ;
                ] .
                
            dell:DellApplicationShape a sh:NodeShape ;
                sh:targetClass dell:DellApplication ;
                sh:property [
                    sh:path dell:applicationName ;
                    sh:datatype xsd:string ;
                    sh:minCount 1 ;
                    sh:name "Application Name" ;
                ] .
                
            dell:DellDatabaseShape a sh:NodeShape ;
                sh:targetClass dell:DellDatabase ;
                sh:property [
                    sh:path dell:databaseName ;
                    sh:datatype xsd:string ;
                    sh:minCount 1 ;
                    sh:name "Database Name" ;
                ] ;
                sh:property [
                    sh:path dell:databaseType ;
                    sh:datatype xsd:string ;
                    sh:minCount 1 ;
                    sh:name "Database Type" ;
                ] .
        }
        """
        
        conn.update(shacl_shapes)
        print("[OK] Created SHACL shapes for data validation")

def main():
    """Main setup function"""
    print("=" * 60)
    print("Stardog Designer Setup")
    print("=" * 60)
    
    try:
        setup_labels_and_display()
        create_shape_schema()
        
        print("\n" + "=" * 60)
        print("Setup complete! Your data is now ready for Designer.")
        print("=" * 60)
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()