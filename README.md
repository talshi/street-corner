# Street Corner

A small first-person prototype of Dizengoff and Frishman in Tel Aviv. Walk around the intersection and switch between two starting views. It is a hand-built approximation, not a photo survey or navigation tool. No missions, traffic simulation, indoor spaces or scoring.

## Play

Open the GitHub Pages link in this repository's sidebar, or open `docs/index.html` directly in a recent browser with WebGL 2. No install or account is needed to play.

- **Desktop:** WASD or arrow keys to walk. Click the scene to lock the pointer, or drag without locking it. Press Esc to release the pointer.
- **Phone:** move with the on-screen joystick and drag the scene to look around.
- **Change view:** press 1 or 2, or tap the view button.

## Develop

Use Node.js 22 or newer and npm. From the repository root:

```sh
cd source
npm ci
npm run build
npm test
```

The build writes `docs/index.html`. Commit it together with changes to its source. The browser check uses local Chrome at `/usr/bin/google-chrome`; set `CHROME` if it is installed elsewhere. It covers desktop movement, both starting views, touch emulation and collision checks. Physical phones have not been tested.

Pages uses **Settings > Pages > Deploy from a branch > main > /docs**. Once enabled, changes to `main` deploy automatically. `.nojekyll` keeps the static files as built. Use an English pull request to `main` for follow-up changes.

## Map data and credits

See [credits](docs/credits.html) for attribution, the map data download, and architectural references. `source/osm-input.xml.gz` is the OpenStreetMap extract reduced to the attributes used by the exporter. `docs/osm-scene.json` is the processed ODbL dataset. To reproduce that dataset:

```sh
cd source
python -m pip install shapely==2.1.2
python export-map.py
npm run build
```

Three.js is MIT-licensed; its [own license](source/THREE-LICENSE.txt) is included here and in the built HTML. The ODbL notice applies to the map data, not to the game's code or art.
