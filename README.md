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
| `js/map/city.js` | Building outlines from OpenStreetMap (ODbL) |
| `js/map/ground.js` | Roads, runways and airport outlines from OpenStreetMap (ODbL) |
| `js/map/` | Satellite images, stored as scripts so the map also works from a double-click |
| `img/`, `fonts/` | Photos, icons and fonts |
| `img/qatar.jpg`, `img/doha.jpg` | Flat maps, used when the browser has no WebGL |

## Credits and licences

See [CREDITS.txt](CREDITS.txt), which must stay with the site. The satellite imagery is CC BY-NC-SA 4.0: **non-commercial use only**.
