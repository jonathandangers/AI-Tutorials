# Practical AI Workflows

Static site for GitHub Pages. Page bodies live in `src/`; run `python3 build.py` to rebuild the pages at the repo root.

- Add a page: create `src/<path>.html`, add one line to `PAGES` in `build.py`, rebuild.
- Shared styles: `assets/site.css`. Small script for the phone menu and copy buttons: `assets/site.js`.
- Demo videos: put the MP4 in `assets/` and link it with `<a class="demo-btn" href="{{pre}}assets/<file>.mp4" data-title="...">`, as in `src/core/ways-to-use.html`. The link opens the video in a player over the page.
- Writing style: see `VOICE.md`.
- Retiring a page: remove it from `PAGES` and add the old path to `REDIRECTS` in `build.py`. The Resident AI Elective site links into this one and shares its stylesheet.
