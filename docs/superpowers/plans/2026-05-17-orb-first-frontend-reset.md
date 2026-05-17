# Orb-First Frontend Reset Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the mounted frontend shell with a fullscreen orb-first experience based on the original Jarvis orb, while preserving the current React/Vite host for later function reattachment.

**Architecture:** Keep React as the application host. Add a focused `OrbStage` screen and replace the current feature-heavy orb with a lean renderer ported from the reference implementation, then make `App` mount only that stage in step 1.

**Tech Stack:** React 19, TypeScript, Vite, Three.js

---

## File Map
- `frontend/src/App.tsx` — thin host that mounts the orb-first stage only.
- `frontend/src/components/OrbStage.tsx` — fullscreen composition and status label.
- `frontend/src/components/Orb.tsx` — lean Three.js orb renderer with visual states.
- `frontend/src/orb-stage.css` — fullscreen layout styling for the new experience.

### Task 1: Build the Orb-Only Stage

**Files:**
- Create: `frontend/src/components/OrbStage.tsx`
- Create: `frontend/src/orb-stage.css`
- Modify: `frontend/src/App.tsx`

- [ ] **Step 1:** Add `OrbStage` with a fixed `idle` state and a fullscreen layout.
- [ ] **Step 2:** Replace the mounted `IronManShell` in `App` with `OrbStage`.
- [ ] **Step 3:** Run `npm run typecheck` from `frontend` and confirm the new composition type-checks.

### Task 2: Restore the Original Orb Language

**Files:**
- Modify: `frontend/src/components/Orb.tsx`

- [ ] **Step 1:** Replace the overloaded current orb implementation with a lean renderer based on the reference orb: particles, connection lines, electrons, state transitions, resize handling, and cleanup.
- [ ] **Step 2:** Keep the public `Orb` React component API intentionally small: `state` only.
- [ ] **Step 3:** Run `npm run typecheck` and `npm run build` from `frontend`.

### Task 3: Verify the Reset

**Files:**
- Verify only

- [ ] **Step 1:** Start the local frontend with `npm run dev`.
- [ ] **Step 2:** Open the local page in the browser and confirm only the fullscreen orb stage is visible.
- [ ] **Step 3:** Record remaining legacy files as deferred cleanup for step 2 instead of deleting them now.
