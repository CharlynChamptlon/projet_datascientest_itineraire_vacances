import pandas as pd
import heapq



villes_df = pd.read_csv("../data/villes_BFC_1000.csv")
liaisons_df = pd.read_csv("../data/liaisons_villes_1000_BFC_15.csv")
poi_df = pd.read_csv("../data/POI_BFC_1000.csv")

def build_graph(liaisons_df):
    graph = {}
    for _, row in liaisons_df.iterrows():
        ville1, ville2, distance = row['ville1'], row['ville2'], row['distance']
        graph.setdefault(ville1, []).append((ville2, distance))
        graph.setdefault(ville2, []).append((ville1, distance))  # Graphe non orienté
    return graph

graph = build_graph(liaisons_df)

def dijkstra(graph, start, end):
    queue = [(0, start, [])]
    seen = set()
    while queue:
        (cost, node, path) = heapq.heappop(queue)
        if node in seen:
            continue
        path = path + [node]
        if node == end:
            return (cost, path)
        seen.add(node)
        for (neighbor, weight) in graph.get(node, []):
            if neighbor not in seen:
                heapq.heappush(queue, (cost + weight, neighbor, path))
    return (float("inf"), [])


while True:
    ville_depart_nom = input("Choisi une ville de départ: ")
    if ville_depart_nom in villes_df["nom"].values:
        break
    else:
        print("Entrée invalide. Veuillez entrer une ville connue")

while True:
    ville_arrivee_nom = input("Choisi une ville d'arrivée: ")
    if ville_arrivee_nom in villes_df["nom"].values:
        break
    else:
        print("Entrée invalide. Veuillez entrer une ville connue")

ville_depart = villes_df[villes_df["nom"] == ville_depart_nom]["id_ville"].values[0]
ville_arrivee = villes_df[villes_df["nom"] == ville_arrivee_nom]["id_ville"].values[0]

cout, chemin = dijkstra(graph, ville_depart, ville_arrivee)
print(f"Coût total : {cout}")
print(f"Chemin : {chemin}")


# Associer chaque ville à son ordre de passage
ordre_passage = {ville_id: idx for idx, ville_id in enumerate(chemin, start=1)}

# Filtrer les villes du chemin et ajouter la colonne "ordre"
itineraire_villes_df = villes_df[villes_df["id_ville"].isin(chemin)].copy()
itineraire_villes_df["ordre"] = itineraire_villes_df["id_ville"].map(ordre_passage)

# Réorganiser les colonnes et trier
itineraire_villes_df = itineraire_villes_df[["ordre", "id_ville", "nom", "latitude", "longitude"]]
itineraire_villes_df = itineraire_villes_df.sort_values("ordre")


# Enregistrer la nouvelle table
itineraire_villes_df.to_csv("itineraire_villes.csv", index=False, encoding="utf-8")

# Créer un DataFrame avec une seule ligne et une colonne "cout"
cout_df = pd.DataFrame([(cout,)], columns=["cout"])

# Enregistrer le DataFrame comme une table
cout_df.to_csv("cout_itineraire.csv", index=False, encoding="utf-8")

# Enregistrer un nouveau fichier de POI filtré sur les villes de l'itinéraire
filtered_df = poi_df[poi_df["ville_proche"].isin(chemin)]
filtered_df.to_csv("poi_itinerary.csv", index=False, encoding="utf-8")

