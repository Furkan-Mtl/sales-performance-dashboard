# Sales performance dashboard (Power BI and Tableau)

A dashboard, built in Power BI and rebuilt in Tableau, to track the commercial performance of a direct sales company: revenue against targets, target achievement by team and sales rep, and the bonuses that follow from it.

![Overview page](images/dashboard.png)

> The data is **synthetic**: it was generated with a Python script to look like the activity of a real direct sales company (telecom and energy offers), without using any confidential data.

## The report

Two pages, both filtered by month and team (the filters are synchronised across pages).

**Overview**: KPI cards, validated revenue against target month by month, achievement rate by team (green above target, orange from 80 % to 100 %, red below 80 %, with a 100 % reference line) and revenue by offer.

**Sales reps**: a table of every rep with revenue, target, achievement rate and bonus, and a heat map of each rep's achievement rate month by month.

![Sales reps page](images/vendeurs.png)

## Tableau version

The same report is also available on Tableau Public, with the same two pages, the same filters and the same figures: **[Overview](https://public.tableau.com/app/profile/furkan.mutlu/viz/Performancecommerciale/Vuedensemble)** and **[Sales reps](https://public.tableau.com/app/profile/furkan.mutlu/viz/Performancecommerciale/Vendeurs)**.

- **Relationships:** targets are related to sales on two conditions, the sales rep and the month (computed from the sale date), so a target is never counted twice.
- **Bonus with a LOD expression:** `{ FIXED [Id Vendeur], [Mois vente] : [CA validé] / [Objectif] }` computes each rep's monthly achievement rate, then the bonus tier is applied to each validated sale. The total matches the Power BI report exactly (55,930 €).
- **Heat map:** a highlight table with a 4-step palette centred on 100 % (below 80 %, 80 to 100 %, 100 to 120 %, 120 % and above).

![Tableau version, overview page](images/tableau-vue-ensemble.png)

![Tableau version, sales reps page](images/tableau-vendeurs.png)

## Business questions

- Is the sales team reaching its revenue targets, month by month?
- Which teams are behind their targets, and by how much?
- Which offers bring in the most revenue?
- Which sales reps struggle, and in which months?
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
- **Fibre** is by far the largest offer (447K €), ahead of Box Pro (267K €).
- The heat map shows what yearly totals hide: a rep can be well above target over the year and still have months below 80 %, which is why bonuses are computed month by month.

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

## Design choices

- One colour code across the report: dark blue for neutral values, green, orange and red only for performance against target.
- Revenue and target share the same axis scale, so the gap between them is never exaggerated.
- Amounts use French formatting (1 258 500 €) through the measures' format settings.

## Next steps

- Add the average basket and cancellation rate per sales rep.

## Tools

Power BI Desktop (Power Query, DAX), Tableau Public (relationships, LOD expressions), Python (data generation).
