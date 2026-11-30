# Website

The project's landing page, published to GitHub Pages by
[`.github/workflows/website.yml`](../.github/workflows/website.yml) on every
push to `main` that touches it. It's plain HTML and CSS with no build step.

Its look follows the app: the same greys, accent, radius and fonts (see
`apps/desktop/src/ui/style.rs`), a title bar of bordered tabs, and the
status bar's indicator dots. The layout (a narrow column of icon-led groups)
follows [razza.io](https://razza.io/).

The workflow adds `logo.svg` from the repository root, the Nunito Sans fonts
from `apps/desktop/assets/fonts/` and the icons from
`lib/icons/assets/`, so those aren't duplicated here. Icons are drawn as CSS
masks (`<span class="icon" style="--icon: url(icons/…)">`), so they take the
text colour like they do in the app.

Console text is set in [Commit Mono](https://commitmono.com/) 1.143, which
only the website uses, so it lives here in `fonts/` with its licence (SIL
OFL 1.1).

The Apple logo and Tux in Get it are from [Simple Icons](https://simpleicons.org/)
16.39.0 (CC0), and live in `icons/`. Simple Icons has no Microsoft logos, so
the Windows tile uses the app's own `key_windows.svg`. The logos are the
brands' trademarks, shown only to say which platform each download is for.

The Get it section's `{{release-…}}` placeholders are filled from the newest
release, pre-releases included, by `scripts/website-release.py`. It asks
GitHub through `gh`, and the workflow reruns whenever a release is published.

To preview locally, run `just website-serve` (staged into `_site/` the same
way, served on port 8000; needs `gh` signed in). It serves a copy, so rerun it
after editing.

The screenshots are the app's `website` and `website-light` review
snapshots, which show the containerdesk mock's desktop as the remote frame.
Render them headlessly:

```sh
SNAPSHOT_DIR=/some/dir cargo test -p server-remote render_review_snapshots -- --ignored
```

then copy `website-wgpu.png` and `website-light-wgpu.png` over
`screenshot-dark.png` and `screenshot-light.png`.

Keep the protocol list and status in step with the README when a protocol's
status changes.
