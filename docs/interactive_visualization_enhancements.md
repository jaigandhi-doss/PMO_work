# Interactive Visualization Enhancements

## Layout Persistence
- Layout state (node coordinates plus viewport position/zoom) is persisted in `localStorage` using an organization-specific key.
- Auto-save triggers after node drag or zoom finishes; manual **Save Layout** button forces persistence.
- If `localStorage` is unavailable, the header shows "Layout controls unavailable" and disables save/reset actions.

## Reset Behaviour
- **Reset Layout** clears any stored positions, rebuilds the vis.js dataset from the baseline payload, and re-enables physics until stabilization completes.
- After stabilization, physics disables again to prevent long-term drift; auto-saving resumes once stabilization finishes.

## Keyboard Shortcuts
- `H`: Hide the currently selected node(s) and incident edges.
- `Shift+H`: Hide the entire connected component of the selection via breadth-first traversal.
- `Esc`: Restore all hidden nodes and edges, clear selection, and reset highlighting.
- `?`: Toggle the floating help box that lists these shortcuts.

## Status Messaging
- Toast notifications confirm auto-saves, manual saves, resets, and unsupported storage conditions.
- The layout status indicator in the header reports **Layout not saved**, **Layout saved**, or **Layout controls unavailable** depending on persistence state.
