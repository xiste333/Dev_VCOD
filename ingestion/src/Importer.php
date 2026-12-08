<?php

declare(strict_types=1);

final class Importer
{
    public function __construct(private PDO $pdo)
    {
    }

    /**
     * Type d'un fichier d'après le début de son nom (ventes_2026-12-01.csv donne ventes), null si inconnu.
     */
    public static function typeFichier(string $nom): ?string
    {
        if (preg_match('/^(magasins|produits|ventes|stocks|energie)[^\/\\\\]*\.csv$/i', $nom, $m)) {
            return strtolower($m[1]);
        }
        return null;
    }

    /**
     * Importe un CSV dans la base : garde seulement les colonnes attendues et ignore les lignes incomplètes.
     * Renvoie le nombre de lignes importées, ignorées et un message.
     */
    public function importer(string $chemin): array
    {
        $type = self::typeFichier(basename($chemin));
        $attendues = COLONNES_PAR_TYPE[$type];
        $fichier = fopen($chemin, 'r');
        $entetes = array_map('trim', fgetcsv($fichier, null, ',', '"', '') ?: []);
        $manquantes = array_diff($attendues, $entetes);
        if ($manquantes) {
            fclose($fichier);
            return ['ok' => 0, 'ignorees' => 0, 'message' => 'colonnes manquantes : ' . implode(', ', $manquantes)];
        }

        $lignes = [];
        $ignorees = 0;
        while (($valeurs = fgetcsv($fichier, null, ',', '"', '')) !== false) {
            if (count($valeurs) !== count($entetes)) {
                $ignorees++;
                continue;
            }
            $ligne = [];
            foreach ($attendues as $colonne) {
                $ligne[$colonne] = trim($valeurs[array_search($colonne, $entetes, true)]);
            }
            if (in_array('', $ligne, true)) {
                $ignorees++;
                continue;
            }
            $lignes[] = $ligne;
        }
        fclose($fichier);

        $this->pdo->beginTransaction();
        try {
            if ($type === 'ventes') {
                $this->enregistrerVentes($lignes);
            } else {
                foreach ($lignes as $ligne) {
                    $this->inserer($type, $ligne);
                }
            }
            $this->pdo->commit();
        } catch (Throwable $e) {
            $this->pdo->rollBack();
            return ['ok' => 0, 'ignorees' => count($lignes) + $ignorees, 'message' => $e->getMessage()];
        }
        return ['ok' => count($lignes), 'ignorees' => $ignorees, 'message' => ''];
    }

    /**
     * Regroupe les lignes de tickets par heure et par produit, et compte les tickets de chaque heure.
     */
    private function enregistrerVentes(array $lignes): void
    {
        $ventes = [];
        $tickets = [];
        foreach ($lignes as $l) {
            $cle = "{$l['date']}|{$l['heure']}|{$l['magasin_id']}|{$l['produit_id']}";
            $ventes[$cle]['quantite'] = ($ventes[$cle]['quantite'] ?? 0) + (int) $l['quantite'];
            $ventes[$cle]['montant'] = ($ventes[$cle]['montant'] ?? 0) + (int) $l['quantite'] * (float) $l['prix_unitaire'];
            $tickets["{$l['date']}|{$l['heure']}|{$l['magasin_id']}"][$l['ticket_id']] = true;
        }

        $requete = $this->pdo->prepare('INSERT OR IGNORE INTO ventes (date, heure, magasin_id, produit_id, quantite, prix_unitaire) VALUES (?, ?, ?, ?, ?, ?)');
        foreach ($ventes as $cle => $v) {
            [$date, $heure, $magasin, $produit] = explode('|', $cle);
            $requete->execute([$date, (int) $heure, (int) $magasin, (int) $produit, $v['quantite'], round($v['montant'] / $v['quantite'], 4)]);
        }

        $requete = $this->pdo->prepare('INSERT OR IGNORE INTO frequentation (date, heure, magasin_id, nb_tickets) VALUES (?, ?, ?, ?)');
        foreach ($tickets as $cle => $liste) {
            [$date, $heure, $magasin] = explode('|', $cle);
            $requete->execute([$date, (int) $heure, (int) $magasin, count($liste)]);
        }
    }

    private function inserer(string $table, array $ligne): void
    {
        $colonnes = array_keys($ligne);
        $sql = "INSERT OR IGNORE INTO $table (" . implode(', ', $colonnes) . ') VALUES ('
            . implode(', ', array_fill(0, count($colonnes), '?')) . ')';
        $this->pdo->prepare($sql)->execute(array_values($ligne));
    }
}
