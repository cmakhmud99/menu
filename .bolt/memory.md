# Project memory

## Product intent & audience

- MenuFlow: QR Menu SaaS (Django templates, not Next.js). Roles: platform super-admin, restaurant owners; diners view public menu at `/menu/<restaurant-slug>/`.
- Migrated project; standing directive is to **continue, not rebuild** — preserve files, URLs, models, auth, working functionality; minimal diffs; token-efficient batches.
- Being upgraded into a premium international SaaS (Stripe/Linear/Framer/Vercel inspiration). Priority order preserved: functionality → i18n → translated content → premium design. i18n is now complete platform-wide.

## Brand personality & voice

- Premium, elegant, sophisticated restaurant aesthetic for public menu; clean modern SaaS tone for admin/owner panels; international product feel.

## Visual design & UX direction

- Brand palette (user-specified, applied by remapping existing Tailwind tokens): primary #167D83, secondary #20A39E, dark #172A2B, bg #F7F9F8, surface #FFFFFF, text #182526, muted #788687, border #E7ECEB, success #16A36A, warning #E5A23B, error #DC5B5B. Fonts: Inter/Manrope/Plus Jakarta Sans; serif **Fraunces** for public menu headings. Lucide icons consistently.
- Avoid: generic Bootstrap look, excessive rounded cards, clutter, unnecessary gradients, repetitive layouts. Prefer subtle shadows, consistent radii, smooth transitions.
- Admin/owner: Django templates + Tailwind CDN, sidebar-shell layout. Admin dashboard done: dark teal premium sidebar (blurred mobile overlay), refined stat cards, localized tables/filters/empty states. Owner pages (categories/products lists with search/filters/status badges/reorder, forms, restaurant settings, QR page) now share the same teal styling and are considered polished.
- Public menu (magazine-style, distinct from dashboards): hero with blurred cover backdrop, logo/monogram, glassy contact card, sticky pill category nav with scroll-spy, dish cards with lazy photos + hover zoom, dish modal (X/backdrop/Escape close), client-side live search with no-results empty state, skeleton shimmer, back-to-top, mobile-first. Single-category filtering preserved.
- Language switcher: globe/Languages icon dropdown with 🇦🇿/🇬🇧/🇷🇺 flags + checkmark; present in site nav, both dashboards, customer QR menu; `<details>`-based.
- Beautiful empty state when a restaurant has no menu.

## Decisions, constraints & rationale

- Stack: Django 5.2, SQLite, Pillow + qrcode. Apps: `accounts`, `restaurants`, `menus`, `dashboard`. Models: Restaurant, Profile, Category, MenuItem — slug auto-dedup, tenant-isolation guards.
- i18n (complete): AZ default, EN + RU via Django i18n + locale middleware. Localized model fields (AZ/EN/RU) for categories, menu items, restaurant name; missing translations fall back to AZ/base via computed `display_name` fields. All templates (landing, dashboards, owner panel, auth, QR menu) wrapped in `{% trans %}`; view flash messages and page titles gettext-wrapped; catalogs compile with zero untranslated strings. Watch `{% load i18n %}` placement after `{% extends %}`.
- Public menu language switcher persists per user while navigating.
- **Catalog-corruption lesson:** regex edits to `.po` files orphaned `msgstr` entries and broke compilation. Edit carefully or regenerate via `makemessages`; run `compilemessages` after edits. Validate translated content semantically, not just presence.
- Security posture (test-verified): tenant isolation → 404 on cross-tenant, POST + CSRF for state changes, per-restaurant QR slugs. Production: env-required secret key, HSTS/SSL redirect, security headers, HttpOnly cookies; no hardcoded secrets anywhere (including demo creds — keep them out of memory).
- Subscription expiry sweep flips `paid` → `expired` past `subscription_end` on page loads. 2 MB image upload limit with friendly validation.
- Tests: 30 passing; run after each major change. Demo restaurant seeded with realistic menu + food photography. Template base outputs both `body` and `content` blocks.
- Smallest possible diff; no destructive migrations; never claim a feature works without testing.

## Open questions & assumptions

- Database-driven landing content (pricing plan names, FAQ entries) needs admins to fill AZ/RU fields — interface is ready; manual content sweep optional.
- Image content-type validation (beyond size) proposed as future work.
- Tailwind CDN should eventually become a compiled build for production performance.
- Production deploy strategy undiscussed; migrations must run before launch. Env vars: `DJANGO_DEBUG`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, optional `DJANGO_HSTS_SECONDS`, `DJANGO_SECURE_SSL_REDIRECT`.
- Product variations/ingredients/allergens not in models — modal shows image, description, price only. Dynamic per-restaurant theming possible but unconfirmed.
- Expiry check runs on page loads, not cron — may need a scheduled task at scale.
- `restaurants/views.py` stub unused; empty test stubs may remain.
- Optional dashboard modal/form micro-interactions remain unexplored.