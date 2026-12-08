from datetime import timedelta

from backend import db, kpis


def afficher(titre, indicateurs):
    print(f"\n{titre}")
    print(f"  Chiffre d'affaires : {indicateurs['ca']:>12,.0f} EUR".replace(",", " "))
    print(f"  Marge brute        : {indicateurs['marge']:>12,.0f} EUR".replace(",", " "))
    print(f"  Tickets            : {indicateurs['tickets']:>12,}".replace(",", " "))
    print(f"  Panier moyen       : {indicateurs['panier_moyen']:>12.2f} EUR")
    print(f"  Electricite        : {indicateurs['kwh']:>12,.0f} kWh".replace(",", " "))
    print(f"  CA par kWh         : {indicateurs['ca_par_kwh']:>12.2f} EUR")


def main():
    """Calcule les indicateurs des 30 derniers jours, magasin par magasin puis pour l'ensemble."""
    if not db.base_prete():
        print("La base est vide : lancez ingestion/generer_csv_exemple.php puis ingestion/import_csv.php")
        return
    premier, dernier = db.periode_disponible()
    debut = max(premier, dernier - timedelta(days=29))
    print(f"Période du {debut} au {dernier}")

    for _, magasin in db.charger_magasins().iterrows():
        choix = (int(magasin["id"]),)
        afficher(magasin["nom"], kpis.totaux(db.charger_ventes(choix, debut, dernier),
                                             db.charger_energie(choix, debut, dernier),
                                             db.charger_frequentation(choix, debut, dernier)))

    ventes = db.charger_ventes(None, debut, dernier)
    energie = db.charger_energie(None, debut, dernier)
    afficher("Tous les magasins", kpis.totaux(ventes, energie, db.charger_frequentation(None, debut, dernier)))

    print("\nCA des 7 derniers jours (tous magasins) :")
    print(kpis.ca_par_jour(ventes).groupby("date")["ca"].sum().tail(7).round(0).to_string())
    print("\nConsommation des 7 derniers jours (kWh) :")
    print(kpis.energie_par_jour(energie).groupby("date")["kwh"].sum().tail(7).round(0).to_string())


if __name__ == "__main__":
    main()
