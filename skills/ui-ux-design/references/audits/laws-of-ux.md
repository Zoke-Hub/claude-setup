<!-- From the laws-of-ux skill. Licence: licences/laws-of-ux.txt -->
<!-- From the laws-of-ux-checklist skill. Licence: licences/laws-of-ux-checklist.txt -->
<!-- From the laws-of-ux-review skill. Licence: licences/laws-of-ux-review.txt -->

# Laws of UX — Actionable Design Companion

Apply the 30 Laws of UX (lawsofux.com) to every frontend decision with specific, code-level guidance.

## Modes

| Mode | What it does |
|------|-------------|
| 1. Design advice while building | Analyze what's being built → recommend relevant laws + code changes |
| 2. Quick pre-ship checklist | Quick 12-point pre-ship pass/fail check |
| 3. Scored review | Full audit of existing UI → score 0-60 + prioritized fixes |

## Orchestration Logic

### Route Selection

```
IF user is building new UI or the guidance in references/design/distinctive-design.md is in use:
  → Run Mode 1 (design advice while building)
IF user says "review", "audit", "check UX", or points at existing code:
  → Run Mode 3 (scored review)
IF user says "checklist", "pre-ship", "ready to ship?":
  → Run Mode 2 (quick pre-ship checklist)
```

## Reference Files

- `references/audits/laws-of-ux-ux-laws-complete.md` — All 30 laws with definitions, applications, and violation signals (load on-demand)
- `references/audits/laws-of-ux-code-patterns.md` — Component-type → law mapping table (load on-demand)

---

## Mode 1: Design Advice While Building

When the user is building UI, follow this process:

### Step 1: Detect Component Type

Read the code being written. Classify as one of:
- **Form** (inputs, validation, submission)
- **Dashboard** (metrics, charts, KPIs)
- **Navigation** (sidebar, navbar, tabs, breadcrumbs)
- **Wizard/Stepper** (multi-step flow)
- **List/Table** (data display, sorting, filtering)
- **Modal/Dialog** (overlay, confirmation)
- **Card Layout** (grid of items, feed)
- **Landing/Hero** (marketing, CTA-focused)
- **Empty/Error State** (zero data, failures)
- **Settings/Config** (toggles, preferences)

### Step 2: Surface Relevant Laws

Load `references/audits/laws-of-ux-code-patterns.md` and extract the 5-8 laws mapped to that component type.

### Step 3: Give Actionable Guidance

For each relevant law, provide:

```
**[Law Name]** — [one-line rule]
→ DO: [specific CSS/JSX pattern to implement]
→ DON'T: [common violation to avoid]
```

Keep it to 5-8 laws maximum. Don't dump all 30 — that defeats the purpose (Hick's Law applies to you too).

### Step 4: Code-Level Recommendations

Provide actual code snippets. Not theory, not vague advice. Examples:

- "Add `gap: 0.5rem` between related fields, `gap: 2rem` between sections" (Proximity)
- "Primary CTA should be `min-h-11 min-w-[120px] text-base font-semibold`" (Fitts's Law)
- "Add `transition-all duration-200` to all interactive elements" (Doherty Threshold)
- "Max 5 items in this nav group — move the rest to 'More'" (Hick's Law)

### Critical Rules

1. **Never list all 30 laws at once** — surface only what's relevant to the current component
2. **Always provide code** — if you can't write a CSS/JSX fix, the advice is too vague
3. **Violations > Suggestions** — prioritize what's wrong over what could be better
4. **Respect the user's stack** — adapt patterns to their framework (React, Vue, Tailwind, CSS modules, etc.)
5. **Don't repeat yourself** — if a law was already applied in earlier components, skip it unless there's a new violation

---

## Mode 2: Quick Pre-Ship Checklist

Fast 12-point verification before shipping frontend code. No theory, just pass/fail.

### Step 1: Read the Component

Read the target file(s). If not specified, check the most recently modified frontend file.

### Step 2: Run the 12-Point Check

For each item, verify by reading the actual code. Mark PASS or FAIL.

```markdown
# Pre-Ship UX Check: [Component Name]

| # | Check | Law | Result | Fix |
|---|-------|-----|--------|-----|
| 1 | **Primary action is the most prominent element** — largest CTA, high contrast, easy to reach | Fitts's, Von Restorff | ✅/❌ | [one-line fix if ❌] |
| 2 | **No more than 7 visible options at once** — nav items, menu choices, filter options | Hick's, Miller's | ✅/❌ | [fix] |
| 3 | **Related elements are visually grouped** — tight spacing within groups, generous between | Proximity, Common Region | ✅/❌ | [fix] |
| 4 | **Feedback within 400ms** — loading states, optimistic updates, skeleton loaders exist | Doherty Threshold | ✅/❌ | [fix] |
| 5 | **Follows platform conventions** — nav placement, form patterns, table behavior match expectations | Jakob's Law | ✅/❌ | [fix] |
| 6 | **Interactive elements have hover/focus states** — transitions on buttons, links, inputs | Aesthetic-Usability, Flow | ✅/❌ | [fix] |
| 7 | **Progress visible for multi-step flows** — stepper, progress bar, "step X of Y" | Goal-Gradient, Zeigarnik | ✅/❌ | [fix] |
| 8 | **Touch targets ≥ 44x44px** — buttons, links, toggles, checkboxes on mobile | Fitts's Law | ✅/❌ | [fix] |
| 9 | **Empty states are handled** — not blank screens, has illustration/message/CTA | Peak-End Rule | ✅/❌ | [fix] |
| 10 | **Information is chunked** — sections have headers, lists are grouped, long forms are divided | Chunking, Cognitive Load | ✅/❌ | [fix] |
| 11 | **Visual hierarchy is clear** — title > subtitle > body > caption, varying sizes and weights | Selective Attention, Prägnanz | ✅/❌ | [fix] |
| 12 | **Complexity is hidden from user** — smart defaults, advanced options tucked away | Tesler's Law, Occam's | ✅/❌ | [fix] |
```

### Step 3: Verdict

```
PASSED: [X]/12 checks
```

| Result | Verdict |
|--------|---------|
| 12/12 | **SHIP IT** — UX is solid |
| 10-11/12 | **SHIP WITH NOTES** — minor issues, can fix post-ship |
| 7-9/12 | **FIX FIRST** — address failures before merging |
| 0-6/12 | **BLOCK** — significant UX issues, needs rework |

### Step 4: Quick Fixes (if any FAIL)

For each failed check, provide a single code block with the minimum change needed:

````markdown
## Fixes

### Check #[N]: [Check name]
```[language]
// [file:line] — add/change this
[code fix]
```
````

### Rules

1. **Read the code** — don't guess, verify each check against actual source
2. **Binary results only** — PASS or FAIL, no "partial" or "maybe"
3. **One-line fixes** — if the fix takes more than 5 lines, reference the scored review (Mode 3 below)
4. **Skip N/A checks** — if it's a static component with no multi-step flow, check #7 is N/A (mark as ✅)
5. **Be fast** — this is a quick check, not a full audit. Under 2 minutes.

---

## Mode 3: Scored Review

Score existing UI code against all 30 Laws of UX and deliver prioritized, code-level fixes.

### Step 1: Read the Target

Read the component/page file(s) the user wants audited. If no file specified, ask which file or component to review.

### Step 2: Score Each Law

Load `references/audits/laws-of-ux-ux-laws-complete.md`.

For each of the 30 laws, score:

| Score | Meaning |
|-------|---------|
| **2** | Compliant — law is properly applied |
| **1** | Partial — some application but incomplete or inconsistent |
| **0** | Violation — law is broken or not addressed where it should be |
| **—** | N/A — law doesn't apply to this component type |

**Maximum score: 60** (all 30 laws fully compliant)

### Step 3: Classify Findings

Group all non-compliant laws into severity tiers:

**CRITICAL (score 0, high-impact laws):**
Laws that directly cause usability failures:
- Fitts's Law (unreachable/tiny targets)
- Doherty Threshold (no loading feedback)
- Hick's Law (overwhelming choices)
- Cognitive Load (too much at once)
- Jakob's Law (breaks conventions)

**WARNING (score 0-1, medium-impact laws):**
Laws that degrade experience:
- Proximity, Common Region, Similarity (grouping issues)
- Miller's Law, Chunking (information overload)
- Goal-Gradient, Zeigarnik (missing progress)
- Von Restorff (nothing stands out)

**SUGGESTION (score 1, polish laws):**
Laws that improve quality:
- Aesthetic-Usability (visual polish)
- Peak-End Rule (celebration states)
- Flow (minor interruptions)
- Parkinson's Law (time cues)

### Step 4: Generate Report

Output this exact format:

````markdown
# UX Audit: [Component/Page Name]

**Score: [X]/60** | **Grade: [A/B/C/D/F]**

| Grade | Range |
|-------|-------|
| A | 50-60 |
| B | 40-49 |
| C | 30-39 |
| D | 20-29 |
| F | 0-19 |

## Critical Issues ([count])

### [Law Name] — Score: 0/2
**Problem:** [What's wrong, referencing specific lines]
**Fix:**
```[language]
// Before (line XX)
[current code]

// After
[fixed code]
```

## Warnings ([count])

### [Law Name] — Score: [0-1]/2
**Problem:** [description]
**Fix:** [code change]

## Suggestions ([count])

### [Law Name] — Score: 1/2
**Improve:** [description]
**Code:** [enhancement]

## Compliant ([count])
[List of laws scoring 2/2 — no action needed]

## N/A ([count])
[List of laws not applicable to this component]
````

### Step 5: Prioritized Action Plan

After the report, provide a numbered action plan:

```markdown
## Action Plan (do in this order)

1. **[Critical fix]** — [1-line description] → [file:line]
2. **[Critical fix]** — [1-line description] → [file:line]
3. **[Warning fix]** — [1-line description] → [file:line]
...
```

### Rules

1. **Always read the actual code** — never score based on assumptions
2. **Every violation needs a code fix** — no fix = not a real finding
3. **Be honest about N/A** — don't force-apply laws that don't fit
4. **Reference specific lines** — `file.tsx:42` not "somewhere in the component"
5. **Score consistently** — same violation in two components gets same score
