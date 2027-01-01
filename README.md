# ibrahimfneich.github.io

My personal website: who I am, and a page for each project I have built.

Live at https://ibrahimfneich.github.io/

## How it is made

Plain HTML, CSS and JavaScript, no framework and no library. One Python script writes every page from one content file.

| File | What it holds |
|:--|:--|
| `site.json` | All the words: about me, the tour, the projects, the version and its release notes |
| `build.py` | Writes every page from `site.json`: home, `about/`, `work/`, `work/<slug>/`, `contact/` and `404.html` |
| `assets/site.css` | The look |
| `assets/site.js` | The motion: the sky dust, the head, the icons, the sliding pages, the scrolling window. Also the search, the tour and the Live tab |
| `assets/face.webp` | My avatar without its eyes. The eyes are drawn by `build.py`, so they can follow the pointer and blink |
| `assets/sky.webp` | The sky behind every page |
| `assets/shots/` | Project screenshots |
| `favicon-32.png`, `favicon-192.png`, `apple-touch-icon.png` | The tab icon: my avatar's head with a thin pale edge, and the same on sky blue for a phone's home screen |
| `assets/icons/` | One drawn icon for each project, written by `tools/make_icons.py` |
| `tools/` | The scripts that made `face.webp`, `sky.webp`, the tab icons and the project icons, and `check_site.py`, which tries the site in a hidden browser |

Every page works without JavaScript. With it, links inside the site load in place, so pages slide and the head travels between them.

## Change something

1. Edit `site.json`.
2. Run `python3 build.py`.
3. Commit `site.json` together with the pages it rewrote.

`python3 build.py --check` fails when the content breaks a rule (a missing picture, a version without its note, home icons that overlap) or when the pages on disk are older than `site.json`.

## Add a project

1. Put its screenshots in `assets/shots/` (1200 x 750 for desktop, 585 x 1140 for a phone).
   If a screenshot shows a photograph by someone else, add `"photos"` to the project: `by` lists each photographer with the licence, and `list` is an https link to where the sources are listed. The page then names them under its pictures.
2. Add an entry to `projects` in `site.json`, with an `icon`: one or two letters and two colours. They show until the project has a drawn icon: add its drawing to `tools/make_icons.py` and run it.
3. Raise `version` and add a line to `notes`.
4. Run `python3 build.py`.

The home page shows exactly eight things: the projects marked `"home": true` and one folder for each series. To show a new project there, take the mark off another. Where they sit is the `LAYOUTS` table at the top of `build.py`.

## Series

A series is a set of projects shown together: a window on the Work page, a folder on the home page, and a line such as "Directors · 2 of 5" on each of its pages. `series` in `site.json` lists them. A project joins one with `"series": "<id>"` and `"series_name"`, its short name inside the window. Its place is its order in `projects`. A project in a series is not marked `"home"`: its folder stands on the home page instead.

## Search, the tour and the Live tab

All three need JavaScript. Without it their buttons are not shown, and the Live tab is a plain link to the project.

- **Search** reads `site.json` the first time it opens, so a new project can be found as soon as it is added. It needs nothing else.
- **The tour** says the lines of `tour` in `site.json`, in order. Each stop has `at` and `say`. `at` is `"me"` (the head), `"contact"` (the button in the top bar), the slug of a project marked `"home"`, or the id of a series. A stop cannot be one of the two icons in the bottom row of the home page: the caption stands there. `build.py --check` refuses both mistakes. There is no tour on a phone.
- **The Live tab** is written for every project whose first link is on this site. A project that runs elsewhere keeps three tabs, because another site may refuse to be shown inside a frame.

## Check it

```
python3 build.py --check        # the content and the pages on disk
python3 tools/check_site.py     # search, the tour and the Live tab, in a hidden Chrome (about two minutes)
```

`check_site.py` serves the folder itself and needs Google Chrome. Add `search`, `tour`, `live` or `rules` to run one group.

## Remake the pictures

```
python3 tools/make_face.py <avatar-cutout.png> face.png     # needs numpy and Pillow
python3 tools/make_sky.py sky.png 31
python3 tools/make_icon.py <avatar-cutout.png> .             # writes the three icon files here
python3 tools/make_icons.py                                  # draws every project icon into assets/icons/
```

Then turn each into WebP (`cwebp -q 92 -alpha_q 100` for the face, `cwebp -q 78` for the sky). If the avatar changes, the eye shapes in `build.py` (`EYE_L`, `EYE_R` and the circles after them) have to be redrawn to match it.

## See it locally

```
python3 -m http.server 8130
```

Then open http://localhost:8130/
