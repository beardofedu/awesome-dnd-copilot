# Searchable resource catalog

Browse the live catalog at <https://beardofedu.github.io/awesome-dnd-copilot/>.
The [Pages workflow](../.github/workflows/pages.yml) rebuilds it from the current
sources and redeploys on every push to `main`, so new or changed resources
appear automatically.

Open `index.html` directly in a browser, or preview from the repository root:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
# Open http://localhost:8000/catalog/
```

The catalog is a static, public-facing directory of this library, not the
campaign player-site template. It is styled with [Primer](https://primer.style/)
from a vendored, trimmed stylesheet (`vendor/primer.css`), and has no remote
scripts, fonts, stylesheets, analytics, or network data requests. Opening or
building it locally does not install resources or publish anything; only the
Pages workflow on `main` deploys it. Resource links point to the repository's
`main` branch on GitHub, so they also work when opening the catalog as a local
file.

Search covers titles, source descriptions, tags, and paths. Search terms combine
with AND; the four filters also combine with AND. Clear all filters restores the
full list. All resources remain readable and linked with JavaScript disabled.

## Accessibility

The catalog targets WCAG 2.2 AA:

- Landmarks, a skip link, one `h1`, and headings that never skip a level.
- Native, visibly labeled controls with 44px minimum targets and a visible
  Primer focus ring.
- A polite live region that announces the result count as filters change.
- Primer's light and dark themes follow the system color scheme, and its
  high-contrast themes apply automatically when the system requests more
  contrast. Windows high-contrast (forced colors) keeps borders and focus.
- Reduced-motion preferences, 320px reflow, 200% zoom, print, and
  JavaScript-off use are supported; all resources stay listed and linked.

## Updating the catalog

From the repository root, using Python 3.9+:

```bash
python3 catalog/build.py
python3 catalog/build.py --check
npm ci --prefix catalog && python3 catalog/vendor_primer.py --check
python3 -m unittest discover -s catalog -p 'test_*.py' -v
node --test catalog/catalog.test.cjs
```

Commit regenerated `index.html` when sources change. `page.html`, `styles.css`,
and `catalog.js` are the presentation sources. After changing `styles.css` or
the pinned Primer versions in `package.json`, run `npm ci --prefix catalog` and
`python3 catalog/vendor_primer.py`, then commit `vendor/`. The script keeps only
the Primer tokens the catalog uses and fails if any token is undefined.

The generator discovers all three phase profiles, their custom agents (not
agent-folder README guides), and root session-kit READMEs. Titles and
introductions come from the current source Markdown (agent summaries use their
front-matter descriptions); setup and feature tags follow shipped kit files.
A demo section above the filters links the Campaign Playtester issue images in
`examples/first-campaign/campaign/playtest-issues/`, captioned from the demo
report's issue titles. The build fails if an image is missing.
`AUDIENCES` in `build.py` records non-DM and split-audience kits.
`EXTRAS` includes the workspace/site templates, installer, note importers, and
first-campaign walkthrough. Update these editorial classifications when a
resource's audience or setup changes. Supporting fixtures, nested add-ons, and
internal test tools are not separate catalog entries.

Tags describe relevant capabilities, including optional ones, not availability
or access rights. "No Copilot required" marks independently usable non-AI parts.
Shared-table resources are intended for joint discussion; split DM/player kits
still require their documented repository boundaries. Individual source files
and READMEs remain the authority for setup, approval, limitations, and privacy.

For browser review, try a combined phase/audience/feature filter, a zero-result
query, reset, keyboard-only navigation, a narrow viewport, and JavaScript off.
