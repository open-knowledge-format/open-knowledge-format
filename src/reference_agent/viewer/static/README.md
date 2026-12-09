# Vendored viewer assets

The viewer is shipped as a single HTML file that must open with no network
access (see `README.md`, "the `visualize` subcommand renders any OKF bundle as
a self-contained HTML visualization"). These libraries are therefore inlined
into the generated document instead of loaded from a CDN.

| File | Upstream | Version | License |
|---|---|---|---|
| `cytoscape.min.js` | https://github.com/cytoscape/cytoscape.js | 3.28.1 | MIT |
| `marked.min.js` | https://github.com/markedjs/marked | 12.0.0 | MIT |
| `purify.min.js` | https://github.com/cure53/DOMPurify | 3.1.6 | Apache-2.0 OR MPL-2.0 |

To upgrade, replace the file and update the version here. `generator.py`
refuses to inline an asset that contains `</script`, so an upgrade that
introduces that sequence fails loudly instead of emitting broken HTML.
