from datetime import timedelta

from backend import db, kpis


def euros(x):
    return f"{x:,.0f} EUR".replace(",", " ")


def evolution(x):
    return "" if x is None else f" ({x * 100:+.1f} %)"


def afficher_synthese(ventes, energie, frequentation, precedent):
    indicateurs = kpis.kpis_synthese(ventes, energie, frequentation, *precedent)
    delta = indicateurs["delta"]
    print("\nSynthèse (évolution par rapport à la période précédente)")
    print(f"  Chiffre d'affaires  : {euros(indicateurs['ca'])}{evolution(delta['ca'])}")
    print(f"  Marge brute         : {euros(indicateurs['marge'])}{evolution(delta['marge'])}")
    print(f"  Panier moyen        : {indicateurs['panier_moyen']:.2f} EUR{evolution(delta['panier_moyen'])}")
    print(f"  Electricite         : {indicateurs['kwh']:,.0f} kWh{evolution(delta['kwh'])}".replace(",", " "))
    print(f"  CA par kWh          : {indicateurs['ca_par_kwh']:.2f} EUR{evolution(delta['ca_par_kwh'])}")
    print(f"  Marge apres energie : {euros(indicateurs['marge_apres_energie'])}{evolution(delta['marge_apres_energie'])}")


def main():
    """Affiche dans la console tous les indicateurs des 30 derniers jours : synthèse, ventes, stocks et énergie."""
    if not db.base_prete():
        print("La base est vide : lancez d'abord l'import PHP.")
        return
    premier, dernier = db.periode_disponible()
    debut = max(premier, dernier - timedelta(days=29))
    debut_prec, fin_prec = kpis.periode_precedente(debut, dernier)
    print(f"Période du {debut} au {dernier}, tous les magasins")

    ventes = db.charger_ventes(None, debut, dernier)
    energie = db.charger_energie(None, debut, dernier)
    precedent = (db.charger_ventes(None, debut_prec, fin_prec), db.charger_energie(None, debut_prec, fin_prec),
                 db.charger_frequentation(None, debut_prec, fin_prec))
    afficher_synthese(ventes, energie, db.charger_frequentation(None, debut, dernier), precedent)

    tendance = kpis.tendance_ca(ventes)
    print(f"\nTendance du CA : {tendance['pente']:+.0f} EUR par jour")

    print("\nRentabilité par magasin")
    rentabilite = kpis.rentabilite_par_magasin(ventes, energie, db.charger_magasins())
    print(rentabilite.round(2).to_string(index=False))

    print("\nTop 5 des produits")
    print(kpis.top_produits(ventes, 5)[["produit", "quantite", "ca"]].round(0).to_string(index=False))

    print("\nCA par catégorie")
    print(kpis.ca_par_categorie(ventes).round(2).to_string(index=False))

    alertes = kpis.alertes_stock(db.charger_stocks(None, dernier), ventes)
    print(f"\nAlertes de stock au {dernier} : {len(alertes)} produits")
    print(alertes["niveau"].value_counts().to_string())

    correlation = kpis.correlation_ca_energie(kpis.ca_vs_energie(ventes, energie))
    if correlation is not None:
        print(f"\nCorrélation entre CA et consommation : {correlation:.2f}")


if __name__ == "__main__":
    main()
