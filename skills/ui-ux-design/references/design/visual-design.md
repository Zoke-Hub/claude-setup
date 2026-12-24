<!-- From the refactoring-ui skill. Licence: licences/refactoring-ui.txt -->

# Refactoring UI Design System

## Core Philosophy

Design decisions should be made with intention, not decoration. Every visual choice—color, size, spacing, weight—communicates hierarchy and guides the user's attention. Start with too much whitespace, then remove it. Start with less contrast, then add it where needed.

Before writing any CSS, answer: **what should this feel like?** A financial dashboard and a children's learning app demand completely different visual treatments. Its parts move from strategic thinking (personality, color theory, layout strategy) down to tactical execution (spacing values, shadow syntax, animation timing).

## The parts

| For | Open |
| --- | --- |
| The numbers and patterns while writing CSS: hierarchy, type, spacing, layout, small screens, shadows, icons, empty states, forms, focus | [visual-design-rules.md](visual-design-rules.md) |
| No look decided yet: personality, layout by content, density, navigation, avoiding a templated look, card, button and table variations | [visual-design-direction.md](visual-design-direction.md) |
| Building a palette, contrast, dark mode | [visual-design-colour.md](visual-design-colour.md) |
| Writing the page's copy | [visual-design-copy.md](visual-design-copy.md) |

---

## Design Audit Checklist

Use this to review any interface:

### Personality & Intent
- [ ] Has the design personality been consciously chosen (not defaulted)?
- [ ] Does the color palette match the product's domain and audience?
- [ ] Could someone identify what kind of product this is from the design alone?
- [ ] Does this look like it was designed with intent, or assembled from defaults?
- [ ] Would someone guess an AI generated this? If yes, what's the most generic element?

### Copy
- [ ] Read aloud—does it sound like a person, or like a model trying to sound polished?
- [ ] More than one em-dash per paragraph? Replace with commas or periods.
- [ ] Any "It's not just X, it's Y" / "Whether you're X or Y" / "From X to Y" constructions? Cut or rewrite.
- [ ] Empty intensifiers ("truly," "seamlessly," "incredibly") and clichés ("game-changer," "cutting-edge") removed?
- [ ] Does sentence length vary, or is everything the same medium length?
- [ ] Do CTAs use real verbs ("See pricing") instead of marketing verbs ("Unlock potential")?

### Hierarchy
- [ ] Can you identify the primary action in 2 seconds?
- [ ] Is there clear visual distinction between primary, secondary, and tertiary elements?
- [ ] Are labels de-emphasized relative to values?

### Typography
- [ ] Using a consistent type scale (no arbitrary sizes)?
- [ ] Line length constrained to 45-75 characters?
- [ ] Headings tighter, body text more relaxed line-height?

### Color
- [ ] No pure black (#000) or pure white (#fff) in the UI?
- [ ] Grays have subtle color tint (warm or cool)?
- [ ] All text passes WCAG AA contrast (4.5:1 body, 3:1 large)?

### Spacing
- [ ] Using a consistent spacing scale?
- [ ] Related items grouped tightly, sections separated clearly?
- [ ] Generous padding on cards and sections?

### Components
- [ ] Are components styled for their specific context, not generically?
- [ ] Do card, button, and nav styles vary based on where they appear?

### Responsive
- [ ] Works on 320px screens?
- [ ] Touch targets at least 44x44px on mobile?
- [ ] Typography scales appropriately?

### Accessibility
- [ ] All interactive elements have visible focus states?
- [ ] Not relying on color alone to convey meaning?
- [ ] Semantic HTML structure?

---

## Quick Reference: Common Mistakes

1. **Too many font sizes** — Stick to your scale
2. **Not enough contrast** between hierarchy levels
3. **Cramped spacing** — When in doubt, add more
4. **Pure black text** — Use dark gray instead
5. **Border-heavy design** — Try spacing and background colors instead
6. **Inconsistent spacing** — Use your scale religiously
7. **Desktop-first thinking** — Start mobile, enhance up
8. **Arbitrary values** — Every number should come from a system
9. **Removing focus outlines** — Replace, don't remove
10. **Over-animating** — Subtle > flashy
11. **Defaulting to purple/blue gradients** — Pick colors based on domain and audience
12. **Same card style everywhere** — Vary components by context
13. **Picking colors without purpose** — Use color theory, not defaults
14. **SaaS template for everything** — Match layout to content type
15. **Choosing layout before understanding content** — Content drives layout, not the other way around
