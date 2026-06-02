# Deploy fnotax.com to Cloudflare Pages

Domain `fnotax.com` is registered (expires 2027-06-02) but no site is deployed yet. This is a one-time setup; future deploys are automatic on `git push` if you connect a repo, or one command if you use direct upload.

---

## Option A: Direct upload via Wrangler CLI (fastest, no git required)

### One-time setup
```bash
# 1. Install Wrangler globally (or use npx)
npm install -g wrangler

# 2. Authenticate with Cloudflare (opens browser)
wrangler login

# 3. From the project root, create a Pages project
cd /Users/charan/Desktop/fnotax_audit/fnovault-site
wrangler pages project create fnotax --production-branch=main
```

### Every deploy after that
```bash
cd /Users/charan/Desktop/fnotax_audit/fnovault-site
npm run build
wrangler pages deploy dist --project-name=fnotax --branch=main
```

Wrangler will print a `*.pages.dev` URL when done — e.g. `https://fnotax.pages.dev`. Test the site there first, then attach the custom domain.

---

## Option B: Git-connected (recommended if you have a GitHub repo)

The project isn't a git repo yet (`fatal: not a git repository`). If you want auto-deploys on push, initialize and push to GitHub first:

```bash
cd /Users/charan/Desktop/fnotax_audit/fnovault-site
git init
git add .
git commit -m "initial commit: fnotax site"
# Create empty repo on github.com first, then:
git remote add origin https://github.com/YOUR-USER/fnotax-site.git
git branch -M main
git push -u origin main
```

Then in Cloudflare dashboard:
1. Workers & Pages → Create application → Pages → Connect to Git
2. Pick the repo
3. Build settings:
   - Framework preset: **Astro**
   - Build command: `npm run build`
   - Build output directory: `dist`
   - Root directory: leave blank (or `/` if it asks)
4. Save and Deploy

Every `git push` triggers a new deploy automatically.

---

## Attach the custom domain (after either option)

1. Cloudflare Dashboard → Workers & Pages → **fnotax** project → Custom domains → Set up a custom domain
2. Enter `fnotax.com` → Continue
3. Cloudflare will tell you to update DNS. Since your domain is registered elsewhere (the screenshot shows a registrar dashboard, not Cloudflare), you have two paths:

### Path 1: Move DNS to Cloudflare (recommended — enables HTTPS, redirects, headers)
1. In Cloudflare Dashboard → Add Site → enter `fnotax.com` → Free plan
2. Cloudflare will give you 2 nameservers like `xxx.ns.cloudflare.com`
3. Log in to your current registrar (the one in your screenshot) → DNS / Nameservers → replace existing nameservers with the 2 Cloudflare ones
4. Wait 15 min – 24 hr for nameserver propagation
5. Once Cloudflare confirms the site is "Active", go back to Pages → Custom domains → click **Activate**

### Path 2: Keep DNS at current registrar (more manual)
1. Cloudflare Pages will tell you to add a CNAME record:
   - Name: `@` (or `fnotax.com`)
   - Value: `fnotax.pages.dev`
2. Also add for www:
   - Name: `www`
   - Value: `fnotax.pages.dev`
3. Add these at your registrar's DNS settings
4. Wait for DNS propagation, then activate in Pages

Path 1 is strongly recommended — it gives you HTTPS automatically, applies the `_headers` and `_redirects` files we set up, and you get Cloudflare's CDN.

---

## After deploy is live: verify and submit to indexers

```bash
# 1. Verify the IndexNow key file is reachable
curl -s https://fnotax.com/62ea413d168d4309aaca7bc511580f46.txt
# Expected output: 62ea413d168d4309aaca7bc511580f46

# 2. Verify sitemap is reachable
curl -sI https://fnotax.com/sitemap-index.xml
# Expected: HTTP/2 200

# 3. Submit all 209 URLs to IndexNow (Bing, Yandex, Naver pickup)
cd /Users/charan/Desktop/fnotax_audit/fnovault-site
node scripts/submit-indexnow.mjs
# Expected: status=200 or 202, ok=true

# 4. Ping Google + Bing sitemap directly
curl "https://www.google.com/ping?sitemap=https://fnotax.com/sitemap-index.xml"
curl "https://www.bing.com/ping?sitemap=https://fnotax.com/sitemap-index.xml"
```

### One-time Google Search Console setup (not optional for indexing)
1. https://search.google.com/search-console → Add property → Domain → `fnotax.com`
2. Verify by adding the TXT record Google shows you (paste into Cloudflare DNS)
3. Once verified: Sitemaps → Add `https://fnotax.com/sitemap-index.xml`
4. URL Inspection tool → paste your homepage URL → Request Indexing (do this for 4 hubs + homepage to seed crawler)

### One-time Bing Webmaster Tools setup
1. https://www.bing.com/webmasters → Sign in → Add Site → `https://fnotax.com`
2. Verify (TXT record or HTML file)
3. Submit sitemap: `https://fnotax.com/sitemap-index.xml`
4. IndexNow tab → confirm key is detected (it will fetch the key file automatically)

---

## Why nothing was indexing before

The domain resolved (registrar parking page) but no actual web server was deployed at the apex. IndexNow returned `403 SiteVerificationNotCompleted` because it couldn't fetch the verification key file. Search engines similarly couldn't crawl pages that didn't exist on a live host.

Once the Pages deploy completes and the custom domain is attached, the key file becomes reachable, IndexNow verification passes, and the 194 article URLs + 15 static pages start surfacing to indexers within hours to days.
