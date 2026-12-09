"""Figures complémentaires du rapport (élèves par école, aléa, TBS, besoins en enseignants)."""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
dre = pd.read_csv(ROOT / "data" / "rem_dre_2024_2025.csv")
tbs = pd.read_csv(ROOT / "data" / "tbs_dre_2024_2025.csv")
nat_rem = dre.eleves.sum() / dre.enseignants.sum()
nat_epe = dre.eleves.sum() / dre.ecoles.sum()
nat_alea = 28  # valeur nationale publiée
ACC, GREY = "#C0392B", "#9AA5B1"

def clean(ax):
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)

# Figure 2 : élèves par école et aléa d'affectation
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), dpi=150)
for ax, col, nat, lab, fmt in [
    (axes[0], "eleves_par_ecole", nat_epe, "Élèves par école", "{:.0f}"),
    (axes[1], "alea_pct", nat_alea, "Aléa d'affectation des enseignants (%)", "{:.0f} %")]:
    d = dre.sort_values(col)
    cols = [ACC if v == d[col].max() else GREY for v in d[col]]
    ax.barh(d.dre, d[col], color=cols, height=0.62)
    ax.axvline(nat, color="#333", ls="--", lw=1)
    ax.text(nat, len(d) - 0.35, f" Togo : {fmt.format(nat)}", fontsize=8.5, color="#333")
    for y, v in enumerate(d[col]):
        ax.text(v + d[col].max() * 0.01, y, fmt.format(v), va="center", fontsize=9)
    ax.set_xlim(0, d[col].max() * 1.15); ax.set_ylim(-0.6, len(d) - 0.1)
    ax.set_xlabel(lab); clean(ax)
axes[0].set_title("Les Savanes ont les écoles les plus peuplées", loc="left", fontsize=11, fontweight="bold")
axes[1].set_title("Grand Lomé a l'affectation la moins cohérente", loc="left", fontsize=11, fontweight="bold")
fig.text(0.01, -0.02, "Écoles primaires publiques, 2024-2025. Aléa : part de la répartition des enseignants entre écoles\n"
         "qui n'est pas expliquée par le nombre d'élèves (plus il est élevé, moins l'affectation suit les effectifs).",
         fontsize=8, color="#666")
fig.tight_layout(); fig.savefig(OUT / "fig2_eleves_ecole_alea.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

# Figure 3 : TBS garçons / filles
d = tbs.sort_values("tbs_total")
fig, ax = plt.subplots(figsize=(10, 4.8), dpi=150)
y = range(len(d)); h = 0.36
ax.barh([i + h/2 for i in y], d.tbs_garcons, h, color="#5B8DB8", label="Garçons")
ax.barh([i - h/2 for i in y], d.tbs_filles, h, color="#E39B4F", label="Filles")
ax.axvline(100, color="#333", lw=1)
ax.text(100.5, len(d) - 0.45, " 100 %", fontsize=8.5)
for i, r in enumerate(d.itertuples()):
    ax.text(max(r.tbs_garcons, r.tbs_filles) + 1.5, i, f"IPS {r.ips:.2f}", va="center", fontsize=9, color="#333")
ax.set_yticks(list(y)); ax.set_yticklabels(d.dre); ax.set_xlim(0, 150); ax.set_ylim(-0.7, len(d) - 0.2)
ax.set_xlabel("Taux brut de scolarisation au primaire (%)"); clean(ax)
ax.legend(frameon=False, loc="lower right")
ax.set_title("La scolarisation dépasse 100 % partout ; les filles sont à parité ou au-dessus", loc="left", fontsize=11, fontweight="bold")
fig.text(0.01, -0.03, "Un TBS supérieur à 100 % signifie que des enfants hors de l'âge officiel sont inscrits (redoublements, entrées tardives).\n"
         "IPS = indice de parité filles/garçons du TBS (1 = parité). Source : Annuaire statistique 2024-2025, tableau 5 du document GPE.",
         fontsize=8, color="#666")
fig.tight_layout(); fig.savefig(OUT / "fig3_tbs_genre.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

# Figure 4 : besoins en enseignants
dre["ens_cible_nat"] = dre.eleves / nat_rem
dre["ecart_nat"] = (dre.ens_cible_nat - dre.enseignants).round()
dre["ens_cible_40"] = dre.eleves / 40
dre["ecart_40"] = (dre.ens_cible_40 - dre.enseignants).clip(lower=0).round()
dre.to_csv(OUT / "besoins_enseignants.csv", index=False, float_format="%.1f")
d = dre.sort_values("ecart_nat")
fig, ax = plt.subplots(figsize=(10, 4.6), dpi=150)
cols = [ACC if v > 0 else "#4A90A4" for v in d.ecart_nat]
ax.barh(d.dre, d.ecart_nat, color=cols, height=0.6)
ax.axvline(0, color="#333", lw=1)
for i, v in enumerate(d.ecart_nat):
    ax.text(v + (15 if v >= 0 else -15), i, f"{v:+.0f}", va="center", ha="left" if v >= 0 else "right", fontsize=9)
ax.set_xlim(-800, 750); clean(ax)
ax.set_xlabel("Enseignants à ajouter (+) ou en surplus relatif (−) pour atteindre le REM national de "
              f"{nat_rem:.1f}")
ax.set_title("Un rééquilibrage de près de 1 000 postes vers Grand Lomé et les Savanes", loc="left", fontsize=11, fontweight="bold")
fig.text(0.01, -0.03, "Calcul : élèves de la DRE ÷ REM national − enseignants actuels. Écoles primaires publiques, 2024-2025.",
         fontsize=8, color="#666")
fig.tight_layout(); fig.savefig(OUT / "fig4_besoins_enseignants.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

print(dre[["dre", "enseignants", "ecart_nat", "ecart_40"]])
print("total +nat:", dre.ecart_nat.clip(lower=0).sum(), "total 40:", dre.ecart_40.sum(), "epe nat", round(nat_epe))
