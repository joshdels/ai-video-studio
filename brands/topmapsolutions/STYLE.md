# TopMap Solutions — brand style reference

The real TopMap Solutions brand: **warm browns + cream, with an orange accent**,
on a **light** background — not a dark deck. Captured from their own promo frames
(`style-ref-intro.png`, `style-ref-frame.jpg`) and logo (`logo-mark.png`,
`logo-appicon.png`). Use `brands/topmapsolutions.json` as the preset.

## Palette
| role | hex | use |
|------|-----|-----|
| primary (dark brown) | `#4A3524` | logo, bold headings |
| muted (mid brown)    | `#6E4F37` | secondary text, shapes |
| tan                  | `#C9B48F` | logo bar, soft fills |
| accent (orange)      | `#E0892B` | the one highlight — dot, underline, active word |
| background (cream)   | `#F2EDE3` | card / frame background |
| text (near-black)    | `#2A1E14` | body on cream |

## Frame look (match the promo frames)
- **Light cream background** with a **faint line-art cadastral map** watermark.
- **Logo mark** + "TOPMAP SOLUTIONS" wordmark near the top; **tagline** under it:
  *"Smarter Land Records. Faster and Accurate Decisions."*
- **Big, bold, UPPERCASE brown headline**, centered. One idea per frame.
- **Website footer**: `www.topmapsolutions.com`, centered, small.
- Orange is a single accent — a dot/underline/active word, never a wash.

## Copy
Plain language, no surveyor jargon (avoid "tie points / bearings / PIN /
equal-area / vicinity"). Say "find a lot", "draw boundaries", "split lots",
"location maps". Tagline and CTA come from the brand preset.

## Logo
A squeegee/level "T": three stacked bars (dark → mid brown → tan) over a vertical
handle ending in an orange dot. Rendered as SVG in Remotion (`src/Logo.tsx`), so
it scales cleanly and needs no transparent PNG.
