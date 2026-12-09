# Bodi 3D Character Lab

An isolated browser prototype for PawTint World.

## Preview

Open the HTML file through the branch preview link in the project notes or serve this folder with a local static HTTP server. The page imports Three.js 0.170.0 and OrbitControls from jsDelivr, so internet access and WebGL are required.

## Improvements in this pass

- Refined the golden puppy silhouette, face, floppy ears, blue explorer cap, blue vest and gold medallion to better echo the original Bodi SVG.
- Replaced oval ear placeholders with beveled, sculpted floppy-ear meshes and inner-ear details.
- Added vest pocket details and paw pads, plus a descriptive accessible label for the WebGL canvas.
- Pauses the render loop while the page is hidden to avoid unnecessary background GPU work.
- Built a four-leg articulated mesh hierarchy with hip, knee and ankle pivots; walk/run gaits animate the joint chain with lift and follow-through.
- Added browser-test instrumentation so QA verifies four valid leg chains and actual pivot movement, not only button state changes.
- Added in-browser binary GLB export with named `Idle`, `Walk`, `Run` and `Jump` animation clips; Playwright verifies the download is a valid non-empty GLB container and preserves it as a CI artifact alongside desktop/mobile screenshots.
- Added separate eye group for blinking, tail and ear follow-through.
- Added four selectable states: Idle, Walk, Run and Jump.
- Added camera orbit/zoom, auto-rotate, reset camera and reduced-motion support.
- Added safer resize handling and a visible renderer fallback message.
- Kept all changes isolated from production pages and deployment configuration.

## Important limitations

- The exported GLB contains separate articulated mesh nodes and animation clips. It is not yet a single skinned mesh with production skin weights; that remains a separate modeling/rigging quality pass.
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
