"""
Generate Designer-friendly queries for graph visualization
"""

import stardog
import sys
import os

# Add parent directory to path to import config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def get_designer_queries():
    """Return queries optimized for Designer visualization"""
    
    queries = {
        "Complete Graph": """
PREFIX dell: <http://example.org/dell-assets#>

CONSTRUCT {
  ?s ?p ?o .
}
WHERE {
  ?s ?p ?o .
  FILTER(!isBlank(?s) && !isBlank(?o))
}
LIMIT 200
""",
        "Server-Centric View": """
PREFIX dell: <http://example.org/dell-assets#>

CONSTRUCT {
  ?server a dell:DellServer ;
          dell:serverId ?serverId ;
          dell:serverModel ?serverModel ;
          dell:runsOn ?app ;
          dell:connectedTo ?network .
  ?app a dell:DellApplication ;
        dell:applicationName ?appName .
  ?network a dell:DellNetwork ;
           dell:networkName ?networkName .
}
WHERE {
  ?server a dell:DellServer ;
          dell:serverId ?serverId ;
          dell:serverModel ?serverModel .
  OPTIONAL {
    ?app dell:runsOn ?server ;
          dell:applicationName ?appName .
  }
  OPTIONAL {
    ?server dell:connectedTo ?network .
    ?network dell:networkName ?networkName .
  }
}
""",
        "Application-Database View": """
PREFIX dell: <http://example.org/dell-assets#>

CONSTRUCT {
  ?app a dell:DellApplication ;
       dell:applicationName ?appName ;
       dell:runsOn ?server ;
       dell:uses ?db .
  ?server a dell:DellServer ;
          dell:serverId ?serverId .
  ?db a dell:DellDatabase ;
       dell:databaseName ?dbName ;
       dell:databaseType ?dbType .
}
WHERE {
  ?app a dell:DellApplication ;
       dell:applicationName ?appName .
  OPTIONAL {
    ?app dell:runsOn ?server .
    ?server dell:serverId ?serverId .
  }
  OPTIONAL {
    ?app dell:uses ?db .
    ?db dell:databaseName ?dbName ;
         dell:databaseType ?dbType .
  }
}
"""
    }
    
    return queries

def print_queries():
    """Print the queries for use in Designer"""
    queries = get_designer_queries()
    
    print("=" * 60)
    print("QUERIES FOR STARDOG DESIGNER")
    print("=" * 60)
    
    for name, query in queries.items():
        print(f"\n{name}:")
        print("-" * 60)
        print(query)
        print()

if __name__ == "__main__":
    print_queries()