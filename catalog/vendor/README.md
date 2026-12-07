# Vendored catalog styling

[`primer.css`](primer.css) is a trimmed, locally served Primer stylesheet used
by the resource catalog. [`PRIMER-LICENSE.txt`](PRIMER-LICENSE.txt) retains
its third-party license. The catalog does not fetch this CSS from a CDN.

## First steps

Read the [catalog guide](../README.md) and edit the catalog's own
[`styles.css`](../styles.css) rather than editing the generated vendor file
directly. If the required Primer tokens or pinned versions change, install the
catalog's pinned dependencies and regenerate with `python3 catalog/vendor_primer.py`
from the library root; review and retain the license.
