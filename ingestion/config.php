<?php

declare(strict_types=1);

date_default_timezone_set('Europe/Paris');

define('RACINE', dirname(__DIR__));
define('DOSSIER_CSV', RACINE . '/data/csv');
define('BASE_PAR_DEFAUT', RACINE . '/data/magasins.db');

const COLONNES_PAR_TYPE = [
    'magasins' => ['id', 'nom', 'ville', 'surface_m2'],
    'produits' => ['id', 'nom', 'categorie', 'prix_achat', 'prix_vente'],
    'ventes'   => ['ticket_id', 'date', 'heure', 'magasin_id', 'produit_id', 'quantite', 'prix_unitaire'],
    'stocks'   => ['date', 'magasin_id', 'produit_id', 'quantite', 'seuil_alerte'],
    'energie'  => ['date', 'heure', 'magasin_id', 'kwh', 'cout_eur'],
];

require_once __DIR__ . '/src/Database.php';
require_once __DIR__ . '/src/Importer.php';

function cheminBase(): string
{
    return getenv('DASHBOARD_DB') ?: BASE_PAR_DEFAUT;
}
