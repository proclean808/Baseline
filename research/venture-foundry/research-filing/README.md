# PF1 Research Filing

Local-first companion to Baseline's existing research registry and installed Hermes skill search. This prototype files candidate records and their observations, identifies existing exact repository URLs, retains source links and contradictory findings, and exposes links between candidates. It does not replace Baseline, Sourcegraph, Hermes, or the venture registry.

## On the S25

```
cd ~/pf1-research-filing
python pf1intel.py --db research.sqlite3 search Astra
python pf1intel.py --db research.sqlite3 show 1
python pf1intel.py --db research.sqlite3 github 'agent venture studio language:python' --pages 1
hermes skills search 'repository code search' --source all --limit 8 --json > hermes-results.json
python pf1intel.py --db research.sqlite3 import-hermes hermes-results.json --observed-at 2026-12-20T08:00:00Z
python pf1intel.py --db research.sqlite3 import examples/creative-community-sources.json
```

The `github` command is read-only by default; add `--save` to file returned candidate metadata and the query run. Set `GITHUB_TOKEN` only in a private environment when needed; never paste it into the command line, this file, or logs. The command reports incomplete results and GitHub may rate-limit requests. Search metadata is not license verification. A failed query reports an error, not a fabricated zero result.

## File research

```
python pf1intel.py --db research.sqlite3 import templates/research-bundle.json
python pf1intel.py --db research.sqlite3 export > research-export.json
```

Copy and edit the template before import. Use original source URLs and record the observation time. Same-named companies with different URLs stay separate; URLs deduplicate only where normalization supports it. Compare ambiguous names manually. Observations preserve contradictions rather than overwriting claims. An import runs in one SQLite transaction. Back up the database before migrations; the repository and generated export are not encrypted or automatically synced. Do not add confidential data to a repository or export.

## Rehydrate

Run `node ~/Baseline/scripts/context-entry.mjs` and read current Baseline project context before research. The CLI is a filing aid, not an automatic ChatGPT startup hook and not a signed hydration receipt. Use `SOURCES.md` for the source map. Import the existing registry separately using its exact current checkout and timestamp:

```
python pf1intel.py --db research.sqlite3 import-registry PATH_TO_REGISTRY --source-url https://github.com/proclean808/Baseline/blob/main/research/venture-foundry/COMPETITIVE-INTELLIGENCE-REGISTRY.md --observed-at 2026-12-20T00:00:00Z
```

The registry importer indexes GitHub repository links and preserves the source line as an observation; it does not import every URL or every claim. The registry remains canonical and is not edited by this utility. Template: `templates/research-bundle.json`. Recent example `examples/recovered-research.json` contains leads and proposed links, not automatically verified deployments.

## Verify

```
python -m unittest discover -s tests -v
```

Python standard library only. The implementation does not modify Hermes, Baseline, credentials, or agent startup hooks. Name checks are discovery only, not trademark clearance.

Genspark, ShizuStore, F-Droid and Syft are catalogued as source leads. This does not connect to their feeds or establish access to their APIs. Hermes imports only the results actually returned; source coverage requires checking its output.
