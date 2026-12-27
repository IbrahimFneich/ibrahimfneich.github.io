# ibrahimfneich.github.io

My personal website: who I am, and a page for each project I have built.

Live at https://ibrahimfneich.github.io/

## How it is made

Plain HTML and CSS, no framework. One Python script writes every page from one content file.

| File | What it holds |
|:--|:--|
| `site.json` | All the words: about me, the projects, the version and its release notes |
| `build.py` | Writes `index.html`, `404.html` and `work/<slug>/index.html` from `site.json` |
| `assets/site.css` | The look |
| `assets/shots/` | Project screenshots |

## Change something

1. Edit `site.json`.
2. Run `python3 build.py`.
3. Commit `site.json` together with the pages it rewrote.

`python3 build.py --check` fails when the content breaks a rule (a missing picture, a version without its note) or when the pages on disk are older than `site.json`.

## Add a project

1. Put its screenshots in `assets/shots/` (1200 x 750 for desktop, 780 x 1520 for a phone).
2. Add an entry to `projects` in `site.json`.
3. Raise `version` and add a line to `notes`.
4. Run `python3 build.py`.

## See it locally

```
python3 -m http.server 8130
```

Then open http://localhost:8130/
