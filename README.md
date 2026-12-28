# mackfink.com

Mackenzie Finklea Gaskins’s communications, storytelling, speaking, and author website. Plain, editable HTML and CSS, served through Cloudflare Workers Static Assets. There is no application runtime, build step, database, or client-side JavaScript.

## Local development

With Node.js 22+ available:

```sh
npx --yes wrangler@4.176.0 dev --local --port 8791
```

Open the printed local address. Wrangler serves clean URLs, redirects, response headers, and the custom 404 just as production does. For a quick file-only preview, `python3 -m http.server 8791 --directory public` also works, but open `about.html`, etc.; Python’s basic server does not implement the Cloudflare routing rules.

## Checks

Python 3.10+, no dependencies:

```sh
python3 scripts/check.py
```

This validates internal links and anchors, image attributes, page metadata, sitemap XML, and deployment configuration. It does not verify external sites or submit a booking.

## Content

Edit the nine HTML files in `public/` (eight main pages and a 404). Shared styling is in `public/assets/site.css`. Repeat shared navigation/footer edits across the pages. The `.html` files are served at clean paths without trailing slashes. Existing `/contact` links permanently redirect to `/connect`; `/book` redirects to `/beyond-the-halls`. Selected legacy archive routes redirect to the relevant curated page.

Content and selected images were migrated from Mackenzie’s existing Squarespace site with authenticated owner access. Optimized local WebP assets remove the production dependency on Squarespace. The private source capture, original images, and one-time authoring helpers are intentionally ignored by Git and are outside the deployed directory.

- Communications and brand storytelling are the primary focus; speaking and the book support it.
- Existing services/rates, career dates, client names, and book praise are retained or lightly edited from the source; no new client results or endorsements are invented.
- The unlinked archive informs the curated Writing page, anthropology/science-writing background, broadcast experience, and a clearly historical fiction-project description. Writing samples are new editorial summaries, not full republished articles. Superseded CV employment dates, expired events, old launch/preorder campaigns, empty placeholders, and unsupported newsletter forms are omitted.
- The Connect page preserves Mackenzie’s Koalendar booking, with an embedded calendar and a direct fallback link. LinkedIn provides a non-booking contact route. The old Squarespace form is not copied: it depends on Squarespace’s backend, and this static site never pretends to send a message.
- The calendar is third-party content. No booking was submitted during development. Any changes to booking availability, fields, or notifications belong in Koalendar.
- Google Fonts supplies DM Sans and Manrope with system-font fallbacks. All content and navigation work without JavaScript or fonts loading; the embedded third-party calendar needs JavaScript.

## Deployment

Official platform reference: [Workers Static Assets](https://developers.cloudflare.com/workers/static-assets/).

```sh
npx --yes wrangler@4.176.0 deploy
```

Authenticate Wrangler to the Cloudflare account in `wrangler.jsonc`, or supply an appropriately scoped `CLOUDFLARE_API_TOKEN` through the environment. Never commit credentials. The deployment serves **only `public/`**, attached to the apex `mackfink.com` custom domain. Keep unrelated Cloudflare domains, mail records, and tunnels unchanged.

The initial deployment uses the authenticated Cloudflare MCP direct-upload API. For subsequent changes, merge first and then deploy; no automatic production deployment is configured. With the direct-upload API, exclude `_headers` and `_redirects` from the asset manifest and pass their text as `assets.config._headers` and `assets.config._redirects` alongside `html_handling` and `not_found_handling` from the Wrangler config. No JavaScript Worker module is needed.

The `_headers` file restricts embedding, MIME sniffing, browser permissions, resource origins, and form submissions. The only allowed embedded origin is Koalendar. Static-only asset requests do not execute application code; observability is enabled for any future Worker code.
