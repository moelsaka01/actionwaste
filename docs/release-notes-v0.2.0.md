# actionwaste 0.2.0: ranked by cost, runner OS shown

actionwaste finds wasted GitHub Actions minutes in a repo's CI history and gives a ready-to-paste YAML fix for each one. This release changes what comes first.

## What changed

- **Ranked by estimated cost, not minutes.** A wasted macOS minute costs about ten times a Linux minute, so 30 wasted macOS minutes (about $1.86) now rank above 100 wasted Linux minutes (about $0.60). Observed findings still come before estimated ones.
- **The runner type is shown** next to the minutes and cost: Linux, Windows, macOS or self-hosted. When one finding spans several, you get the breakdown, for example `macOS 30 min, Linux 12 min`. The JSON output has the same data as `runner_os` and `runner_breakdown`.
- **Self-hosted runners are not hidden.** They cost $0, but their minutes still burn time and queue capacity, so they come after the billed findings, ranked by minutes, labelled "self-hosted (not billed)".
- **Public repos** are ranked by what the same usage would cost on a private repo (standard runners are free for public repos), and the report says so.
- **`--sort cost|minutes`** (default `cost`). `--sort minutes` gives the old order.

Costs remain estimates at GitHub's published per-minute rates. Nothing about the detectors or their measured precision changed in this release; see `examples/PRECISION.md`.

## Install and run

You need Python 3.11+ and the [GitHub CLI](https://cli.github.com/), logged in once with `gh auth login`.

```powershell
git clone https://github.com/moelsaka01/actionwaste
cd actionwaste
python -m actionwaste owner/repo --days 30
```

Add `--out reports/` for a Markdown report and JSON, `--json` for JSON on stdout, or `--sort minutes` for the old ranking. It only makes read-only `gh api` calls and never reads, prints or stores your token.

## Thanks

Thanks to a reader's question about macOS and Windows runner costs, which prompted this change.

Full list of changes: [CHANGELOG.md](../CHANGELOG.md).
