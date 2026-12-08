from datetime import timedelta

import matplotlib.pyplot as plt

from backend import db, kpis
from backend.config import RACINE
from frontend import charts, theme

DOSSIER = RACINE / "data" / "graphiques"


def main():
    """Calcule les indicateurs des 30 derniers jours et enregistre les 10 graphiques en PNG dans data/graphiques."""
    if not db.base_prete():
        print("La base est vide : lancez d'abord l'import PHP.")
        return
    theme.appliquer_theme_graphique()
    magasins = db.charger_magasins()
    theme.enregistrer_magasins(magasins["nom"])
    premier, dernier = db.periode_disponible()
    debut = max(premier, dernier - timedelta(days=29))

    ventes = db.charger_ventes(None, debut, dernier)
    energie = db.charger_energie(None, debut, dernier)
    stocks = db.charger_stocks(None, dernier)
    ca_energie = kpis.ca_vs_energie(ventes, energie)

    figures = {
        "ca_par_jour": charts.fig_ca_par_jour(kpis.ca_par_jour(ventes), kpis.tendance_ca(ventes)),
        "ca_par_heure": charts.fig_ca_par_heure(kpis.ca_par_heure(ventes)),
        "jour_heure": charts.fig_heatmap_jour_heure(kpis.matrice_jour_heure(ventes)),
        "top_produits": charts.fig_top_produits(kpis.top_produits(ventes)),
        "categories": charts.fig_ca_par_categorie(kpis.ca_par_categorie(ventes)),
        "stock_categories": charts.fig_stock_par_categorie(kpis.stock_par_categorie(stocks)),
        "energie_heure": charts.fig_energie_par_heure(kpis.energie_par_heure(energie)),
        "energie_jour": charts.fig_energie_par_jour(kpis.energie_par_jour(energie)),
        "ca_vs_energie": charts.fig_ca_vs_energie(ca_energie),
        "rentabilite": charts.fig_rentabilite_magasins(kpis.rentabilite_par_magasin(ventes, energie, magasins)),
    }
    DOSSIER.mkdir(parents=True, exist_ok=True)
    for nom, figure in figures.items():
        figure.savefig(DOSSIER / f"{nom}.png", dpi=100, bbox_inches="tight")
        plt.close(figure)
    print(f"{len(figures)} graphiques enregistrés dans {DOSSIER}")


if __name__ == "__main__":
    main()
