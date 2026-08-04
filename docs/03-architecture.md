# Pipeline architecture

```text
Official OECE/SEACE pages
          |
          v
Discovery and trust validation
          |
          v
Source manifest
          |
          v
Validated, revalidated and versioned XLSX download
          |
          +--> data/raw/ (immutable originals)
          +--> data/manifests/ (execution evidence)
          |
          v
Read-only profiling
          +--> data/profiling/ (JSON)
          +--> reports/profiling/ (Markdown)
```

`public_procurement.pipeline` exposes `discover-sources`, `download` and `profile`. `configs/sources.yml` declares sources, trust boundaries and request policies. Each command selects only enabled entries matching the requested year and writes year-separated manifests, raw files and profiles.

The downloader publishes only validated XLSX files, preserves changed versions, and contacts the remote server on every execution. It uses conditional requests when validators are reliable; otherwise it compares a newly downloaded temporary file by SHA-256.

No data transformations, database layers, services or client applications are part of this architecture.
