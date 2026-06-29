# Ready-to-use Color Palettes

Copy a palette's CSS variables into a template's `:root`. Each follows the
"3 main + 1 accent" rule. Backgrounds are light; accent has high luminance
contrast so the focal point pops.

> Convention reminder for finance/stock content: in Chinese context, up = red,
> down = green (opposite of US). Not relevant to most ML posters, but keep in
> mind if a figure encodes gains/losses.

---

## 1. Academic Blue (safe default, ML/CS)
```css
--bg:        #ffffff;
--ink:       #1f2937;   /* near-black body text */
--primary:   #1d4ed8;   /* deep blue — headers, banner */
--secondary: #0ea5e9;   /* sky — sub-accents, rules */
--muted:     #eef2ff;   /* light fill for boxes */
--accent:    #f97316;   /* orange — THE key number/takeaway */
```

## 2. Slate + Teal (systems / theory, calm)
```css
--bg:        #f8fafc;
--ink:       #0f172a;
--primary:   #0f766e;   /* teal */
--secondary: #334155;   /* slate */
--muted:     #e2e8f0;
--accent:    #e11d48;   /* rose — focal point */
```

## 3. Indigo + Cyan (modern, vivid teaser)
```css
--bg:        #ffffff;
--ink:       #111827;
--primary:   #4f46e5;   /* indigo */
--secondary: #06b6d4;   /* cyan */
--muted:     #eef2ff;
--accent:    #f59e0b;   /* amber */
```
Great for 16:9 teaser hero gradients: `linear-gradient(135deg,#4f46e5,#06b6d4)`.

## 4. Forest + Sand (applied / bio / NLP)
```css
--bg:        #fffdf7;
--ink:       #1c2b21;
--primary:   #166534;   /* green */
--secondary: #ca8a04;   /* gold */
--muted:     #ecfccb;
--accent:    #dc2626;   /* red — key result */
```

## 5. Mono + One Accent (minimal, very legible)
```css
--bg:        #ffffff;
--ink:       #18181b;
--primary:   #27272a;   /* near-black */
--secondary: #71717a;   /* gray */
--muted:     #f4f4f5;
--accent:    #2563eb;   /* single blue accent */
```

---

### Tips
- Use `--accent` on exactly ONE thing per view (the takeaway number/sentence).
- Section header bars: `--primary` background, white text.
- Gradients: only between `--primary` and `--secondary`, 135deg, sparingly
  (hero banner / teaser background), never behind body text.
- Keep figure colors inside the same palette so the poster reads as one system.
