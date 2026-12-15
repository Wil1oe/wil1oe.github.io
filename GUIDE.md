# Portfolio Site Guide

How the page is built, and how to add projects and media.

## How the page is built

Everything is in one file, `index.html`. There's no build step. Tailwind, three.js and the fonts load from CDNs. It has three parts:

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
  repoUrl: "https://github.com/Wil1oe/...",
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
| Image | `{ type: "image", src: "assets/x/a.png", alt: "...", caption: "..." }` | Fills the frame and is cropped to 16:9. Add `fit: "contain"` to show the whole image on white, which suits drawings and schematics. |
| GIF or looping clip | `{ type: "animated", src: "assets/x/spin.mp4", caption: "..." }` | GIF/WebP shows as an image. MP4/WebM/MOV plays muted on a loop. |
| Video with controls | `{ type: "video", src: "assets/x/demo.mp4", caption: "..." }` | Add `autoplay: true` to make it a muted loop instead. |
| 3D model | `{ type: "model3d", modelUrl: "assets/x/part.glb", animate: true, caption: "..." }` | Scaled and centred automatically, with outlines added. Any animations in the GLB play. |
| Placeholder | add `placeholder: true` to an image or video slide | Shows a grid box with the file path, for media you haven't made yet. |

The first item in `media` is the slide that shows first. Captions appear in the bar under the gallery. Thumbnails are made automatically: real images show a small preview, and other types show a label like "3D 1" or "VID 2".

## Previewing and publishing

- **Preview locally with a server.** If you open the file directly (`file://`), the 3D model can't load and its slide quietly disappears. Run this, then open http://localhost:8000:

  ```bash
  cd ~/Documents/portfolio && python3 -m http.server 8000
  ```

- **Publish:**

  ```bash
  cd ~/Documents/portfolio && git add -A && git commit -m "Add project 03" && git push
  ```

  The live site (https://wil1oe.github.io) updates a minute or two after the push.
- **File sizes:** GitHub rejects files over 100 MB and warns over 50 MB. Compress videos before adding them.

## Changing colours

The colours are set in two places that need to match: the `:root` CSS variables at the top of the `<style>` block, and the `PALETTES` entry in the script, which also sets the 3D scene background and grid. The "CS" logo in the header and `favicon.svg` have the colours written in directly, so change those too.
