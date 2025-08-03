import pandas as pd
from math import radians, sin, cos, sqrt, atan2
import networkx as nx

def main():
    # Fonction pour calculer la distance entre deux points
    def haversine(lat1, lon1, lat2, lon2):
        R = 6371.0  # Rayon moyen de la Terre en km
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat / 2)**2 + cos(lat1) * cos(lat2) * sin(dlon / 2)**2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))
        return R * c


    fichier_csv = "/opt/airflow/dags/data/communes_BFC.csv"

    try:
        villes = pd.read_csv(fichier_csv)
        villes_plus_1000_hab = villes[villes['pop']>1000]
        villes_plus_1000_hab = villes_plus_1000_hab[["Nom","cp","pop","lat","long","alti"]]
        villes_plus_1000_hab.columns = ["nom","code_postal","population","latitude","longitude","altitude"]
        villes_plus_1000_hab["id_ville"] = range(1, len(villes_plus_1000_hab) + 1)
        resultats_ville1 = []
        resultats_ville2 = []
        resultats_distance = []
        distances = []
        for i, ville1 in enumerate(villes_plus_1000_hab['id_ville']):
            for j, ville2 in enumerate(villes_plus_1000_hab['id_ville']):
                if i < j:  # Évite les répétitions et la comparaison d'un site avec lui-même
                    distance = haversine(
                        villes_plus_1000_hab[villes_plus_1000_hab['id_ville'] == ville1]['latitude'].iloc[0], villes_plus_2000_hab[villes_plus_2000_hab['id_ville'] == ville1]['longitude'].iloc[0],
                        villes_plus_1000_hab[villes_plus_1000_hab['id_ville'] == ville2]['latitude'].iloc[0], villes_plus_2000_hab[villes_plus_2000_hab['id_ville'] == ville2]['longitude'].iloc[0]
                    )
                    if distance != 0 and distance <= 15:  # Distance différente de 0 et inférieure à 20km
                        resultats_ville1.append(int(ville1))
                        resultats_ville2.append(int(ville2))
                        resultats_distance.append(distance)

        resultats = {"ville1": resultats_ville1, "ville2": resultats_ville2, "distance": resultats_distance}
        liaisons = pd.DataFrame(data = resultats)


        # Construire un graphe avec networkx
        G = nx.Graph()
        for _, row in liaisons.iterrows():
            G.add_edge(row["ville1"], row["ville2"], weight=row["distance"])

        # Trouver les composantes connexes
        components = list(nx.connected_components(G))

        new_connections = []

        # Si plusieurs composantes, connecter les groupes
        if len(components) > 1:
            for i in range(len(components) - 1):
                group1 = components[i]
                group2 = components[i + 1]
                min_dist = float("inf")
                best_pair = None
                for city1 in group1:
                    for city2 in group2:
                        lat1, lon1 = villes_plus_1000_hab.loc[villes_plus_1000_hab["id_ville"] == city1, ["latitude", "longitude"]].values[0]
                        lat2, lon2 = villes_plus_1000_hab.loc[villes_plus_1000_hab["id_ville"] == city2, ["latitude", "longitude"]].values[0]
                        dist = haversine(lat1, lon1, lat2, lon2)
                        if dist < min_dist:
                            min_dist = dist
                            best_pair = (city1, city2)
                # Ajouter la connexion entre les groupes
                if best_pair:
                    G.add_edge(best_pair[0], best_pair[1], weight=min_dist)
                    new_connections.append({"ville1": best_pair[0], "ville2": best_pair[1], "distance": min_dist})

        df_new_connections = pd.DataFrame(new_connections)
        print(df_new_connections)
        liaisons = pd.concat([liaisons, df_new_connections], ignore_index=True)
        # Vérifiez que le graphe est maintenant connecté
        assert nx.is_connected(G), "Le graphe n'est toujours pas connecté !"

        liaisons["id_liaison"] = range(1, len(liaisons) + 1)
        liaisons["ville1"] = liaisons["ville1"].astype(int)
        liaisons["ville2"] = liaisons["ville2"].astype(int)
        print(liaisons)
        liaisons.to_csv("/opt/airflow/dags/data/liaisons_villes_1000_BFC_15.csv", index=False, encoding="utf-8")
        villes_plus_1000_hab.to_csv("/opt/airflow/dags/data/villes_BFC_1000.csv", index=False, encoding="utf-8")



    except FileNotFoundError:
        print(f"Erreur : Le fichier '{fichier_csv}' est introuvable.")
    except Exception as e:
        print(f"Une erreur s'est produite : {e}")


if __name__ == "__main__":
    main()
