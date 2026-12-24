# Brand — Xtel

## Accent

| Field | Value |
|------|-------|
| Default accent | `#EA1E77` |
| Legacy constant | `#E91E78` |

## Typography

- Title font: Special Elite (`special_elite.ttf`)

## Rules

- Prefer Telegram theme keys at draw time; brand pink is the default accent only.
- Dark/light, RTL/LTR must work without exception.

## Icon
Rounded square, solid pink #E91E78 background, white stylized paper-plane/X. Apply to all mipmap densities, notification icon, round icon. Never use official Telegram logo.

## Wordmark Xtel
Cap X full height. "tel" at ~half X height, aligned to X baseline. Font: Special Elite (fetched at build time from Google Fonts, Apache 2.0, path in CI: TMessagesProj/src/main/res/font/special_elite.ttf). Slab/typewriter serif. Shown in top bar (always), splash, and login.

## Splash
Paper-plane icon in pink #E91E78. Smooth fade + scale animation for icon and Xtel wordmark. No blue Telegram splash flash.

## Ghost mode glyph
Active: ghost silhouette with pink eyes (#E91E78). Inactive: ghost with black eyes (#000000). Shown in top bar when active. Toggles in 3-dot menu and Xtel Settings.

## Settings accent icons (M7)
Same silhouette. Palettes: gold, bronze, purple (exact hex finalized in M7).

## Accent color
Primary #E91E78 replaces Telegram blue across the UI. Legacy #EA1E77 retained; prefer #E91E78.

## Header layout
Xtel wordmark always visible top-left, slightly right. Hamburger (3 lines) lowered to align baseline with search and 3-dot icons. Search must not overlap hamburger. 3-dot menu additions: Proxy, Ghost Mode.

## Message context menu (Plus Messenger style)
Long-press adds: Reply, Copy, Copy selection of text, Copy Link, Forward, Forward without quoting, Pin, Translate. No duplicates with official menu.

## Forward destination sheet
Slides up from bottom. Top row: QUOTE / TEXT / EDIT toggles. Search "Send to...". Folder tabs. Grid of destination avatars with names.
