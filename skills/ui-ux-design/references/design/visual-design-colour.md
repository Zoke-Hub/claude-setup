<!-- From the refactoring-ui skill. Licence: licences/refactoring-ui.txt -->

# Visual design: colour and dark mode

Part of `visual-design.md` (its core idea, checklist and common mistakes).

## Color Theory & Psychology

The existing Color section below covers *how* to build palettes with HSL and manage shades. This section covers *which* colors to choose and *why*.

### Color Wheel Fundamentals

Colors divide into warm and cool:

- **Warm side** (red, orange, yellow): These colors advance—they feel closer, more energetic, more urgent. Use them for elements that need attention.
- **Cool side** (blue, green, purple): These recede—they feel farther, calmer, more stable. Use them for backgrounds, containers, and trust signals.

This warm/cool dynamic is a fundamental tool. A dashboard with a cool blue background and warm orange alert badges creates natural visual hierarchy through color temperature alone.

### Color Harmony Schemes

How you combine colors determines the overall feel:

**Analogous** (adjacent hues on the wheel, e.g., blue + blue-green + green):
Cohesive and calm. Low internal contrast. Best for interfaces that should feel unified and serene—content apps, healthcare, meditation. Risk: can feel monotonous without a neutral or accent to break it up.

**Complementary** (opposite hues, e.g., blue + orange):
High energy and contrast. Best for elements that need to pop—CTAs against their background, marketing pages, attention-grabbing moments. Risk: can feel harsh if both colors are at full saturation. Mute one side.

**Split-complementary** (one hue + the two hues adjacent to its complement):
Vibrant but more balanced than straight complementary. Best for designs that need variety without chaos. Gives you a clear primary with two supporting accents.

**Triadic** (three equidistant hues, e.g., red + yellow + blue):
Vibrant and balanced. Best for playful, creative apps. Use with restraint—one dominant, two as accents at lower saturation. Full-strength triadic is overwhelming.

For most product interfaces, **analogous with one complementary accent** is the safest and most professional starting point.

### Color Psychology by Hue

Each hue carries associations. Use these as starting points, then adjust for your specific domain and audience:

**Blue**: Trust, stability, calm, professionalism. The most universally safe choice—which is also why it's overused. Finance, healthcare, enterprise, social media. If you reach for blue, make sure it's because it fits, not because it's default.

**Green**: Growth, health, money, nature, success. Fintech, wellness, sustainability, positive states. Pairs well with blue for trust + growth.

**Red**: Urgency, energy, passion, danger. Food and restaurant apps, entertainment, sale CTAs, error states. Use sparingly in interfaces—a little red goes far. As a primary color, it's intense; as an accent, it's powerful.

**Purple**: Luxury, creativity, mystery, spirituality. Beauty, premium products, creative tools. **Note: AI massively overuses purple/violet as a default.** Only reach for purple if the domain genuinely calls for it.

**Orange**: Warmth, enthusiasm, friendliness, affordability. Social apps, education, CTAs, construction/energy. Less aggressive than red, more energetic than yellow. Underused in product design.

**Yellow**: Optimism, attention, caution, warmth. Best as a highlight or accent—difficult as a primary color because of readability on white backgrounds. Works well for warnings, badges, and drawing focus.

**Neutrals** (grays, off-whites, near-blacks): Sophistication, content-first design. Photography portfolios, editorial sites, developer tools. Letting the content be the color is itself a design choice—and often the most elegant one.

### Cultural Context

Color associations vary by culture. Consider your audience:

- White: purity and cleanliness (Western) vs mourning (parts of East Asia)
- Red: danger and stopping (Western) vs luck and prosperity (Chinese, Indian)
- Green: nature and go (Western) vs Islam (Middle East)
- Yellow: happiness (Western) vs mourning (parts of Latin America)

For global products, lean on blues and greens (most universally positive) and test assumptions with your target audience.

### Saturation as a Design Lever

Saturation is the most underused tool for escaping generic AI design:

- **High saturation**: Energetic, playful, youthful, attention-grabbing. Use for consumer apps, children's products, marketing pages.
- **Low/muted saturation**: Sophisticated, calm, mature, professional. Use for enterprise, healthcare, finance, content-focused apps.
- **The muted palette trick**: Take any hue and reduce saturation by 20-40%. The result instantly looks more intentional and designed. Most AI-generated UIs use fully saturated colors—muting them is the single fastest way to escape the "AI look."
- **Mixed saturation strategy**: Muted base palette for backgrounds and containers, one saturated accent color for primary actions and key data. This creates focus without visual noise.

```css
/* AI default: fully saturated, feels generic */
--primary: hsl(250, 90%, 55%);

/* Muted: same hue, instantly more sophisticated */
--primary: hsl(250, 45%, 50%);

/* Even more restrained: works for enterprise/formal */
--primary: hsl(250, 30%, 45%);
```

### The Palette Decision Tree

1. **Determine personality** (from Design Personality section) → this sets your saturation range
2. **Pick dominant hue** based on color psychology and what your domain needs to communicate
3. **Choose harmony scheme** based on how much variety you need (analogous for calm, split-complementary for energy)
4. **Set saturation** to match personality (formal/reserved = muted, casual/expressive = vivid)
5. **Build the full palette** using the HSL shade-building mechanics in the Color section below

---

## Color

### Building a Color Palette

Every color needs a full range of shades (typically 9-10):
- **50-100**: Backgrounds, subtle fills
- **200-300**: Borders, disabled states
- **400-500**: Icons, secondary text
- **600-700**: Primary text, buttons
- **800-900**: Headings, high-emphasis text

### Defining Colors with HSL

HSL (Hue, Saturation, Lightness) is more intuitive for building palettes:

```css
/* Base color */
--primary-600: hsl(220, 65%, 50%);

/* Lighter (increase lightness, slightly decrease saturation) */
--primary-100: hsl(220, 60%, 95%);

/* Darker (decrease lightness, can increase saturation slightly) */
--primary-800: hsl(220, 70%, 30%);
```

Key insight: **perceived brightness changes with hue**. Yellow appears brighter than blue at the same lightness. Adjust accordingly.

### Color for UI States

- **Hover**: Darken by one shade (500 → 600) or reduce lightness by 5-10%
- **Active/Pressed**: Darken another shade (600 → 700)
- **Disabled**: Reduce saturation significantly, increase lightness
- **Focus**: Use a ring/outline, don't change the element's color

### Grays Aren't Truly Gray

Add a hint of color to your grays for warmth or coolness:
- **Warm grays**: Add a touch of yellow/orange (better for friendly, approachable UIs)
- **Cool grays**: Add a touch of blue (better for professional, technical UIs)

```css
/* Cool gray (slight blue) */
--gray-600: hsl(215, 15%, 40%);

/* Warm gray (slight yellow) */
--gray-600: hsl(40, 10%, 40%);
```

### Accessible Color Contrast

- **Body text**: Minimum 4.5:1 contrast ratio (WCAG AA)
- **Large text (18px+ bold or 24px+)**: Minimum 3:1
- **UI components**: Minimum 3:1 against adjacent colors
- **Don't rely on color alone**: Use icons, text, or patterns alongside

### Don't Use Pure Black

Pure black (#000) feels harsh and unnatural. Use a very dark gray instead:

```css
/* Too harsh */
color: #000;

/* Better - dark but not absolute */
color: #1a1a1a; /* or hsl(0, 0%, 10%) */
```

---

## Dark Mode Design

Dark mode isn't just inverting colors. It requires a different approach:

### Reduce Contrast, Not Invert

- **Don't use pure white text** on dark backgrounds—it's too harsh. Use `gray-100` or `gray-200`
- **Don't use pure black backgrounds**—use `gray-900` or `gray-950` (e.g., `#0f172a`)
- **Reduce elevation shadows**—they're less visible on dark; use subtle borders or lighter backgrounds instead

### Color Adjustments

```css
/* Light mode */
--bg-primary: #ffffff;
--text-primary: #111827;    /* gray-900 */
--text-secondary: #6b7280;  /* gray-500 */

/* Dark mode - not just inverted */
--bg-primary: #0f172a;      /* slate-900 */
--text-primary: #f1f5f9;    /* slate-100 */
--text-secondary: #94a3b8;  /* slate-400 */
```

### Saturation Shifts

Colors appear more vibrant on dark backgrounds. **Reduce saturation** slightly for primary colors in dark mode to avoid overwhelming the user.

### Surface Hierarchy

Use lighter surfaces (not shadows) to indicate elevation:
- **Base**: `bg-gray-900`
- **Raised card**: `bg-gray-800`
- **Modal/dropdown**: `bg-gray-700`
