# Portfolio Site Guide

How the site is built, and how to add projects, media and photos.

## How the page is built

The site has two pages:

- `index.html`: the engineering projects page.
- `photography.html`: the photo gallery (see [Photography](#photography) below).

Both use the styles in `assets/css/site.css`. Tailwind, three.js and the fonts load from CDNs. Both pages have their own copy of the top bar, so if you change a link in one, change it in the other too.

`index.html` has three parts:

1. **Fixed HTML**: header, hero, About and Contact. Edit these directly in the HTML.
2. **The `PROJECTS` list** (inside the `<script>`, after the `PROJECT CONFIGURATION` comment): one entry per project. This is the part you'll edit most.
3. **Code that builds the project cards** (`renderProjects()`): it reads `PROJECTS` and creates each project's card, gallery, thumbnails and specs table. You normally don't need to touch it.

## Adding a project

Copy an existing entry in `PROJECTS` and change the fields:

```js
{
  id: "project-03",              // unique; also the #anchor link
  number: "03",
  title: "Line-Following Robot",
  year: "2027",
  category: "Robotics",          // must match a filter button exactly
  tags: ["STM32", "PID"],
  repoUrl: "https://github.com/Wil1oe/...",   // one "Repo" button
  // or, for several buttons, use repos instead of repoUrl:
  // repos: [ { label: "Firmware", url: "..." }, { label: "Web UI", url: "..." } ],
  overview: "Short plain-text summary.",
  makeDescription: "How it was built.",
  specs: [ { label: "MCU", value: "STM32F4" } ],
  media: [ /* at least one item */ ]
},
```

Some parts of the page aren't generated from this list, so update them by hand at the same time:

- **Hero shortcut cards** (the "Quick Project Jump Index" comment): copy one `<a href="#project-0X">` block and point it at the new `id`.
- **Filter buttons** (`id="filter-bar"`): change `All (2)` to the new count. If you use a new category such as "Electronics", add a button with `data-filter="Electronics"` that matches the category spelling exactly.

Things that will break a project:

- An empty `media` list, or a missing `tags` or `specs` field, stops the card from rendering.
- The text fields are inserted as plain text, so type characters directly (`'`, `—`, `&`). HTML entities like `&rsquo;` will show up literally, and links or bold won't work.

## Adding media

Put files in `assets/<project-name>/` and reference them by relative path. Paths are case-sensitive on GitHub Pages.

| Type | Example | Notes |
|---|---|---|
| Image | `{ type: "image", src: "assets/x/a.png", alt: "...", caption: "..." }` | Fills the frame and is cropped to 16:9. Add `fit: "contain"` to show the whole image on white, which suits drawings and schematics. With `fit: "contain"`, add `background: "#14171c"` to fill the space around the image with another colour, such as the image's own edge colour for a dark screenshot. |
| GIF or looping clip | `{ type: "animated", src: "assets/x/spin.mp4", caption: "..." }` | GIF/WebP shows as an image. MP4/WebM/MOV plays muted on a loop. |
| Video with controls | `{ type: "video", src: "assets/x/demo.mp4", caption: "..." }` | Add `autoplay: true` to make it a muted loop instead. |
| 3D model | `{ type: "model3d", modelUrl: "assets/x/part.glb", animate: true, caption: "..." }` | Scaled and centred automatically, with outlines added. Any animations in the GLB play. |
| Placeholder | add `placeholder: true` to an image or video slide | Shows a grid box with the file path, for media you haven't made yet. |
| Title card | `{ type: "titlecard", kicker: "...", title: "...", subtitle: "...", stats: [ { label: "...", value: "..." } ], images: ["a.jpg", "b.jpg", "c.jpg"], caption: "..." }` | Built in the page: text on the left and up to 4 overlapping screenshots on the right. Its look is set by the `.titlecard` styles in `site.css`. |

The first item in `media` is the slide that shows first. Captions appear in the bar under the gallery. Thumbnails are made automatically: real images show a small preview, and other types show a label like "3D 1" or "VID 2". With only one item, the gallery has no arrows. With a mouse, the arrows show only while the pointer is over the media.

## Previewing and publishing

- **Preview locally with the preview server.** If you open the files directly (`file://`), the 3D model can't load and the photography page can't find its photos. Run this, then open http://localhost:8000:

  ```bash
  cd ~/Documents/portfolio && python3 tools/preview.py
  ```

- **Publish:**

  ```bash
  cd ~/Documents/portfolio && git add -A && git commit -m "Add project 03" && git push
  ```

  The live site (https://wil1oe.github.io) updates a minute or two after the push.
- **File sizes:** GitHub rejects files over 100 MB and warns over 50 MB. Compress videos before adding them.

## Photography

The photography page builds itself from the folders in `assets/photography/`:

```
assets/photography/
  01-landscape/        → "Landscape"
    img_0346.jpg
    thumbs/img_0346.jpg   (made by the prep script)
  02-aviation/         → "Aviation"
  ...
```

- **Each folder is a type.** The folder name becomes the type's title: dashes and underscores turn into spaces and each word is capitalised. A leading number (`01-`, `02-`) sets the order and isn't shown. Without numbers, types are listed alphabetically.
- **Photos inside a folder** are shown in filename order. `.jpg`, `.jpeg`, `.png`, `.webp`, `.avif` and `.gif` are picked up.
- **Each type has its own link**, such as `/photography#landscape`.
- **Empty folders don't show up**, because git doesn't store empty folders.

### Adding photos

1. Export or copy your photos into a type folder. To create a new type, make a new folder.
2. Run the prep script:

   ```bash
   cd ~/Documents/portfolio && python3 tools/prep-photos.py
   ```

   It rotates each photo the right way up and shrinks it to 2400 px on the long edge. It saves it as a JPEG, makes a small grid thumbnail in `thumbs/`, and removes all metadata, including GPS location. It **replaces the files in place**, so keep your full-size originals somewhere else. Photos that are already done are skipped, so it's safe to run again.
3. Preview with `python3 tools/preview.py`, then commit and push.

To remove a photo, delete it and run the prep script again, which also deletes its thumbnail. To rename a type, rename its folder.

If you skip the prep script, photos still show up, but full-size camera files will make the page very slow and may be too big for GitHub.

### How the automatic list works

A browser can't list the files in a folder on GitHub Pages. Instead, `photography.json` is a small Jekyll template. Every time you push, GitHub Pages builds the site and turns it into a list of every file under `assets/photography/`. The page reads that list. `tools/preview.py` makes the same list on your computer. `_config.yml` keeps `tools/` and this guide out of the published site.

If photos don't appear after a push, check the repo's **Actions** tab for a failed "pages build and deployment" run.

## Changing colours

The site uses the same warm paper palette as the Coil Winder Web UI. Every colour is a CSS variable in `:root` at the top of `assets/css/site.css`, with a comment naming its role (page background, panel, inset, lines, text, muted text, button, button border, accent, and so on).

The first seven variables are also set by the `PALETTES` entry in `index.html`'s script, which also sets the 3D scene background and grid, so change both. The "CS" logo in the header of both pages and `favicon.svg` have the colours written in directly, so change those too. The photography lightbox background is in `photography.html`'s `<style>`.
