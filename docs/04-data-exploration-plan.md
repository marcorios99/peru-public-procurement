# Reproducible profiling plan

## Objective

Describe the observed structure of each configured catalog-edition XLSX reproducibly, without changing data or establishing relationships between datasets. The catalog label does not constrain the values of internal date columns to the labeled calendar year.

```bash
python -m public_procurement.pipeline profile --year <year>
```

The command writes JSON profiles to `data/profiling/year=<year>/` and Markdown reports to `reports/profiling/year=<year>/`. Both are ignored by Git.

## Evidence per file

Profiles record at least:

- dataset, catalog edition, observed filename, resolved URL, download time and SHA-256;
- analyzed sheets, rows and columns;
- headers, proposed normalized names and observed types;
- nulls, cardinality, samples and exact duplicates;
- date, amount and identifier hints;
- reading and validation errors when present.

Results are descriptive. They are not column contracts, candidate keys, relationship conclusions or transformed data.

## Output policy

XLSX files in `data/raw/` are never edited. Every execution produces new traceable artifacts from the download manifest.
