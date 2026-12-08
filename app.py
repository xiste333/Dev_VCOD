from datetime import timedelta

import streamlit as st

from backend import db, kpis
from backend.config import TTL_CACHE
from frontend import theme, views


@st.cache_data(ttl=TTL_CACHE)
def charger_magasins():
    return db.charger_magasins()


@st.cache_data(ttl=TTL_CACHE)
def charger_ventes(magasins, debut, fin):
    return db.charger_ventes(magasins, debut, fin)


@st.cache_data(ttl=TTL_CACHE)
def charger_frequentation(magasins, debut, fin):
    return db.charger_frequentation(magasins, debut, fin)


@st.cache_data(ttl=TTL_CACHE)
def charger_energie(magasins, debut, fin):
    return db.charger_energie(magasins, debut, fin)


@st.cache_data(ttl=TTL_CACHE)
def charger_stocks(magasins, jour):
    return db.charger_stocks(magasins, jour)


def onglet_synthese(debut, fin):
    """Indicateurs clés, évolution du CA et comparaison des magasins."""
    ventes = charger_ventes(None, debut, fin)
    energie = charger_energie(None, debut, fin)
    debut_prec, fin_prec = kpis.periode_precedente(debut, fin)
    indicateurs = kpis.kpis_synthese(
        ventes, energie, charger_frequentation(None, debut, fin),
        charger_ventes(None, debut_prec, fin_prec), charger_energie(None, debut_prec, fin_prec),
        charger_frequentation(None, debut_prec, fin_prec),
    )
    views.vue_synthese(indicateurs, kpis.ca_par_jour(ventes), kpis.tendance_ca(ventes),
                       kpis.rentabilite_par_magasin(ventes, energie, charger_magasins()))


def onglet_ventes(debut, fin):
    ventes = charger_ventes(None, debut, fin)
    views.vue_ventes(kpis.ca_par_jour(ventes), kpis.ca_par_heure(ventes), kpis.matrice_jour_heure(ventes),
                     kpis.top_produits(ventes), kpis.ca_par_categorie(ventes))


def onglet_stocks(debut, fin):
    stocks = charger_stocks(None, fin)
    ventes = charger_ventes(None, debut, fin)
    views.vue_stocks(kpis.alertes_stock(stocks, ventes), kpis.stock_par_categorie(stocks))


def onglet_energie(debut, fin):
    energie = charger_energie(None, debut, fin)
    ca_energie = kpis.ca_vs_energie(charger_ventes(None, debut, fin), energie)
    views.vue_energie(kpis.energie_par_heure(energie), kpis.energie_par_jour(energie),
                      ca_energie, kpis.correlation_ca_energie(ca_energie))


def main():
    """Tableau de bord des 30 derniers jours pour tous les magasins, avec un onglet par thème."""
    st.set_page_config(page_title="Market+ - Pilotage multi-sites", layout="wide")
    views.appliquer_style()
    if not db.base_prete():
        st.error("La base de données est vide. Lancez d'abord l'import PHP :")
        st.code("C:\\xampp\\php\\php.exe ingestion/generer_csv_exemple.php\nC:\\xampp\\php\\php.exe ingestion/import_csv.php")
        return
    theme.enregistrer_magasins(charger_magasins()["nom"])

    premier, dernier = db.periode_disponible()
    debut = max(premier, dernier - timedelta(days=29))
    st.title("Market+ - Pilotage multi-sites")
    st.caption(f"Tous les magasins, du {debut:%d/%m/%Y} au {dernier:%d/%m/%Y}")

    synthese, ventes, stocks, energie = st.tabs(["Synthèse", "Ventes", "Stocks", "Énergie"])
    with synthese:
        onglet_synthese(debut, dernier)
    with ventes:
        onglet_ventes(debut, dernier)
    with stocks:
        onglet_stocks(debut, dernier)
    with energie:
        onglet_energie(debut, dernier)


main()
