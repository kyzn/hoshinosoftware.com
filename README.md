# hoshinosoftware.com

GitHub Pages from `docs/`; a push to main is live within a minute or two.

## App page conventions

Each app lives at `docs/<app>/`, with one folder per language (`en/`, `tr/`, `ja/`, …) and an
`index.html` that redirects.

- **Language strip labels:** two-letter capital codes for Latin-script languages (`EN`, `TR`,
  `DE`, `FR`, `ES`, `IT`, `PT`), native names for other scripts (`日本語`, `한국어`, `简体中文`,
  `繁體中文`, `العربية`). Codes in a foreign script read as noise to those readers. Turkish was
  `Türkçe` on 6 apps and `TR` on 2 until 2026-10-17; all `TR` now.
- **Default language** (the redirect in `docs/<app>/index.html`): the app's main market.
  Turkish-first apps (Müşahit Sayacı, Plaka) always open `tr/`; the rest open `en/`, except Fold
  Angle, which follows the browser language. English is one tap away in the strip.
- **Keep `#section` links working:** redirect with a script that forwards the hash
  (`#support`, `#legal`, …), not `<meta http-equiv="refresh">`, which drops it. Bubble Level
  still uses the meta refresh.
- **Renamed apps keep their old folder** as forwarding pages (script that keeps the hash,
  `noindex`, canonical to the new page), because the old URLs live on in shipped app binaries
  and App Store listings. Not in the homepage catalog, so agentmeta and the sitemap skip them.
  `phototriager/` → `photoresizer/` (2026-12-31).
- **App Store links point at a language folder** (`/plaka/en/#legal`), never at the redirect,
  so a listing never lands in the wrong language when a default changes.

## Agent / search metadata

`tools/agentmeta.py docs` rewrites the `<!-- agent-meta -->` block in each app page's `<head>`
(description from the intro paragraph, canonical, hreflang, JSON-LD) and regenerates
`sitemap.xml`, `robots.txt` and `llms.txt`. Never hand-edit those three files or that block.

- **Runs automatically:** the pre-commit hook in `tools/hooks/` runs it whenever a commit touches
  `docs/`. If it changed anything, the commit stops; review with `git diff docs`, `git add`, commit
  again. On a fresh clone, turn the hook on with `git config core.hooksPath tools/hooks`.
  Skip once with `git commit --no-verify`.
- **New app:** add its card to the homepage catalog (`docs/index.html`) first. The script only
  knows apps listed there, and takes the platform (iOS / watchOS / macOS) from the card's section.
- **New language:** just add the `docs/<app>/<lang>/` folder; hreflang and sitemap pick it up.
- **Descriptions** come from the first `<p>` in `.product-heading`, so keep that paragraph a good
  plain summary.
- **Homepage icons** keep `alt=""` on purpose (the name sits next to them). Bing Webmaster flags it
  as "alt attribute missing"; ignore that one.

## Search engine accounts

- **Bing Webmaster Tools** (also covers Yahoo, DuckDuckGo, Ecosia): verified by
  `docs/BingSiteAuth.xml`. Keep that file online, or verification lapses.
- **Google Search Console** (also covers Yahoo! JAPAN): Domain property, verified by the
  `google-site-verification` TXT record at Namecheap. Keep it, and keep the SPF TXT record next to it.
- Sitemap `https://hoshinosoftware.com/sitemap.xml` is submitted to both; they re-fetch it
  themselves, no resubmitting.
- After a big change, URL Inspection → test the live URL → Request indexing speeds things up.
  The default view shows the last crawled copy, not the live page.
