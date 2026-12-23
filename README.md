Whaling killed 82,000 large whales in 1964, the most in any year since 1900. In 2024 it killed about 1,100. This dataset counts the whales killed every year since 1900, by species, and since 1986 also by country and by type of whaling.

Updated annually, after Our World in Data's release around the end of May (see Upkeep).

## What stands out

- **About 2.9 million large whales have been killed since 1900**, 98% of them before 1986. A ban on commercial whaling took effect with the 1985/86 Antarctic season.
- **Whaling moved from species to species.** Blue whales peaked in 1930, fin whales in 1954, humpbacks in 1959, sei whales in 1964, sperm whales in 1966 and minke whales in 1976.
- **Nearly half of the 380,000 blue whales were killed in ten years**, from 1929 to 1938. The last three in these figures were killed in 1978.
- **Two countries account for two-thirds of the whales killed in 2024.** Norway killed 415, all minke whales, and Japan 322. The world total was the lowest since 1994.
- **About a third of the 2024 total came from subsistence hunts.** This whaling is legal. Indigenous peoples hunt mostly minke whales in Greenland, gray whales in Russia's far east, and bowhead whales in Alaska and Canada. Islanders in Saint Vincent and the Grenadines killed one humpback.

## Data

- `data/world.csv`: one row per year, all species together. Start here.
- `data/world-species.csv`: one row per year and species. Split north and south of the equator up to 1985, as is `world.csv`.
- `data/countries.csv`: one row per country and year since 1986, split into commercial, subsistence, special permit (scientific), illegal and unclassified.
- `data/catches.csv`: the same, by species.
- `data/species.csv`: totals and peak year for each species. No peak is given for gray and bowhead whales, because their subsistence hunts are missing before 1986 and most of their catch was in those hunts.

The world files already include the countries, so don't add them together.

## Caveats

- **The count changes in 1986.** Up to 1985 it covers industrial whaling only. From 1986 it adds subsistence hunts, 200 to 400 whales a year, and whales killed but lost at sea.
- **Only large whales are counted**, from minke whales up. Pilot whales and dolphins, such as those killed in the Faroe Islands, are left out, and so are whales caught by accident in fishing nets.
- **The Soviet Union hid about a third of its catch.** The paper used here puts it at 534,000 whales, 179,000 of them never reported. The yearly figures are corrected for this, except for about 10,800 whales that the paper gives only as a sum, which are in `species.csv` only.
- **Some Japanese figures are known to be false.** The paper could not correct them; coastal sperm whale catches are the worst.
- **The paper gives two figures for 1964**: 69,000 in its text, which would make 1960 the peak, and 82,000 in its tables. We use the tables. The text seems to leave out the Soviet catch in the North Pacific: a [2013 study](https://journal.iwc.int/index.php/jcrm/article/view/556) puts that at 12,727 whales, and the two figures are 12,728 apart.
- **Indonesia stops in 2021**, after three years at exactly 18 whales. Later years are missing, so the newest world totals may be slightly low.

## Source and licence

- **1900–1985:** Robert C. Rocha Jr., Phillip J. Clapham and Yulia V. Ivashchenko, [Emptying the Oceans: A Summary of Industrial Whaling Catches in the 20th Century](https://spo.nmfs.noaa.gov/content/emptying-oceans-summary-industrial-whaling-catches-20th-century), *Marine Fisheries Review* 76(4), 2014, tables 4 and 5.
- **From 1986:** the International Whaling Commission's [total catches](https://iwc.int/management-and-conservation/whaling/total-catches), from the copy [processed by Our World in Data](https://ourworldindata.org/grapher/whale-catch).

Licence: CC BY 4.0 for Our World in Data's work. Its [terms](https://ourworldindata.org/faqs) say "Our charts, articles, and data are licensed under CC BY, unless stated otherwise", and add: "Third-party materials, including some charts and data, are subject to third-party licenses." It [lists](https://github.com/owid/etl/blob/master/snapshots/iwc/2026-05-29/whaling_total_catches.xlsx.dvc) the Commission's table as "Copyright © International Whaling Commission 2026" and the [paper](https://github.com/owid/etl/blob/master/snapshots/biodiversity/2026-05-29/historic_whaling_rocha_et_al.xlsx.dvc) as "Public domain". That is Our World in Data's label; we found no terms on the publisher's own page. The Commission's site refuses automated visits, so we have not read its own terms. Credit all three sources. DataHub joined the two series, as Our World in Data also does, and worked out the totals.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/whales-killed/blob/main/.github/workflows/update.yml) downloads Our World in Data's files on the 11th of March, June and September. Its last release, on 29 May 2026, runs to 2024. The build stops if the layout changes, a year is missing or the two sources stop agreeing where they overlap (1986–1999). By hand: `scripts/fetch.py` (needs `pyarrow`), then `scripts/build.py`.
