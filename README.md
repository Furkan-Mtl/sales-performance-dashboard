# Sales performance dashboard (Power BI)

A Power BI dashboard to track the commercial performance of a direct sales company: revenue against targets, target achievement by team and sales rep, and the bonuses that follow from it.

![Dashboard](images/dashboard.png)

> The data is **synthetic**: it was generated with a Python script to look like the activity of a real direct sales company (telecom and energy offers), without using any confidential data.

## Business questions

- Is the sales team reaching its revenue targets, month by month?
- Which teams are behind their targets, and by how much?
- How much will be paid in bonuses, based on each sales rep's achievement rate?

## Key results

| Indicator | Value |
|---|---|
| Validated revenue (Jan to Oct 2026) | 1,258,500 € |
| Revenue target | 1,238,340 € |
| Achievement rate | 101.6 % |
| Total bonuses | 55,930 € |

- Revenue falls **below target in July and August** (summer holidays), then recovers from September.
- **Paris Nord (95.5 %)** and **Hauts-de-Seine (90.0 %)** are below target, while Seine-Saint-Denis leads at 109.6 %.

## Data

| File | Content | Rows |
|---|---|---|
| `data/ventes.csv` | One row per sale: date, sales rep, offer, customer type, status (validated or cancelled), revenue | 13,296 |
| `data/vendeurs.csv` | 40 sales reps: team, manager, level, hiring date | 40 |
| `data/objectifs.csv` | Monthly revenue target per sales rep | 394 |
| `data/offres.csv` | 5 offers (fibre, mobile, business box, electricity, gas) and their unit revenue | 5 |
| `data/paliers_primes.csv` | Bonus rule by achievement rate | 4 |

The script `scripts/generate_data.py` rebuilds these files (fixed random seed, so the results are reproducible).

## Data model

Star schema in Power BI:
- fact tables: `ventes` (sales) and `objectifs` (targets);
- dimensions: `vendeurs` (sales reps), `offres` (offers) and a `Calendrier` (calendar) table created in DAX.

## Main DAX measures

```DAX
CA validé = CALCULATE ( SUM ( ventes[ca] ), ventes[statut] = "Validée" )

Taux d'atteinte = DIVIDE ( [CA validé], [Objectif] )

Prime =
SUMX (
    CROSSJOIN ( VALUES ( vendeurs[id_vendeur] ), VALUES ( Calendrier[Mois] ) ),
    VAR Taux = [Taux d'atteinte]
    VAR TauxPrime =
        SWITCH ( TRUE (), ISBLANK ( Taux ), 0, Taux < 0.8, 0, Taux < 1, 0.03, Taux < 1.2, 0.05, 0.07 )
    RETURN [CA validé] * TauxPrime
)
```

The bonus is computed **per sales rep and per month**, then summed: a good month cannot hide a bad one, which is how variable pay usually works.

| Achievement rate | Bonus (% of validated revenue) |
|---|---|
| Below 80 % | 0 % |
| 80 % to 100 % | 3 % |
| 100 % to 120 % | 5 % |
| 120 % and above | 7 % |

## Next steps

- Conditional colours (green above target, orange below).
- Filters by month and team.
- A sales rep page with individual bonuses and a heat map of monthly achievement.

## Tools

Power BI Desktop (Power Query, DAX), Python (data generation).
