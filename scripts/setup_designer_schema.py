"""
Setup Schema for Stardog Designer
This script ensures the ontology is properly configured for Designer visualization
"""

import stardog
import sys
import os

# Add parent directory to path to import config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def reload_ontology_for_designer():
    """Reload ontology in a way that Designer can recognize"""
    
    with stardog.Connection(
        config.STARDOG_DB_NAME,
        endpoint=config.STARDOG_ENDPOINT,
        username=config.STARDOG_USERNAME,
        password=config.STARDOG_PASSWORD
    ) as conn:
        
        print("Reloading ontology for Designer...")
        
        # Clear existing ontology data
        clear_ontology = """
        PREFIX dell: <http://example.org/dell-assets#>
        
        DELETE {
            ?s ?p ?o .
        }
        WHERE {
            ?s a owl:Class .
            ?s ?p ?o .
        }
        """
        
        conn.update(clear_ontology)
        print("Cleared existing ontology data")
        
        # Reload the ontology file
        ontology_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), config.ONTOLOGY_FILE)
        
        conn.begin()
        conn.add(stardog.content.File(ontology_path))
        conn.commit()
        
        print("Reloaded ontology from file")

def add_designer_metadata():
    """Add specific metadata that Designer needs"""
    
    with stardog.Connection(
        config.STARDOG_DB_NAME,
        endpoint=config.STARDOG_ENDPOINT,
        username=config.STARDOG_USERNAME,
        password=config.STARDOG_PASSWORD
    ) as conn:
        
        print("Adding Designer-specific metadata...")
        
        # Add designer-specific annotations
        designer_metadata = """
        PREFIX dell: <http://example.org/dell-assets#>
        PREFIX owl: <http://www.w3.org/2002/07/owl#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
        
        INSERT DATA {
            # Class annotations for Designer
            dell:DellServer a owl:Class ;
                rdfs:label "Dell Server" ;
                rdfs:comment "Physical Dell server hardware" ;
                skos:prefLabel "Server" .
                
            dell:DellApplication a owl:Class ;
                rdfs:label "Dell Application" ;
                rdfs:comment "Software application" ;
                skos:prefLabel "Application" .
                
            dell:DellDatabase a owl:Class ;
                rdfs:label "Dell Database" ;
                rdfs:comment "Database system" ;
                skos:prefLabel "Database" .
                
            dell:DellNetwork a owl:Class ;
                rdfs:label "Dell Network" ;
                rdfs:comment "Network infrastructure" ;
                skos:prefLabel "Network" .
                
            dell:Owner a owl:Class ;
                rdfs:label "Owner" ;
                rdfs:comment "Asset owner" ;
                skos:prefLabel "Owner" .
                
            # Property annotations for Designer
            dell:runsOn a owl:ObjectProperty ;
                rdfs:label "runs on" ;
                rdfs:comment "Application runs on server" ;
                skos:prefLabel "runs on" .
                
            dell:hostedOn a owl:ObjectProperty ;
                rdfs:label "hosted on" ;
                rdfs:comment "Database hosted on server" ;
                skos:prefLabel "hosted on" .
                
            dell:connectedTo a owl:ObjectProperty ;
                rdfs:label "connected to" ;
                rdfs:comment "Server connected to network" ;
                skos:prefLabel "connected to" .
                
            dell:uses a owl:ObjectProperty ;
                rdfs:label "uses" ;
                rdfs:comment "Application uses database" ;
                skos:prefLabel "uses" .
                
            dell:owns a owl:ObjectProperty ;
                rdfs:label "owns" ;
                rdfs:comment "Owner owns asset" ;
                skos:prefLabel "owns" .
        }
        """
        
        conn.update(designer_metadata)
        print("Added Designer metadata")

def verify_schema_for_designer():
    """Verify that the schema is properly set up for Designer"""
    
    with stardog.Connection(
        config.STARDOG_DB_NAME,
        endpoint=config.STARDOG_ENDPOINT,
        username=config.STARDOG_USERNAME,
        password=config.STARDOG_PASSWORD
    ) as conn:
        
        print("Verifying schema for Designer...")
        
        # Check if classes are recognized
        class_check = """
        PREFIX dell: <http://example.org/dell-assets#>
        PREFIX owl: <http://www.w3.org/2002/07/owl#>
        
        SELECT ?class ?label
        WHERE {
            ?class a owl:Class .
            FILTER(STRSTARTS(STR(?class), "http://example.org/dell-assets#"))
            OPTIONAL { ?class rdfs:label ?label }
        }
        """
        
        result = conn.select(class_check)
        print(f"Found {len(result['results']['bindings'])} classes:")
        for binding in result['results']['bindings']:
            class_uri = binding['class']['value']
            label = binding.get('label', {}).get('value', 'No label')
            class_name = class_uri.split('#')[-1]
            print(f"  - {class_name}: {label}")
        
        # Check if properties are recognized
        property_check = """
        PREFIX dell: <http://example.org/dell-assets#>
        PREFIX owl: <http://www.w3.org/2002/07/owl#>
        
        SELECT ?property ?label ?domain ?range
        WHERE {
            {
                ?property a owl:ObjectProperty .
            } UNION {
                ?property a owl:DatatypeProperty .
            }
            FILTER(STRSTARTS(STR(?property), "http://example.org/dell-assets#"))
            OPTIONAL { ?property rdfs:label ?label }
            OPTIONAL { ?property rdfs:domain ?domain }
            OPTIONAL { ?property rdfs:range ?range }
        }
        """
        
        result = conn.select(property_check)
        print(f"\nFound {len(result['results']['bindings'])} properties:")
        for binding in result['results']['bindings']:
            prop_uri = binding['property']['value']
            label = binding.get('label', {}).get('value', 'No label')
            prop_name = prop_uri.split('#')[-1]
            domain = binding.get('domain', {}).get('value', 'No domain')
            range_val = binding.get('range', {}).get('value', 'No range')
            print(f"  - {prop_name}: {label} (domain: {domain.split('#')[-1] if '#' in domain else domain}, range: {range_val.split('#')[-1] if '#' in range_val else range_val})")

def main():
    """Main setup function"""
    print("=" * 60)
    print("Stardog Designer Schema Setup")
    print("=" * 60)
    
    try:
        reload_ontology_for_designer()
        add_designer_metadata()
        verify_schema_for_designer()
        
        print("\n" + "=" * 60)
        print("Designer schema setup complete!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Open Stardog Designer")
        print("2. Select your database: dell_assets_kg")
        print("3. You should now see the class hierarchy and relationships")
        print("4. Click on classes to see their properties and relationships")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()