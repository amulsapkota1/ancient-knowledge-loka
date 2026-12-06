import networkx as nx

def neighborhood(profile,key,depth):
    graph=nx.Graph()
    graph.add_nodes_from(profile['entities'])
    graph.add_edges_from((c['subject'],c['object']) for c in profile['claims'])
    distances=nx.single_source_shortest_path_length(graph,key,cutoff=depth)
    return dict(nodes={k:dict(**profile['entities'][k],distance=d) for k,d in distances.items()},
                edges=[c for c in profile['claims'] if c['subject'] in distances and c['object'] in distances])
