# TANGFPGA website

Buildless GitHub Pages site at https://retrodojo-co.github.io/TANGFPGA/.

The Pages workflow publishes this directory when its files change on `main`.
GitHub Settings → Pages → Build and deployment must use **GitHub Actions**.

Edit `index.html` for the homepage. Blog posts live in `blog/`; link new posts
from the homepage. Styles and assets use relative paths for project-site hosting.

Preview from the repository root with `python3 -m http.server 8000 --directory site`.
No package installation or build step is required.
