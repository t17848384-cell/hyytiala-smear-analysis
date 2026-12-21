# Raw Data Instructions

The raw 30-minute observational files (~22 MB total) are intentionally excluded from Git history. You can obtain them from the **University of Helsinki SmartSMEAR** open data portal (SMEAR II station, Hyytiälä, Finland):

- Portal: <https://smear.avaa.csc.fi/>
- Station: **SMEAR II Hyytiälä** (`HYY`)
- Time span: `2015-01-01 00:00:00` to `2024-12-31 23:30:00` (30-minute aggregation)
- License: SMEAR open observational data is published under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (cite SMEAR II / University of Helsinki when reusing the underlying observations).

## Expected Files in `data/`

Place the three files in this `data/` directory (or pass `--data-dir <path>` to `smear_analysis.py`):

| Filename | Delimiter | Required Columns |
| --- | --- | --- |
| `smeardata_flux.csv` | `,` (comma) | `Year`, `Month`, `Day`, `Hour`, `Minute`, `Second`, `HYY_EDDY233.GPP` |
| `smeardata_light.csv` | `,` (comma) | `Year`, `Month`, `Day`, `Hour`, `Minute`, `Second`, `HYY_META.PAR` |
| `smeardata_meteo.txt` | `\t` (tab) | `Year`, `Month`, `Day`, `Hour`, `Minute`, `Second`, `HYY_META.WSU336` |

## Precomputed Outputs

If you only want to inspect the results without downloading the raw files, all generated summary CSV tables and publication-ready figures are already available in [`../results/`](../results/).
