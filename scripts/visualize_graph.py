"""
Graph Visualization Script for Dell Assets Knowledge Graph
This script creates visual representations of the knowledge graph data
"""

import stardog
import sys
import os
import networkx as nx
import matplotlib.pyplot as plt
from pyvis.network import Network

# Add parent directory to path to import config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def get_graph_data(conn):
    """Extract graph data from Stardog database"""
    
    # Get all triples
    query = """
    PREFIX dell: <http://example.org/dell-assets#>
    
    SELECT ?subject ?predicate ?object
    WHERE {
        ?subject ?predicate ?object .
        FILTER(!isBlank(?subject) && !isBlank(?object))
    }
    LIMIT 500
    """
    
    result = conn.select(query)
    return result['results']['bindings']

def create_networkx_graph(triples):
    """Create NetworkX graph from SPARQL results"""
    G = nx.DiGraph()
    
    for triple in triples:
        subject = triple['subject']['value']
        predicate = triple['predicate']['value']
        obj = triple['object']['value']
        
        # Simplify URIs for display
        subject_label = subject.split('#')[-1] if '#' in subject else subject.split('/')[-1]
        object_label = obj.split('#')[-1] if '#' in obj else obj.split('/')[-1]
        predicate_label = predicate.split('#')[-1] if '#' in predicate else predicate.split('/')[-1]
        
        G.add_edge(subject_label, object_label, label=predicate_label)
    
    return G

def visualize_matplotlib(G, output_file='graph_visualization.png'):
    """Create static visualization using matplotlib"""
    plt.figure(figsize=(15, 12))
    
    # Use spring layout for better visualization
    pos = nx.spring_layout(G, k=2, iterations=50)
    
    # Draw nodes
    nx.draw_networkx_nodes(G, pos, node_size=500, node_color='lightblue', 
                           edgecolors='darkblue', linewidths=2)
    
    # Draw edges
    nx.draw_networkx_edges(G, pos, width=1.5, alpha=0.6, 
                          edge_color='gray', arrows=True, arrowsize=20)
    
    # Draw labels
    nx.draw_networkx_labels(G, pos, font_size=8, font_weight='bold')
    
    # Draw edge labels (predicates)
    edge_labels = nx.get_edge_attributes(G, 'label')
    nx.draw_networkx_edge_labels(G, pos, edge_labels, font_size=6)
    
    plt.title("Dell Assets Knowledge Graph", fontsize=16, fontweight='bold')
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Static graph saved to: {output_file}")
    plt.close()

def create_interactive_graph(G, output_file='interactive_graph.html'):
    """Create interactive visualization using pyvis"""
    net = Network(height="800px", width="100%", bgcolor="#222222", 
                  font_color="white", directed=True)
    
    # Add nodes with styling
    for node in G.nodes():
        net.add_node(node, label=node, color="#97c2fc", size=20)
    
    # Add edges with labels
    for edge in G.edges(data=True):
        source, target, data = edge
        net.add_edge(source, target, title=data.get('label', ''), 
                     color='gray', width=1)
    
    # Set physics options for better layout
    net.set_options("""
    {
      "physics": {
        "enabled": true,
        "barnesHut": {
          "gravitationalConstant": -2000,
          "centralGravity": 0.3,
          "springLength": 95,
          "springConstant": 0.04
        }
      }
    }
    """)
    
    net.save_graph(output_file)
    print(f"Interactive graph saved to: {output_file}")
    print(f"Open {output_file} in your browser to explore the graph interactively")

def visualize_by_entity_type(conn):
    """Create separate visualizations for each entity type"""
    
    entity_types = {
        'DellServer': 'Server',
        'DellApplication': 'Application', 
        'DellDatabase': 'Database',
        'DellNetwork': 'Network',
        'Owner': 'Owner'
    }
    
    for entity_type, label in entity_types.items():
        query = f"""
        PREFIX dell: <http://example.org/dell-assets#>
        
        SELECT ?subject ?predicate ?object
        WHERE {{
            ?subject a dell:{entity_type} .
            ?subject ?predicate ?object .
            FILTER(!isBlank(?subject) && !isBlank(?object))
        }}
        LIMIT 100
        """
        
        result = conn.select(query)
        triples = result['results']['bindings']
        
        if triples:
            G = create_networkx_graph(triples)
            output_file = f'graph_{label.lower()}.png'
            visualize_matplotlib(G, output_file)
            print(f"Created visualization for {label}: {output_file}")

def main():
    """Main function to create graph visualizations"""
    
    print("=" * 60)
    print("Dell Assets Knowledge Graph - Visualization")
    print("=" * 60)
    
    try:
        # Connect to Stardog
        print("Connecting to Stardog database...")
        with stardog.Connection(
            config.STARDOG_DB_NAME,
            endpoint=config.STARDOG_ENDPOINT,
            username=config.STARDOG_USERNAME,
            password=config.STARDOG_PASSWORD
        ) as conn:
            print(f"Connected to database '{config.STARDOG_DB_NAME}'")
            
            # Get graph data
            print("Extracting graph data...")
            triples = get_graph_data(conn)
            print(f"Found {len(triples)} triples")
            
            if not triples:
                print("No data found in the database!")
                return
            
            # Create NetworkX graph
            print("Creating graph structure...")
            G = create_networkx_graph(triples)
            print(f"Graph has {G.number_of_nodes()} nodes and {G.number_of_edges()} edges")
            
            # Create visualizations
            print("\nCreating visualizations...")
            
            # Static matplotlib visualization
            visualize_matplotlib(G, 'dell_assets_graph.png')
            
            # Interactive pyvis visualization
            create_interactive_graph(G, 'dell_assets_interactive.html')
            
            # Entity-specific visualizations
            print("\nCreating entity-specific visualizations...")
            visualize_by_entity_type(conn)
            
            print("\n" + "=" * 60)
            print("Visualization complete!")
            print("=" * 60)
            print("\nGenerated files:")
            print("1. dell_assets_graph.png - Static graph visualization")
            print("2. dell_assets_interactive.html - Interactive graph (open in browser)")
            print("3. graph_*.png - Entity-specific visualizations")
            
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()