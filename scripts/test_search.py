import stardog
import sys
import os

# Add parent directory to path to import config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def test_data():
    """Test what data exists in the database"""
    with stardog.Connection(
        config.STARDOG_DB_NAME,
        endpoint=config.STARDOG_ENDPOINT,
        username=config.STARDOG_USERNAME,
        password=config.STARDOG_PASSWORD
    ) as conn:
        # Check for PowerEdge servers
        query = """
        PREFIX dell: <http://example.org/dell-assets#>
        
        SELECT ?server ?serverId ?serverModel
        WHERE {
            ?server a dell:DellServer ;
                    dell:serverId ?serverId ;
                    dell:serverModel ?serverModel .
            FILTER(CONTAINS(LCASE(STR(?serverModel)), "poweredge"))
        }
        """
        
        result = conn.select(query)
        print("PowerEdge servers found:")
        for binding in result['results']['bindings']:
            print(f"  {binding['serverId']['value']}: {binding['serverModel']['value']}")
        
        # Test text search
        print("\nTesting text search functionality:")
        text_search_query = """
        PREFIX dell: <http://example.org/dell-assets#>
        
        SELECT ?subject ?predicate ?literal
        WHERE {
            ?subject ?predicate ?literal .
            FILTER(CONTAINS(LCASE(STR(?literal)), "poweredge"))
        }
        LIMIT 10
        """
        
        result = conn.select(text_search_query)
        print(f"Text search results: {len(result['results']['bindings'])} matches")
        for binding in result['results']['bindings']:
            print(f"  {binding['subject']['value']} - {binding['predicate']['value']} - {binding['literal']['value']}")

if __name__ == "__main__":
    test_data()