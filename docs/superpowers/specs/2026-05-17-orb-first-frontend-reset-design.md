# Orb-First Frontend Reset Design

## Goal
Rebuild the frontend around the original `ethanplusai/jarvis` orb as the only visible surface in step 1, while keeping the current React/Vite shell available so product functions can be reattached in step 2.

## Current State
The current frontend boots into `IronManShell`, which mixes the orb with chat, HUD chrome, dashboards, and many auxiliary surfaces. The reference project uses a fullscreen Three.js particle orb with simple visual states (`idle`, `listening`, `thinking`, `speaking`) and only minimal surrounding UI.

## Chosen Approach
Use the existing React app as the host, but replace the visible shell with a dedicated fullscreen `OrbStage` that ports the reference orb behavior into the current codebase. This keeps Electron, Vite, TypeScript, backend integration points, and future function reattachment intact while removing the overloaded presentation layer from step 1.

## Architecture
- `App` becomes a thin host for the new orb-first screen.
- `OrbStage` owns the fullscreen layout and minimal status presentation.
- The orb renderer is simplified back toward the reference implementation: particle cloud, connection lines, electrons, and state-driven animation.
- Existing dashboard shells and pages remain in the repository during step 1 but are no longer mounted.
- Step 2 can attach voice, chat, and other functions back into the new shell through explicit composition instead of inheriting the old HUD by default.

## User Experience
- On launch, the app opens to a dark fullscreen surface with the orb as the sole focal point.
- No dashboard chrome, no sidebar, no boot page, and no extra panels appear in step 1.
- The orb remains stateful so later functions can drive it without another rewrite.

## Error Handling
- If WebGL fails or rendering cannot initialize, the stage should fail visibly instead of leaving a blank screen.
- State changes should degrade safely to `idle` if no live backend signal is present yet.

## Testing
- Add render-level tests for the new host composition: the app should mount the orb-first stage and should no longer mount the legacy shell.
- Run TypeScript checks and a production build after the reset.
- Manually verify the local frontend in the browser once the new stage is mounted.

## Deferred to Step 2
- Reattaching chat, voice, sidebar navigation, dashboards, and workflow pages.
- Deleting unused legacy frontend files after we know which functions return.
- Redesigning the orb beyond the original visual language.
