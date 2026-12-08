# Bodi 3D Character Lab

An isolated browser prototype for PawTint World.

## Preview

Open `bodi-3d-character-lab.html` from this branch using GitHub Pages preview or a local static HTTP server. The page imports Three.js 0.170.0 and OrbitControls from jsDelivr, so an internet connection is required.

## Included

- Procedural cartoon puppy inspired by PawTint's existing Bodi SVG mascot.
- Four interactive motion states: Idle, Walk, Run and Jump.
- Orbit camera controls, zoom, auto-rotate toggle and camera reset.
- Responsive layout and reduced-motion option; also detects the operating-system preference.
- No changes to existing production pages, assets, package dependencies or deployment configuration.

## Important limitations

- This is a geometry-based visual prototype, not a production-ready skinned character or a GLB conversion.
- Motion is driven by grouped mesh transforms. A production pass should replace or augment this with a proper rig, reviewed animation clips and optimized GLB assets.
- The model is intentionally self-contained so the concept can be reviewed before creating or commissioning final 3D assets.
- Three.js is loaded from a CDN; the preview will show a fallback message if WebGL or the CDN is unavailable.

## Review checklist

- Compare Bodi's silhouette, palette, cap, face and proportions with `assets/characters/bodi.svg`.
- Check the preview at desktop and mobile widths.
- Try all four motion states, camera drag/zoom and reduced motion.
- Confirm that no production page or live deployment is affected.

## License and provenance

The prototype code is authored for PawTint. Three.js is imported at runtime under its upstream MIT license. No third-party character model or texture is bundled.
