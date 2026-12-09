"""Carte des disparités d'encadrement dans les écoles primaires publiques du Togo (2024-2025).

Indicateur : ratio élèves-maître (REM) = élèves / enseignants, écoles publiques.
Source des données : Annuaire statistique 2024-2025 de l'éducation, repris dans le
document de programme GPE « Programme d'appui à la transformation du système
éducatif » (déc. 2025), tableau 13.
Limites administratives : Natural Earth, admin-1 (5 régions).
"""
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import Normalize
from matplotlib import cm

ROOT = Path(__file__).resolve().parents[1]
NE_NAMES = {"Centre": "Centrale"}  # Natural Earth -> nom officiel

dre = pd.read_csv(ROOT / "data" / "rem_dre_2024_2025.csv")
national = dre.eleves.sum() / dre.enseignants.sum()

# Agrégation des 7 DRE vers les 5 régions administratives (Grand Lomé -> Maritime,
# Plateaux Est + Ouest -> Plateaux) en recalculant le REM à partir des effectifs.
reg = dre.groupby("region")[["ecoles", "eleves", "enseignants"]].sum()
reg["rem"] = reg.eleves / reg.enseignants
reg.to_csv(ROOT / "output" / "rem_par_region.csv", float_format="%.1f")

geo = gpd.read_file(ROOT / "data" / "togo_regions.geojson")
geo["region"] = geo["name"].replace(NE_NAMES)
geo = geo.merge(reg, left_on="region", right_index=True)

cmap = plt.get_cmap("YlOrRd")
norm = Normalize(vmin=40, vmax=68)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig = plt.figure(figsize=(11, 8.2), dpi=150)
ax_map = fig.add_axes([0.02, 0.10, 0.36, 0.76])
ax_bar = fig.add_axes([0.52, 0.18, 0.44, 0.62])

geo.plot(column="rem", cmap=cmap, norm=norm, edgecolor="white", linewidth=1.2, ax=ax_map)
for _, r in geo.iterrows():
    p = r.geometry.representative_point()
    ax_map.annotate(f"{r.region}\n{r.rem:.1f}", (p.x, p.y), ha="center", va="center",
                    fontsize=9, fontweight="bold", color="#222")
ax_map.set_axis_off()
ax_map.set_title("Par région administrative", fontsize=11, loc="left", color="#333")
sm = cm.ScalarMappable(cmap=cmap, norm=norm)
cax = fig.add_axes([0.05, 0.07, 0.30, 0.018])
cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
cb.set_label("Élèves par enseignant (écoles primaires publiques)", fontsize=9)
cb.outline.set_visible(False)
fig.text(0.05, 0.005, "Maritime inclut Grand Lomé ; Plateaux regroupe Plateaux Est et Ouest.", fontsize=8, color="#666")

d = dre.sort_values("rem")
colors = [cmap(norm(v)) for v in d.rem]
ax_bar.barh(d.dre, d.rem, color=colors, edgecolor="none", height=0.65)
ax_bar.axvline(national, color="#333", lw=1, ls="--")
ax_bar.text(national + 0.6, -0.75, f"Togo : {national:.1f}", fontsize=9, color="#333")
for y, v in enumerate(d.rem):
    ax_bar.text(v + 0.6, y, f"{v:.1f}", va="center", fontsize=9,
                bbox=dict(facecolor="white", edgecolor="none", pad=1))
ax_bar.set_xlim(0, 75)
ax_bar.set_ylim(-1, len(d) - 0.4)
ax_bar.spines[["top", "right", "left"]].set_visible(False)
ax_bar.tick_params(axis="y", length=0)
ax_bar.set_xlabel("Élèves par enseignant")
ax_bar.set_title("Par direction régionale de l'éducation (DRE)", fontsize=11, loc="left", color="#333")

fig.text(0.02, 0.95, "Grand Lomé et les Savanes ont les classes les plus chargées du primaire public",
         fontsize=14, fontweight="bold")
fig.text(0.02, 0.915, "Ratio élèves-maître, écoles primaires publiques du Togo, année scolaire 2024-2025",
         fontsize=10.5, color="#444")
fig.text(0.52, 0.06,
         "Source : Annuaire statistique 2024-2025 de l'éducation, via le document de programme GPE\n"
         "Togo (déc. 2025), tableau 13. Fond de carte : Natural Earth. Réalisation : Kodjo KPAGNATE.",
         fontsize=8, color="#666")

out = ROOT / "output" / "carte_rem_togo_2024_2025.png"
fig.savefig(out, bbox_inches="tight", facecolor="white")
print(f"REM national {national:.1f}"); print(reg.round(1)); print(out)
