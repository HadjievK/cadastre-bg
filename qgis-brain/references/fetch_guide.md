# Fetch guide

When a task falls outside this skill's index, pull live documentation
rather than guessing. This skill is deliberately narrow — do not try to
extend it inline; fetch the source, cite it, use it once, and add a
snippet to `pyqgis_snippets.md` only if it will recur.

## URL patterns

| Need | URL template |
|---|---|
| User manual chapter | `https://docs.qgis.org/3.44/en/docs/user_manual/{topic}/index.html` |
| PyQGIS cookbook | `https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/{topic}.html` |
| API reference for a class | `https://api.qgis.org/api/3.44/classQgs{ClassName}.html` |
| Processing algorithm | `https://docs.qgis.org/3.44/en/docs/user_manual/processing_algs/qgis/{group}.html#{algorithm}` |

Common `{topic}` values in the cookbook:
`intro`, `loadproject`, `loadlayer`, `vector`, `raster`, `geometry`,
`projections`, `network_analysis`, `expressions`, `composer`, `crs`,
`plugins`, `communicating`.

## Fetch protocol

1. **Confirm the version.** If the user's QGIS is not 3.44, replace `3.44`
   in the URL with the target version. If unsure, call `qgis-mcp.get_version`
   first.
2. **Fetch the specific page**, not a search index — you already know the
   topic from the decision map in `SKILL.md`.
3. **Read for the specific answer**, not comprehension. Extract the method
   signature, one worked example, and any warnings.
4. **Cite the URL + version** in whatever you produce so the user can verify.

## When docs disagree with reality

QGIS docs occasionally lag the code. If a fetched snippet fails against a
running QGIS instance:

1. Check `qgis-mcp` for the exact error.
2. Look up the class on `api.qgis.org` — the C++ API is authoritative;
   Python bindings mirror it.
3. If the method was renamed between versions, the API reference shows the
   version each method appeared in.

## When not to fetch

Do not fetch for:

- Anything covered by `pyqgis_snippets.md`, `bulgarian_crs.md`, or
  `cadastre_symbology.md` — the snippet there is version-checked.
- Conceptual questions ("what is a CRS") — answer from general knowledge.
- Off-QGIS questions (Python stdlib, DuckDB, etc.) — use the appropriate
  docs source directly.
