import pandas as pd


def diviser(a, b):
    """Division qui renvoie 0 au lieu de planter quand le diviseur vaut 0."""
    return float(a) / float(b) if b else 0.0


def totaux(ventes, energie, frequentation):
    """Indicateurs clés d'une période : CA, marge, tickets, énergie et rentabilité énergétique."""
    ca = ventes["ca"].sum()
    marge = ventes["marge"].sum()
    tickets = int(frequentation["nb_tickets"].sum())
    kwh = energie["kwh"].sum()
    cout = energie["cout_eur"].sum()
    return {
        "ca": float(ca),
        "marge": float(marge),
        "taux_marge": diviser(marge, ca),
        "articles": int(ventes["quantite"].sum()),
        "tickets": tickets,
        "panier_moyen": diviser(ca, tickets),
        "kwh": float(kwh),
        "cout_energie": float(cout),
        "ca_par_kwh": diviser(ca, kwh),
        "marge_apres_energie": float(marge - cout),
    }


def ca_par_jour(ventes):
    """CA et marge par jour et par magasin."""
    if ventes.empty:
        return pd.DataFrame(columns=["date", "magasin", "ca", "marge"])
    return ventes.groupby(["date", "magasin"], as_index=False)[["ca", "marge"]].sum()


def energie_par_jour(energie):
    """Consommation (kWh) et coût par jour et par magasin."""
    if energie.empty:
        return pd.DataFrame(columns=["date", "magasin", "kwh", "cout_eur"])
    return energie.groupby(["date", "magasin"], as_index=False)[["kwh", "cout_eur"]].sum()
