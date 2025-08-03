import json
import pandas as pd
from scipy.spatial.distance import cdist
import requests


def main():
    fichier_villes = "/opt/airflow/dags/data/villes_BFC_1000.csv"
    url = 'https://diffuseur.datatourisme.fr/webservice/ef7553adbb5d5bfd7c8ce9a75ea19c85/28fe0726-5f75-45ac-9aea-e4cf05610b75'
    response = requests.get(url)

    try:
        villes_bfc = pd.read_csv(fichier_villes)
    except FileNotFoundError:
        print(f"Erreur : Le fichier '{fichier_villes}' est introuvable.")
    except Exception as e:
        print(f"Une erreur s'est produite : {e}")

    def get_value(obj, *keys):
        for key in keys:
            if isinstance(obj, dict):
                obj = obj.get(key, {})
            elif isinstance(obj, list) and obj:
                obj = obj[0]
            else:
                return None
        return obj if obj != {} else None

    def determine_category(types):
        if isinstance(types, str):
            types = [types]
        for type in types:
            if "SportsAndLeisurePlace" in type:
                return "Lieu de sport et de loisir"
            elif "Landform" in type:
                return "Paysage"
            elif "CulturalSite" in type:
                return "Site culturel"
            elif "LodgingBusiness" in type:
                return "Logement"
            elif "ActivityProvider" in type:
                return "Activité"
            elif "LocalBusiness" in type:
                return "Activité"
            elif "FoodEstablishment" in type:
                return "Restaurant"
            else:
                return "Autre"

    rows = []

    if response.status_code == 200:
        data = response.json()

        for item in data["@graph"]:
            try:
                label = get_value(item, "rdfs:label", "@value")
                types = item.get("@type", [])
                locality = get_value(item, "isLocatedAt", "schema:address", "schema:addressLocality")
                postal_code = get_value(item, "isLocatedAt", "schema:address", "schema:postalCode")
                latitude = get_value(item, "isLocatedAt", "schema:geo", "schema:latitude", "@value")
                longitude = get_value(item, "isLocatedAt", "schema:geo", "schema:longitude", "@value")
                description = get_value(item, "owl:topObjectProperty", "shortDescription", "@value")

                category = determine_category(types)

                rows.append({
                    "label": label,
                    "category": category,
                    "locality": locality,
                    "postal_code": postal_code,
                    "latitude": latitude,
                    "longitude": longitude,
                    "description": description
                })
            except Exception as err:
            # Gérer les erreurs inattendues
                print(f"Erreur en traitant la personne : {err}")


        df = pd.DataFrame(rows)
        df = df.dropna(axis = 0, how = 'all', subset=['latitude','longitude'])
        df = df.dropna(axis = 0, how = 'all', subset=['postal_code','locality'])
        df["latitude"] = df["latitude"].astype(float)
        df["longitude"] = df["longitude"].astype(float)

        coords_villes = villes_bfc[["latitude", "longitude"]].values
        coords_sites = df[["latitude", "longitude"]].values
        distances = cdist(coords_sites, coords_villes, metric="euclidean")
        indices_villes_proches = distances.argmin(axis=1)
        df["ville_proche"] = villes_bfc["id_ville"].iloc[indices_villes_proches].values

        print(df)
        df.to_csv("/opt/airflow/dags/data/POI_BFC_1000.csv", index=False, encoding="utf-8")


if __name__ == "__main__":
    main()
