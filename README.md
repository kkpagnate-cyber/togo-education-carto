# Disparités d'encadrement dans le primaire public au Togo (2024-2025)

Carte thématique du **ratio élèves-maître (REM)** dans les écoles primaires publiques, par région administrative et par direction régionale de l'éducation (DRE).

![Carte du REM](output/carte_rem_togo_2024_2025.png)

## Constats

- Au niveau national, on compte **52,9 élèves par enseignant** dans le primaire public.
- **Grand Lomé (67,5)** et **les Savanes (61,0)** ont les classes les plus chargées. Plateaux Ouest est la DRE la mieux dotée (41,0).
- Le REM ne dit pas tout. Grand Lomé affiche aussi l'aléa d'affectation des enseignants le plus élevé (61 %), et les Savanes le plus grand nombre d'élèves par école (252).

## Méthode

1. Données par DRE (écoles, élèves, enseignants, REM, aléa, élèves par école) saisies dans `data/rem_dre_2024_2025.csv`.
2. Agrégation des 7 DRE vers les 5 régions administratives (Grand Lomé dans Maritime, Plateaux Est et Ouest dans Plateaux), avec un REM recalculé à partir des effectifs et non par moyenne des ratios. Résultat dans `output/rem_par_region.csv`.
3. Jointure avec les limites régionales (`data/togo_regions.geojson`) et carte choroplèthe avec GeoPandas et Matplotlib.

```bash
pip install geopandas matplotlib pandas
python src/carte_rem.py
```

## Sources

- Données : Annuaire statistique de l'éducation 2024-2025, repris dans le document de programme GPE « Togo – Programme d'appui à la transformation du système éducatif » (décembre 2025), tableau 13 (écoles publiques).
- Limites administratives : [Natural Earth](https://www.naturalearthdata.com/), admin-1, 1:10m (domaine public).

## Limites

- Écoles publiques uniquement : le privé et le confessionnel ne sont pas inclus.
- Natural Earth ne découpe pas Grand Lomé ni les deux DRE des Plateaux : la carte est donc à l'échelle des 5 régions, et le graphique à celle des 7 DRE.

Auteur : Kodjo KPAGNATE · github.com/kkpagnate-cyber

## Rapport

Le rapport complet (résultats, figures, tableaux, discussion) est dans `output/rapport_disparites_encadrement_togo_2024_2025.pdf`. Pour le régénérer :

```bash
pip install reportlab
python src/figures_rapport.py && python src/rapport_pdf.py
```
