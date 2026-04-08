# Scale Diversity Scripts

[![Lint](https://github.com/socallinuxexpo/scale-dei/actions/workflows/lint.yml/badge.svg)](https://github.com/socallinuxexpo/scale-dei/actions/workflows/lint.yml)

## Scale CFP data

The data will be pulled live from the feed, but you must have rights to
view it. Log in as an adminstrative user in the webUI, then look at the
cookies for the site, there will only be one, copy that (`name=value`).

Then run the script to fetch, parse, and analyze the data:

```bash
./src/diversity_reports.rb --input-type cfp -C <cookie> <year>
```

Where `<year>` is, e.g., "23x".

## Attendee Data

The [get_reg_demo_stats.py](src/get_reg_demo_stats.py) can be run on the
reg system to generate two CSVs: `demo_data.csv` and `totals.csv`. You
can then run `diversity_reports` on that too:

```bash
diversity_reports.rb --input-type reg --totals-csv totals.csv demo_data.csv
```
