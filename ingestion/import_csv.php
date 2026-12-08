<?php

declare(strict_types=1);

require __DIR__ . '/config.php';

/**
 * Importe tous les CSV de data/csv : magasins et produits d'abord, puis les fichiers datés.
 */
function main(): int
{
    $fichiers = array_filter(glob(DOSSIER_CSV . '/*.csv') ?: [], fn ($f) => Importer::typeFichier(basename($f)) !== null);
    usort($fichiers, function ($a, $b) {
        $priorite = fn ($f) => in_array(Importer::typeFichier(basename($f)), ['magasins', 'produits'], true) ? 0 : 1;
        return [$priorite($a), basename($a)] <=> [$priorite($b), basename($b)];
    });

    $pdo = Database::ouvrir(cheminBase());
    $importer = new Importer($pdo);
    foreach ($fichiers as $fichier) {
        $resultat = $importer->importer($fichier);
        printf("%-28s %7d ok %4d ignorées  %s\n", basename($fichier), $resultat['ok'], $resultat['ignorees'], $resultat['message']);
    }

    echo "\n";
    foreach (Database::compter($pdo) as $table => $nombre) {
        printf("  %-14s %8d\n", $table, $nombre);
    }
    return 0;
}

exit(main());
