CREATE TABLE IF NOT EXISTS magasins (
  id INTEGER PRIMARY KEY, nom TEXT NOT NULL, ville TEXT NOT NULL, surface_m2 REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS produits (
  id INTEGER PRIMARY KEY, nom TEXT NOT NULL, categorie TEXT NOT NULL,
  prix_achat REAL NOT NULL, prix_vente REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS ventes (
  date TEXT NOT NULL, heure INTEGER NOT NULL,
  magasin_id INTEGER NOT NULL REFERENCES magasins(id),
  produit_id INTEGER NOT NULL REFERENCES produits(id),
  quantite INTEGER NOT NULL, prix_unitaire REAL NOT NULL,
  PRIMARY KEY (date, heure, magasin_id, produit_id)
);

CREATE TABLE IF NOT EXISTS frequentation (
  date TEXT NOT NULL, heure INTEGER NOT NULL,
  magasin_id INTEGER NOT NULL REFERENCES magasins(id),
  nb_tickets INTEGER NOT NULL,
  PRIMARY KEY (date, heure, magasin_id)
);

CREATE TABLE IF NOT EXISTS stocks (
  date TEXT NOT NULL, magasin_id INTEGER NOT NULL REFERENCES magasins(id),
  produit_id INTEGER NOT NULL REFERENCES produits(id),
  quantite INTEGER NOT NULL, seuil_alerte INTEGER NOT NULL,
  PRIMARY KEY (date, magasin_id, produit_id)
);

CREATE TABLE IF NOT EXISTS energie (
  date TEXT NOT NULL, heure INTEGER NOT NULL,
  magasin_id INTEGER NOT NULL REFERENCES magasins(id),
  kwh REAL NOT NULL, cout_eur REAL NOT NULL,
  PRIMARY KEY (date, heure, magasin_id)
);

CREATE TABLE IF NOT EXISTS imports (
  id INTEGER PRIMARY KEY AUTOINCREMENT, fichier TEXT NOT NULL, type TEXT NOT NULL,
  lignes_ok INTEGER NOT NULL, lignes_rejetees INTEGER NOT NULL,
  colonnes_supprimees TEXT NOT NULL DEFAULT '', statut TEXT NOT NULL,
  message TEXT NOT NULL DEFAULT '', date_import TEXT NOT NULL
);
