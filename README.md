# Qatar, hour by hour

An interactive satellite travel map of Qatar: 32 places sorted by the best time of day to see them, a trip planner, a stamp passport, an arrival flight and two small games. In English, Arabic, Hindi, Malayalam and French.

## Run it

Open `index.html` in a browser. There is no build step, server or internet connection needed.

## Publish it

Upload the whole folder and keep its structure. For GitHub Pages: **Settings → Pages → Deploy from a branch → `main` / root**.

The link preview picture (`og:image` in `index.html`) needs a full web address. Update it if the site is not at `https://vijilvpillai.net/beautifulqatar/`.

## Files

| Path | What it is |
| --- | --- |
| `index.html` | Page structure |
| `css/site.css` | Styles |
| `js/app.js` | Places, translations, map, flight and games |
| `js/three.min.js` | 3D library (three.js r128) |
| `js/city3d.js` | 3D buildings, landmarks, airport, roads, traffic and palms, for the flight and the Doha map |
| `js/sky3d.js` | Sky and clouds for the flight |
| `js/flight3d.js` | The aircraft |
| `js/cockpit.js` | Flight-deck screens |
| `js/sites3d.js` | 3D viewer for the places: light through the day, moving people and boats, quality matched to the device |
| `js/sites/` | The 32 places and The Torch as 3D models, loaded one at a time when opened |
| `blender/` | Blender scripts that build the models, and [the sources for their sizes](blender/SOURCES.md). Not needed on the website |
| `js/map/city.js` | Building outlines from OpenStreetMap (ODbL) |
| `js/map/ground.js` | Roads, runways and airport outlines from OpenStreetMap (ODbL) |
| `js/map/` | Satellite images, stored as scripts so the map also works from a double-click |
| `img/`, `fonts/` | Photos, icons and fonts |
| `img/qatar.jpg`, `img/doha.jpg` | Flat maps, used when the browser has no WebGL |

## Change a 3D model

The models are written as Python in `blender/sites*.py`. With Blender 5 installed, rebuild one or more by name (or `all`):

```
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/build.py -- souq mia
```

## Photorealistic stills

`blender/photoreal.py` turns the same places into Cycles scenes: rounded and uneven geometry, layered procedural materials, physical sun and sky, AgX colour. Results go to `blender/renders/`. The website does not use them.

```
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/photoreal.py -- souq --samples 160
```

Use `all` for every place, `--save folder` to keep the scenes as `.blend` files, `--hour dusk` for evening light.

`blender/human.py` does the people. Open it in Blender's Text Editor and press Run to give a character in your own scene realistic skin, wet eyes and portrait lighting; or render the site's people:

```
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/human.py -- man woman guest
```

On a computer with 8 GB of memory, render one place at a time.

## Credits and licences

See [CREDITS.txt](CREDITS.txt), which must stay with the site. The satellite imagery is CC BY-NC-SA 4.0: **non-commercial use only**.
