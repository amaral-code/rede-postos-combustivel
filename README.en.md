[Português](README.md)

# Which gas stations should a fleet use?

Companies with trucks or cars usually keep a list of stations where drivers may refuel.
This project uses 2.5 million pump prices from ANP, Brazil's fuel regulator (17,408 stations
in 464 cities, July 2022 to November 2026), to answer **how to pick that list, how often to
redo it and how long a detour it is worth**.

![Age of the list](figuras/1-idade-da-lista.png)

## Findings

- **Cheap stations stay cheap.** Of the cheapest 25% in diesel, 67% are still there three
  months later and 63% a year later. Chance would give about 25%.
- **Redoing the list often is worth little.** Redone every 13 weeks it saves R$ 0.184 per
  liter of diesel; once a year, R$ 0.171.
- **Past price beats brand.** Picking the lowest average over the last 13 weeks saves
  R$ 0.20 per liter of diesel, or 3% (95% interval: 0.18 to 0.22), against the city average, or
  R$ 0.19 against the median station.
  Picking unbranded stations saves R$ 0.08. Knowing every price every week would save R$ 0.23.
- **Part of the discount is luck.** A list based on the last price promises R$ 0.235 and
  delivers R$ 0.178.
- **In a price shock, leave the list alone.** In March 2026 diesel rose R$ 1.40 in three weeks
  and the list's saving fell from R$ 0.25 to R$ 0.05. Six weeks later it was back at R$ 0.18. A
  list rebuilt with shock prices won for two weeks, then settled near R$ 0.07.
- **The city matters more than the rule.** In the quarter of cities where the list showed the
  largest discount, it went on to save R$ 0.32. In the last quarter, R$ 0.09.
- **No need to cross town.** Choosing only among stations with the same three-digit postal code, the diesel
  saving goes from R$ 0.222 to R$ 0.203, in the 11 large cities where this can be compared.
- **Break-even detour, fuel only:** 23 km round trip for a truck taking 300 liters, 10 km for a
  car taking 40. Consumption figures are assumptions, and driver time is not included.

## What went wrong

Results changed slightly between runs. Floating-point sums done in parallel broke ties between
stations in different ways. Sums are now exact decimals, and a test compares one and four threads.

## How it works

DuckDB reads the regulator's files. Five checks stop the load if the data is wrong. Every four
weeks a rule picks stations using only past prices, and the saving is measured only in later
weeks. Rules were compared on 2023-2024 and confirmed on 2025-2026. There are 61 tests. Of the
169,646 weekly city averages the regulator has published since 2024, 99.9% match within one cent.

```bash
pip install -r requirements.txt
python extrair/anp.py     # downloads 140 MB
python responder.py       # rebuilds RESPOSTAS.md
```

`python responder.py --amostra` runs on the sample in this repository, with no download.

## Limits

These are pump prices from a sample survey, not negotiated fleet prices. The study does not
measure where stations are, fuel quality or driver time, and it only covers cities with at
least 8 surveyed stations a week.
