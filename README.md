# Market+ : tableau de bord multi-magasins

Projet VCOD, groupe 3. Suivi des ventes, des stocks et de la consommation électrique de 3 magasins
(Pau, Bayonne, Tarbes).

Première version : pas encore d'interface. Le script PHP importe les CSV dans une base SQLite et
`app.py` affiche les premiers indicateurs dans la console.

## Lancer

```powershell
pip install -r requirements.txt
C:\xampp\php\php.exe ingestion\generer_csv_exemple.php
C:\xampp\php\php.exe ingestion\import_csv.php
python app.py
```

Les règles communes entre les parties sont dans `CONTRAT.md`.
