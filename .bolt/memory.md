# Project memory

## Product intent & audience

- MenuFlow: QR Menu SaaS (Django templates, not Next.js). Roles: platform super-admin, restaurant owners; diners view public menu at `/menu/<restaurant-slug>/`.
- Migrated project; standing directive is to **continue, not rebuild** — preserve files, URLs, models, auth, working functionality; minimal diffs; token-efficient batches.
- Being upgraded into a premium international SaaS (Stripe/Linear/Framer/Vercel inspiration). Priority order preserved: functionality → i18n → translated content → premium design. i18n is complete platform-wide.

## Brand personality & voice

- Premium, elegant, sophisticated restaurant aesthetic for public menu; clean modern SaaS tone for admin/owner panels; international product feel.

## Visual design & UX direction

- Brand palette (user-specified, applied by remapping existing Tailwind tokens): primary #167D83, secondary #20A39E, dark #172A2B, bg #F7F9F8, surface #FFFFFF, text #182526, muted #788687, border #E7ECEB, success #16A36A, warning #E5A23B, error #DC5B5B. Fonts: Inter/Manrope/Plus Jakarta Sans; serif **Fraunces** for public menu headings. Lucide icons consistently. Legacy gold accents fully replaced with brand teal.
- Avoid: generic Bootstrap look, excessive rounded cards, clutter, unnecessary gradients, repetitive layouts. Prefer subtle shadows, consistent radii, smooth transitions.
- Admin/owner: Django templates + Tailwind CDN, sidebar-shell layout. Admin dashboard and owner pages (categories/products, forms, settings, QR page) share the polished teal styling — done.
- Public menu (modernized, app-like; distinct from dashboards):
  - Dish cards in a responsive grid (two columns on wider phones), consistent 4:3 photos, floating price chip on image, soft rings/shadows, lift-and-zoom hover.
  - Category pills: white-with-teal style, active pill filled brand teal; scroll-spy.
  - Product modal: native-feeling **bottom sheet with drag handle on mobile**; centered dialog on desktop; X/backdrop/Escape close.
  - Hero with blurred cover backdrop, logo/monogram, glassy contact card; client-side live search with no-results state; skeleton shimmer; back-to-top; mobile-first. Single-category filtering preserved.
- Language switcher: globe/Languages icon dropdown with 🇦🇿/🇬🇧/🇷🇺 flags + checkmark; `<details>`-based; present in site nav, both dashboards, customer QR menu.
- Beautiful empty state when a restaurant has no menu.

## Decisions, constraints & rationale

- Stack: Django 5.2, SQLite, Pillow + qrcode. Apps: `accounts`, `restaurants`, `menus`, `dashboard`. Models: Restaurant, Profile, Category, MenuItem — slug auto-dedup, tenant-isolation guards.
- i18n: AZ default, EN + RU. Localized model fields (AZ/EN/RU) with fallback via `display_name`; all templates `{% trans %}`-wrapped; gettext-wrapped flash messages/titles; zero untranslated catalog strings. Watch `{% load i18n %}` placement after `{% extends %}`.
- **Catalog-corruption lesson:** regex edits to `.po` files orphaned `msgstr` entries and broke compilation. Edit carefully or regenerate via `makemessages`; run `compilemessages` after edits; validate translated content semantically.
- Security posture (test-verified): tenant isolation → 404 cross-tenant, POST + CSRF for state changes, per-restaurant QR slugs. Production: env-required secret key, HSTS/SSL redirect, security headers, HttpOnly cookies; no hardcoded secrets anywhere (including demo creds — keep them out of memory).
- Subscription expiry sweep flips `paid` → `expired` on page loads. 2 MB image upload limit with friendly validation.
- Tests: ~30 passing; run after each major change. Note: sandbox once lacked Django/pip — a menu redesign was verified via template syntax checks only, pending a visual check. Demo restaurant seeded with realistic menu + food photography.
- Smallest possible diff; no destructive migrations; never claim a feature works without testing.

## Open questions & assumptions

- Menu redesign (grid cards, bottom-sheet modal, teal pills) not yet verified by tests or user visual review.
- Database-driven landing content (pricing plan names, FAQ entries) awaits admin AZ/RU content; manual sweep optional.
- Image content-type validation (beyond size) proposed as future work.
- Tailwind CDN should become a compiled build for production.
- Production deploy strategy undiscussed; migrations must run before launch. Env vars: `DJANGO_DEBUG`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, optional `DJANGO_HSTS_SECONDS`, `DJANGO_SECURE_SSL_REDIRECT`.
- Product variations/ingredients/allergens not in models — modal shows image, description, price only. Dynamic per-restaurant theming possible but unconfirmed.
- Expiry check runs on page loads, not cron — may need a scheduled task at scale.
- `restaurants/views.py` stub unused; empty test stubs may remain.
- Optional dashboard modal/form micro-interactions remain unexplored.