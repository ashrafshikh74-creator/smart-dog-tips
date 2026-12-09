# Bodi 3D Character Lab

An isolated browser prototype for PawTint World.

## Preview

Open the HTML file through the branch preview link in the project notes or serve this folder with a local static HTTP server. The page imports Three.js 0.170.0 and OrbitControls from jsDelivr, so internet access and WebGL are required.

## Improvements in this pass

- Refined the golden puppy silhouette, face, floppy ears, blue explorer cap, blue vest and gold medallion to better echo the original Bodi SVG.
- Replaced oval ear placeholders with beveled, sculpted floppy-ear meshes and inner-ear details.
- Added vest pocket details and paw pads, plus a descriptive accessible label for the WebGL canvas.
- Pauses the render loop while the page is hidden to avoid unnecessary background GPU work.
- Added separate eye group for blinking, articulated leg pivots, tail and ear follow-through.
- Added four selectable states: Idle, Walk, Run and Jump.
- Added camera orbit/zoom, auto-rotate, reset camera and reduced-motion support.
- Added safer resize handling and a visible renderer fallback message.
- Kept all changes isolated from production pages and deployment configuration.

## Important limitations

- This remains a procedural Three.js geometry prototype, not a production skinned rig or a GLB conversion.
- Motion is driven by grouped mesh transforms. A production pass should use a reviewed rig and optimized GLB animation clips.
- The preview loads Three.js from a CDN and requires a WebGL-capable browser.

## Review checklist

- Compare Bodi's silhouette, palette, cap, face and proportions with `assets/characters/bodi.svg`.
- Check desktop and mobile widths.
- Try all motion states, camera drag/zoom and reduced motion.
- Verify the canvas description and check for horizontal overflow at mobile width (390 px); the automated browser run captures desktop and mobile previews.
- Confirm no production page or live deployment is affected.

## License and provenance

Prototype code is authored for PawTint. Three.js is imported at runtime under its upstream MIT license. No third-party character model or texture is bundled.
