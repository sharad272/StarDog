"""
Export Data to CSV Format for Stardog Designer
This script exports your knowledge graph data in the CSV format required by Designer
"""

import stardog
import sys
import os
import csv

# Add parent directory to path to import config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def export_nodes_csv():
    """Export nodes (entities) to CSV format for Designer"""
    
    with stardog.Connection(
        config.STARDOG_DB_NAME,
        endpoint=config.STARDOG_ENDPOINT,
        username=config.STARDOG_USERNAME,
        password=config.STARDOG_PASSWORD
    ) as conn:
        
        print("Exporting nodes to CSV...")
        
        # Query to get all entities with their types and properties
        nodes_query = """
        PREFIX dell: <http://example.org/dell-assets#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        
        SELECT ?entity ?entityType ?entityId ?name ?status
        WHERE {
            {
                ?entity a dell:DellServer .
                BIND("Server" AS ?entityType)
                ?entity dell:serverId ?entityId .
                OPTIONAL { ?entity dell:serverModel ?name }
                OPTIONAL { ?entity dell:status ?status }
            } UNION {
                ?entity a dell:DellApplication .
                BIND("Application" AS ?entityType)
                ?entity dell:applicationName ?name .
                BIND(?name AS ?entityId)
                OPTIONAL { ?entity dell:status ?status }
            } UNION {
                ?entity a dell:DellDatabase .
                BIND("Database" AS ?entityType)
                ?entity dell:databaseName ?name .
                BIND(?name AS ?entityId)
                OPTIONAL { ?entity dell:status ?status }
            } UNION {
                ?entity a dell:DellNetwork .
                BIND("Network" AS ?entityType)
                ?entity dell:networkName ?name .
                BIND(?name AS ?entityId)
                OPTIONAL { ?entity dell:status ?status }
            } UNION {
                ?entity a dell:Owner .
                BIND("Owner" AS ?entityType)
                ?entity dell:ownerName ?name .
                BIND(?name AS ?entityId)
            }
        }
        """
        
        result = conn.select(nodes_query)
        
        # Write to CSV
        csv_file = 'designer_nodes.csv'
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # Header
            writer.writerow(['id', 'type', 'label', 'status'])
            
            for binding in result['results']['bindings']:
                entity_id = binding.get('entityId', {}).get('value', binding['entity']['value'].split('#')[-1])
                entity_type = binding['entityType']['value']
                name = binding.get('name', {}).get('value', entity_id)
                status = binding.get('status', {}).get('value', 'active')
                
                writer.writerow([entity_id, entity_type, name, status])
        
        print(f"Nodes exported to {csv_file}")
        return csv_file

def export_edges_csv():
    """Export edges (relationships) to CSV format for Designer"""
    
    with stardog.Connection(
        config.STARDOG_DB_NAME,
        endpoint=config.STARDOG_ENDPOINT,
        username=config.STARDOG_USERNAME,
        password=config.STARDOG_PASSWORD
    ) as conn:
        
        print("Exporting edges to CSV...")
        
        # Query to get all relationships
        edges_query = """
        PREFIX dell: <http://example.org/dell-assets#>
        
        SELECT ?source ?sourceId ?target ?targetId ?relationship
        WHERE {
            {
                # Application runs on Server
                ?app a dell:DellApplication ;
                     dell:applicationName ?appName ;
                     dell:runsOn ?server .
                ?server a dell:DellServer ;
                        dell:serverId ?serverId .
                BIND("runs_on" AS ?relationship)
                BIND(?appName AS ?sourceId)
                BIND(?serverId AS ?targetId)
                BIND(?app AS ?source)
                BIND(?server AS ?target)
            } UNION {
                # Database hosted on Server
                ?db a dell:DellDatabase ;
                    dell:databaseName ?dbName ;
                    dell:hostedOn ?server .
                ?server a dell:DellServer ;
                        dell:serverId ?serverId .
                BIND("hosted_on" AS ?relationship)
                BIND(?dbName AS ?sourceId)
                BIND(?serverId AS ?targetId)
                BIND(?db AS ?source)
                BIND(?server AS ?target)
            } UNION {
                # Server connected to Network
                ?server a dell:DellServer ;
                        dell:serverId ?serverId ;
                        dell:connectedTo ?network .
                ?network a dell:DellNetwork ;
                         dell:networkName ?networkName .
                BIND("connected_to" AS ?relationship)
                BIND(?serverId AS ?sourceId)
                BIND(?networkName AS ?targetId)
                BIND(?server AS ?source)
                BIND(?network AS ?target)
            } UNION {
                # Application uses Database
                ?app a dell:DellApplication ;
                     dell:applicationName ?appName ;
                     dell:uses ?db .
                ?db a dell:DellDatabase ;
                    dell:databaseName ?dbName .
                BIND("uses" AS ?relationship)
                BIND(?appName AS ?sourceId)
                BIND(?dbName AS ?targetId)
                BIND(?app AS ?source)
                BIND(?db AS ?target)
            } UNION {
                # Owner owns Application
                ?owner a dell:Owner ;
                       dell:ownerName ?ownerName ;
                       dell:owns ?app .
                ?app a dell:DellApplication ;
                     dell:applicationName ?appName .
                BIND("owns" AS ?relationship)
                BIND(?ownerName AS ?sourceId)
                BIND(?appName AS ?targetId)
                BIND(?owner AS ?source)
                BIND(?app AS ?target)
            }
        }
        """
        
        result = conn.select(edges_query)
        
        # Write to CSV
        csv_file = 'designer_edges.csv'
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # Header
            writer.writerow(['source', 'target', 'relationship', 'source_id', 'target_id'])
            
            for binding in result['results']['bindings']:
                source = binding['sourceId']['value']
                target = binding['targetId']['value']
                relationship = binding['relationship']['value']
                
                writer.writerow([source, target, relationship, source, target])
        
        print(f"Edges exported to {csv_file}")
        return csv_file

def export_schema_csv():
    """Export schema information to CSV format for Designer"""
    
    with stardog.Connection(
        config.STARDOG_DB_NAME,
        endpoint=config.STARDOG_ENDPOINT,
        username=config.STARDOG_USERNAME,
        password=config.STARDOG_PASSWORD
    ) as conn:
        
        print("Exporting schema to CSV...")
        
        # Query to get class and property definitions
        schema_query = """
        PREFIX dell: <http://example.org/dell-assets#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        PREFIX owl: <http://www.w3.org/2002/07/owl#>
        
        SELECT ?class ?classLabel ?property ?propertyLabel ?propertyType ?domain ?range
        WHERE {
            {
                ?class a owl:Class .
                FILTER(STRSTARTS(STR(?class), "http://example.org/dell-assets#"))
                OPTIONAL { ?class rdfs:label ?classLabel }
                BIND("class" AS ?propertyType)
                BIND("" AS ?property)
                BIND("" AS ?propertyLabel)
                BIND("" AS ?domain)
                BIND("" AS ?range)
            } UNION {
                ?property a ?propertyType .
                FILTER(?propertyType IN (owl:ObjectProperty, owl:DatatypeProperty))
                FILTER(STRSTARTS(STR(?property), "http://example.org/dell-assets#"))
                OPTIONAL { ?property rdfs:label ?propertyLabel }
                OPTIONAL { ?property rdfs:domain ?domain }
                OPTIONAL { ?property rdfs:range ?range }
                BIND("" AS ?class)
                BIND("" AS ?classLabel)
            }
        }
        """
        
        result = conn.select(schema_query)
        
        # Write to CSV
        csv_file = 'designer_schema.csv'
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # Header
            writer.writerow(['class', 'class_label', 'property', 'property_label', 'property_type', 'domain', 'range'])
            
            for binding in result['results']['bindings']:
                class_uri = binding.get('class', {}).get('value', '')
                class_label = binding.get('classLabel', {}).get('value', class_uri.split('#')[-1] if class_uri else '')
                property_uri = binding.get('property', {}).get('value', '')
                property_label = binding.get('propertyLabel', {}).get('value', property_uri.split('#')[-1] if property_uri else '')
                property_type = binding.get('propertyType', {}).get('value', '')
                domain = binding.get('domain', {}).get('value', '').split('#')[-1] if binding.get('domain', {}).get('value') else ''
                range_val = binding.get('range', {}).get('value', '').split('#')[-1] if binding.get('range', {}).get('value') else ''
                
                writer.writerow([class_uri, class_label, property_uri, property_label, property_type, domain, range_val])
        
        print(f"Schema exported to {csv_file}")
        return csv_file

def main():
    """Main export function"""
    print("=" * 60)
    print("Exporting Data to CSV for Stardog Designer")
    print("=" * 60)
    
    try:
        nodes_file = export_nodes_csv()
        edges_file = export_edges_csv()
        schema_file = export_schema_csv()
        
        print("\n" + "=" * 60)
        print("Export complete!")
        print("=" * 60)
        print("\nGenerated CSV files:")
        print(f"1. {nodes_file} - Node/Entity data")
        print(f"2. {edges_file} - Edge/Relationship data")
        print(f"3. {schema_file} - Schema/Model definition")
        
        print("\nNext steps:")
        print("1. Open Stardog Designer")
        print("2. Look for 'Import CSV' or 'Load Data' option")
        print("3. Import the CSV files in this order:")
        print("   - First: designer_schema.csv (for model structure)")
        print("   - Second: designer_nodes.csv (for entities)")
        print("   - Third: designer_edges.csv (for relationships)")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()