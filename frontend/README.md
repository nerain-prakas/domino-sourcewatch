# Domino SourceWatch

A warm editorial landing page connected to the existing SourceWatch dashboard and workspace.

## Run locally

```sh
npm install
npm run dev
```

Open the local Vite URL. The landing page is at `/`; use an **Explore SourceWatch** button to open `/dashboard`. That route loads the preserved original dashboard and workspace from `src/legacy/app.js` and `src/legacy/styles.css` in an isolated frame, with a link back to the landing page.

## Verify

```sh
npm test
npm run build
```

The landing artwork uses Three.js and React Three Fiber. Dashboard content and its existing interactions come from the project’s original client side app.
