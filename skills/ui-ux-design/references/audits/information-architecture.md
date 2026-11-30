<!-- From the information-architecture-audit skill. Licence: licences/information-architecture-audit.txt -->

# Information Architecture Audit

Use this to **evaluate or design the information architecture (IA)** of a website, app, or digital product: how content is structured, grouped, labeled, navigated, and searched so users can find and understand what they need.

IA is the structural backbone of UX. It differs from broader UX or UI work by focusing on the **structure of information and the cognitive effort needed to move through it**. It rests on the classic four-system model (Rosenfeld, Morville & Arango): **organization, labeling, navigation, and search**, informed by users, content, and context.

Combine with `references/audits/nielsen.md` (recognition vs. recall, consistency) and `references/audits/cognitive-walkthrough.md` (task-level findability), and follow with `references/design/design-review.md` for visual treatment of navigation.

## Inputs Required

- **product_description**: Purpose, audience, main tasks, platforms (web, mobile, both) [REQUIRED]
- **structure_artifacts**: Sitemap, navigation menus, URL list, screenshots, wireframes, or live URL [REQUIRED for audits; omit when designing from scratch]
- **content_inventory**: List of pages/content types with metadata, owners, traffic [OPTIONAL]
- **user_research**: Personas, interviews, survey results, search queries, analytics (top pages, bounce, site-search terms) [OPTIONAL]
- **top_tasks**: The 5–10 things users most need to do or find [OPTIONAL, infer and state assumptions if missing]
- **mode**: `audit` (evaluate existing IA), `design` (propose new IA), or `both` [OPTIONAL, default `audit`]
- **constraints**: CMS limits, legacy URLs, SEO, regulatory content, localization [OPTIONAL]

## Core Concepts

**Four systems** (evaluated in every audit):

| System | Question it answers |
|--------|--------------------|
| Organization | How is content grouped and ordered? |
| Labeling | What are things called? Are names clear and consistent? |
| Navigation | How do people move through the structure and know where they are? |
| Search | How do people query directly and refine results? |

**Eight IA principles** used as evaluation lenses: Objects, Choice, Disclosure, Exemplars, Front Doors, Multiple Classification, Navigation-Centered, Growth.

Definitions, organization schemes, structure types, and navigation patterns are in
**`references/audits/information-architecture-ia-principles-and-systems.md`**.

## Procedure

Work through seven steps. In `audit` mode, evaluate and score; in `design` mode, produce the proposed artifact for each step. Detailed checklists, scoring rubrics, and templates are in
**`references/audits/information-architecture-audit-procedure.md`** — read the section for the step you are on.

| Step | Focus | Est. |
|------|-------|------|
| 1. Context & Users | Goals, audience, top tasks, devices, entry points; gaps in research | 10 min |
| 2. Content Inventory & Audit | What exists; accuracy, redundancy, ownership, performance; ROT (redundant/outdated/trivial) | 20 min |
| 3. Organization & Structure | Schemes (topic, task, audience, alphabetical, chronological, geographic), hierarchy breadth/depth, structure type | 20 min |
| 4. Labeling | Consistency, clarity, convention; jargon; label-to-content match | 15 min |
| 5. Navigation | Global, local, contextual, utility, breadcrumbs, footer; wayfinding; mobile patterns | 20 min |
| 6. Search & Filtering | Findability of search, relevance, synonyms, zero-results, facets | 15 min |
| 7. Validation Plan & Report | Card sorting, tree testing, first-click tests; prioritized findings | 20 min |

For each step: record evidence, rate the area 1–5, and note the IA principle(s) violated or satisfied.

### Severity Scale

| Level | Meaning |
|-------|---------|
| 4 Critical | Users cannot reach key content or complete a top task |
| 3 Major | Frequent detours, wrong turns, or abandonment |
| 2 Minor | Friction or inconsistency with workarounds |
| 1 Cosmetic | Polish; fix when convenient |

## Output Format

Deliver a report with: executive summary and IA health score; per-system ratings (organization, labeling, navigation, search); principle-by-principle assessment; content inventory findings; prioritized issues with severity, evidence, and recommendation; proposed sitemap or navigation changes (text tree); a validation plan (card sort, tree test tasks, success targets); and a phased roadmap. The copy-ready template, sitemap notation, and tree-test task format are in
**`references/audits/information-architecture-report-template.md`**.

## Best Practices

- Prioritize user goals and mental models over the organization chart
- Limit top-level choices (roughly 5–7 primary categories as a starting point, validated with users — not a hard rule)
- Prefer broad-and-shallow over narrow-and-deep, but avoid overwhelming menus
- Use identical terms for identical things everywhere; avoid internal jargon
- Offer more than one route to content (browse, search, related links) without duplicating chaos
- Assume users land on any page: every page needs context, breadcrumbs, and a way onward
- Design for growth: pick structures that absorb new content without a rebuild
- Evidence over opinion: recommend card sorting and tree testing when findings rest on assumptions
- Evaluate on mobile: menus, depth, and search behave differently on small screens

## Limitations

This is a simulated expert evaluation. Without analytics, search logs, or user data, findings about mental models are hypotheses; validate them with real users (card sorting, tree testing, usability tests) before restructuring.

## References

- Rosenfeld, Morville & Arango, *Information Architecture: For the Web and Beyond* (4th ed., O'Reilly)
- Justinmind, [Information Architecture: Complete UX Design Guide](https://www.justinmind.com/es/wireframe/arquitectura-de-la-informacion-ux-guide)
- Nielsen Norman Group: card sorting, tree testing, navigation, and IA articles
- Dan Brown, *Eight Principles of Information Architecture* (the principles used above)
