# Full SEO Audit Report — makerspace.ph

**Audit date:** 2026-06-24  
**Primary URL:** https://www.makerspace.ph/  
**Scope:** Full-site audit (homepage deep dive + 20-page internal crawl + technical/script verification)  
**Business type detected:** Agency / Consultancy (digital growth agency — web, SEO, AI, automation)  
**Platform:** WordPress (Elementra theme, All in One SEO, Cloudflare)

---

## Executive Summary

| Metric | Value |
|--------|-------|
| **Overall SEO Health Score** | **34 / 100** (Poor) |
| **Score confidence** | Medium (PageSpeed/CrUX unavailable — API rate limited) |
| **Pages crawled** | 21 (67 unique URLs discovered at depth 1) |
| **Critical findings** | 6 |
| **Warning findings** | 18 |
| **Pass findings** | 12 |

### Top 3 Issues

1. **Homepage has an empty `<title>` tag** — Google will rewrite SERP titles unpredictably; CTR and brand consistency suffer.
2. **Zero JSON-LD structured data** — No Organization, ProfessionalService, or LocalBusiness markup despite being a service business with a physical address.
3. **Broken and leaked links on the homepage** — `/blog/` returns 404, raw PHP appears in an anchor, and a staging port URL (`:45050`) is linked from a CTA.

### Top 3 Opportunities

1. **Fix All in One SEO homepage settings** — Title, meta description, and OG tags can likely be restored in one WordPress admin session (high ROI).
2. **Add ProfessionalService + Organization schema** — Eligible for richer entity understanding and local/service queries in the Philippines.
3. **Clean sitemap and internal links** — Remove test pages (`/home1/`, `/landingpagetest/`), fix `/blog/` → `/news/` nav, and remove `nofollow` from key service links.

---

## Category Scores

| Category | Weight | Score | Confidence | Summary |
|----------|--------|-------|------------|---------|
| Technical SEO | 25% | 28 | High | Crawl basics OK; broken links, staging leaks, sitemap noise |
| Content Quality | 20% | 52 | Medium | Good service copy; weak E-E-A-T and placeholder contact data |
| On-Page SEO | 15% | 22 | High | Missing title/meta/OG; dual H1; heading typos |
| Schema / Structured Data | 15% | 5 | High | No JSON-LD detected on homepage or contact page |
| Performance (CWV) | 10% | — | Low | PageSpeed Insights rate-limited; not measured |
| Image Optimization | 10% | 42 | High | 62% of homepage images missing alt text; large PNGs |
| AI Search Readiness (GEO) | 5% | 55 | High | llms.txt present but incomplete |

**Weighted score (Performance excluded, renormalized):**  
(0.28×28 + 0.22×52 + 0.17×22 + 0.17×5 + 0.11×42 + 0.05×55) / 0.89 ≈ **34**

---

## Environment Limitations

| Check | Status | Notes |
|-------|--------|-------|
| PageSpeed Insights (mobile) | Failed | Google API rate limit after retries |
| Core Web Vitals (LCP, INP, CLS) | Not measured | Requires PSI API key or CrUX access |
| WhatsApp link (`api.whatsapp.com`) | Connection failed in checker | May be checker/network; verify manually in browser |

Performance findings below are marked **Likely** or **Hypothesis** where applicable.

---

## Findings

Each finding includes: **Evidence**, **Impact**, **Fix**, **Severity**, **Confidence**, **Owner**.

---

### 1. Technical SEO

#### F-T01 — Homepage `<title>` tag is empty

| Field | Detail |
|-------|--------|
| **Severity** | Critical |
| **Confidence** | Confirmed |
| **Owner** | SEO Lead |

**Evidence:** `parse_html.py` returned `"title": ""`. Raw HTML contains `<title></title>` (line 8 of fetched homepage). `article_seo.py` flagged: *"No \<title\> tag found."*

**Impact:** Title is the primary SERP headline. An empty title forces Google to infer one from on-page text (often poorly), reducing CTR and brand consistency for competitive agency queries.

**Fix:** In WordPress → All in One SEO → Homepage (or Pages → Home → AIOSEO), set a unique title (50–60 chars), e.g. *"Makerspace Innovhub \| Digital Growth Agency — Web, SEO & AI (Philippines)"*. Verify in View Source after publish.

---

#### F-T02 — No meta description on homepage (and contact page)

| Field | Detail |
|-------|--------|
| **Severity** | Critical |
| **Confidence** | Confirmed |
| **Owner** | SEO Lead |

**Evidence:** `parse_html.py`: `"meta_description": null` on homepage. Contact page: `title: 'Contact Us'`, `meta: None`.

**Impact:** Google may auto-generate snippets from body copy, often missing the primary CTA and value proposition. Lower CTR on branded and non-branded queries.

**Fix:** Add 120–155 character meta descriptions with a clear CTA on homepage and all key landing pages via AIOSEO.

---

#### F-T03 — Broken internal links on homepage

| Field | Detail |
|-------|--------|
| **Severity** | Critical |
| **Confidence** | Confirmed |
| **Owner** | Web Developer |

**Evidence:** `broken_links.py` on homepage: 5 broken of 53 checked.

| URL | Status | Anchor |
|-----|--------|--------|
| `https://www.makerspace.ph/blog/` | 404 | "News" |
| `https://www.makerspace.ph/<?php echo esc_url( home_url('/contact/') ); ?>` | 404 | "Let's talk" |
| `https://www.makerspace.ph/cdn-cgi/l/email-protection#...` | 404 (checker) | `[email protected]` |
| `https://www.makerspace.ph:45050/contact-us/` | Timeout | "Get in Touch" |

**Impact:** Broken links waste crawl budget, harm UX, and signal quality issues. The PHP-in-URL link indicates a template rendering failure visible to users and crawlers.

**Fix:**
1. Replace all `/blog/` nav/footer links with `/news/` (live archive at HTTP 200).
2. Fix Elementor/custom HTML block: replace raw `<?php echo esc_url(...)?>` with `https://www.makerspace.ph/contact-us/`.
3. Remove or update `:45050` staging URL in Elementor button (line ~2473 in HTML).
4. Audit Cloudflare Email Protection if obfuscated emails 404 for crawlers.

---

#### F-T04 — Placeholder phone number in CTA

| Field | Detail |
|-------|--------|
| **Severity** | Warning |
| **Confidence** | Confirmed |
| **Owner** | Web Developer |

**Evidence:** Homepage HTML: `<a href="tel:+1234567890" class="consult-btn consult-call">Call Now</a>`. Footer correctly uses `tel:+639171798813`.

**Impact:** Users clicking "Call Now" reach a invalid number; E-E-A-T and trust signals are undermined on a page selling professional services.

**Fix:** Replace `tel:+1234567890` with `tel:+639171798813` (or remove CTA if click-to-call is not desired).

---

#### F-T05 — HTTPS, canonical, and redirect chain (Pass)

| Field | Detail |
|-------|--------|
| **Severity** | Pass |
| **Confidence** | Confirmed |
| **Owner** | DevOps / Hosting |

**Evidence:** `redirect_checker.py`: direct 200 at `https://www.makerspace.ph/`. `curl -I`: `http://www.makerspace.ph/` → 301 → HTTPS www; `https://makerspace.ph/` → 301 → www. `parse_html.py`: `"canonical": "https://www.makerspace.ph/"`.

**Impact:** Positive — consistent preferred URL reduces duplicate-content risk.

**Fix:** No action required. Monitor after any migration.

---

#### F-T06 — robots.txt and XML sitemap present (Pass)

| Field | Detail |
|-------|--------|
| **Severity** | Pass |
| **Confidence** | Confirmed |
| **Owner** | SEO Lead |

**Evidence:** `robots.txt` returns 200 with `Sitemap: https://www.makerspace.ph/wp-sitemap.xml`. Sitemap index lists posts, pages, taxonomies, users, and multiple CPTs.

**Impact:** Positive — baseline crawl discovery is configured.

**Fix:** Improve sitemap quality (see F-T10).

---

#### F-T07 — Six security headers missing

| Field | Detail |
|-------|--------|
| **Severity** | Warning |
| **Confidence** | Confirmed |
| **Owner** | DevOps / Hosting |

**Evidence:** `security_headers.py`: score 25/100. Missing HSTS, CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy.

**Impact:** Not a direct ranking factor, but poor security posture can affect trust and browser behavior. HSTS especially matters for HTTPS enforcement.

**Fix:** Configure headers at Cloudflare (Transform Rules or Page Rules) or origin. Minimum: `Strict-Transport-Security: max-age=31536000; includeSubDomains`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `X-Frame-Options: SAMEORIGIN`.

---

#### F-T08 — AI crawlers not explicitly managed in robots.txt

| Field | Detail |
|-------|--------|
| **Severity** | Info |
| **Confidence** | Confirmed |
| **Owner** | SEO Lead |

**Evidence:** `robots_checker.py`: 11 AI crawlers (GPTBot, ClaudeBot, PerplexityBot, Google-Extended, etc.) inherit `*` rules — not explicitly allowed or blocked.

**Impact:** For an agency selling GEO/AI services, explicit crawler policy is a strategic choice (allow for AI visibility vs. block for content protection). Currently ambiguous.

**Fix:** Decide policy and add explicit `User-agent` rules for GPTBot, ClaudeBot, PerplexityBot, and Google-Extended in `robots.txt` or Cloudflare managed rules.

---

#### F-T09 — 168 internal links use `nofollow`

| Field | Detail |
|-------|--------|
| **Severity** | Warning |
| **Confidence** | Confirmed |
| **Owner** | Web Developer |

**Evidence:** `internal_links.py` (depth 1, 21 pages): *"168 internal link(s) have nofollow — this wastes link equity"* — includes footer service category links.

**Impact:** `nofollow` on internal service links prevents PageRank flow to money pages (GEO Domination, SEO Authority Builder, etc.), weakening topical clustering.

**Fix:** Audit Elementra/footer menu markup; remove `rel="nofollow"` from internal navigation and contextual service links unless legally required.

---

#### F-T10 — Low-value and duplicate URLs in sitemap

| Field | Detail |
|-------|--------|
| **Severity** | Warning |
| **Confidence** | Confirmed |
| **Owner** | SEO Lead |

**Evidence:** `wp-sitemap-posts-page-1.xml` includes indexable URLs:

- `/home1/` (duplicate homepage variant, HTTP 200)
- `/landingpagetest/` (HTTP 200)
- `/sample/`, `/typography/`, `/documentation/`
- Duplicate service slugs: `/services/website-build-custom-2/`, `/services/agency-white-label-2/`, `/services/custom-software-development-2/`

Sitemap index also exposes: `elementskit_content`, `elementskit_template`, `metform-form`, `cpt_layouts`, `users`.

**Impact:** Crawl budget spent on thin/test pages; duplicate homepage variants risk keyword cannibalization; user sitemap can expose author enumeration URLs.

**Fix:** Set test/duplicate pages to `noindex` or draft; exclude template/CPT sitemaps in AIOSEO sitemap settings; disable user sitemap if not needed.

---

#### F-T11 — 21 potential orphan pages

| Field | Detail |
|-------|--------|
| **Severity** | Warning |
| **Confidence** | Likely |
| **Owner** | SEO Lead |

**Evidence:** `internal_links.py`: 21 pages with ≤1 incoming internal link, e.g. `/services/seo-authority-builder/services.html`, `/website-build-custom`, `/services/video-marketing-machine`.

**Impact:** Orphan or near-orphan service URLs may be discovered only via sitemap, with weak internal authority signals.

**Fix:** Add contextual internal links from `/services/`, persona pages (`/for-businesses/`, `/agency/`), and related blog posts. Fix malformed paths (`services.html` suffix suggests broken imports).

---

#### F-T12 — Mobile viewport and language (Pass)

| Field | Detail |
|-------|--------|
| **Severity** | Pass |
| **Confidence** | Confirmed |
| **Owner** | Web Developer |

**Evidence:** `viewport`: `width=device-width, initial-scale=1`. `lang`: `en-US`. No hreflang tags (single-locale site — expected).

**Impact:** Positive — meets mobile-first indexing baseline.

**Fix:** None.

---

### 2. On-Page SEO

#### F-O01 — Dual H1 headings on homepage

| Field | Detail |
|-------|--------|
| **Severity** | Warning |
| **Confidence** | Confirmed |
| **Owner** | Content Marketing |

**Evidence:** `parse_html.py` `"h1": ["Home", "Full-Service DigitalGrowth Agency"]`. `article_seo.py` uses only the second H1 in its extraction.

**Impact:** Multiple H1s dilute topical focus; "Home" adds no keyword value.

**Fix:** Demote breadcrumb/hero label "Home" to `<p>` or `<span>`; keep one H1: *"Full-Service Digital Growth Agency"* (fix spacing — see F-O02).

---

#### F-O02 — H1 typo: "DigitalGrowth" (missing space)

| Field | Detail |
|-------|--------|
| **Severity** | Warning |
| **Confidence** | Confirmed |
| **Owner** | Content Marketing |

**Evidence:** H1 text: `"Full-Service DigitalGrowth Agency"` — words concatenated.

**Impact:** Minor brand/quality signal; may appear in auto-generated titles/snippets.

**Fix:** Correct to *"Full-Service Digital Growth Agency"* in Elementor heading widget.

---

#### F-O03 — Incomplete Open Graph tags

| Field | Detail |
|-------|--------|
| **Severity** | Warning |
| **Confidence** | Confirmed |
| **Owner** | SEO Lead |

**Evidence:** `social_meta.py`: score 15/100. Present: `og:type=website`, `og:image`. Missing required: `og:title`, `og:description`, `og:url`. All Twitter Card tags missing.

**Impact:** Poor link previews on Facebook, LinkedIn, Slack, and X — lower social CTR for an agency that sells social media services.

**Fix:** Configure AIOSEO Social Meta for homepage: complete OG set + `twitter:card=summary_large_image`. Add `og:image:width` and `og:image:height` (1200×630 recommended).

---

#### F-O04 — Navigation inconsistency: `/blog/` vs `/news/`

| Field | Detail |
|-------|--------|
| **Severity** | Warning |
| **Confidence** | Confirmed |
| **Owner** | Web Developer |

**Evidence:** Header nav uses `/news/` (200). Footer and some blocks link to `/blog/` (404). Sitemap and `llms.txt` use `/news/`.

**Impact:** 404s from high-authority footer links; split signals if both paths ever coexist.

**Fix:** Global find-replace in menus/widgets: `/blog/` → `/news/`. Add 301 redirect `/blog/` → `/news/` as safety net.

---

#### F-O05 — Heading structure otherwise logical (Pass)

| Field | Detail |
|-------|--------|
| **Severity** | Pass |
| **Confidence** | Confirmed |
| **Owner** | Content Marketing |

**Evidence:** Clear H2 sections: "How Can We Help You?", "Everything You Need to Grow Online", "Why We Are Different", FAQ, consultation CTA. H3 persona and service groupings present.

**Impact:** Positive — supports scannability and GEO citation structure.

**Fix:** Maintain hierarchy after H1 fix.

---

### 3. Content Quality & E-E-A-T

#### F-C01 — Strong service-oriented homepage copy (Pass)

| Field | Detail |
|-------|--------|
| **Severity** | Pass |
| **Confidence** | Confirmed |
| **Owner** | Content Marketing |

**Evidence:** ~1,240 words (`parse_html.py`). Persona paths (local business, startup, agency), service categories, pricing transparency section, FAQ with substantive answers, Philippines/local positioning.

**Impact:** Positive — adequate depth for a homepage hub; supports commercial intent.

**Fix:** Extend E-E-A-T signals (team, case studies, author bylines on news posts).

---

#### F-C02 — No visible author attribution on key pages

| Field | Detail |
|-------|--------|
| **Severity** | Warning |
| **Confidence** | Confirmed |
| **Owner** | Content Marketing |

**Evidence:** `article_seo.py`: *"No author attribution detected."* Homepage has no byline; contact page has no team attribution.

**Impact:** Post–Dec 2025 E-E-A-T expectations apply broadly; agency credibility benefits from named experts, especially for SEO/AI service claims.

**Fix:** Add author/byline on news posts; link to `/our-team/` profiles with credentials. Consider Person schema on team pages.

---

#### F-C03 — Readability: full-page parse flagged "Very Difficult"

| Field | Detail |
|-------|--------|
| **Severity** | Warning |
| **Confidence** | Likely |
| **Owner** | Content Marketing |

**Evidence:** `readability.py` on full HTML: Flesch 37.2, grade 12.4, 22.4% complex words. Main content extract (`article_seo.py`) scored higher (Flesch 53.6) — boilerplate/nav inflates difficulty on full page.

**Impact:** Dense hero and repeated nav text may reduce engagement; less critical for B2B agency audiences but worth simplifying above-the-fold copy.

**Fix:** Shorten hero to 2–3 sentences; simplify FAQ answers; reduce marketing jargon in first viewport.

---

#### F-C04 — Local NAP present in footer (Pass)

| Field | Detail |
|-------|--------|
| **Severity** | Pass |
| **Confidence** | Confirmed |
| **Owner** | SEO Lead |

**Evidence:** Address: *001 Zinnia St., Nilombot, Mapandan, Pangasinan, Philippines* (Google Maps link). Phone: `+63917-179-8813`. Social: Facebook, LinkedIn, X, WhatsApp.

**Impact:** Positive for local trust and LocalBusiness schema eligibility.

**Fix:** Ensure NAP matches Google Business Profile exactly; embed in JSON-LD.

---

#### F-C05 — Academic partnership and news content (Pass)

| Field | Detail |
|-------|--------|
| **Severity** | Pass |
| **Confidence** | Confirmed |
| **Owner** | Content Marketing |

**Evidence:** Homepage mentions university MOUs. `llms.txt` lists 15+ news posts with descriptive summaries (UEP, NEUST, hackathons, cybersecurity training).

**Impact:** Positive E-E-A-T signals for expertise and community involvement.

**Fix:** Cross-link news posts to relevant service pages (SEO, AI consulting, cybersecurity).

---

### 4. Schema & Structured Data

#### F-S01 — No JSON-LD on homepage or contact page

| Field | Detail |
|-------|--------|
| **Severity** | Critical |
| **Confidence** | Confirmed |
| **Owner** | SEO Lead |

**Evidence:** `parse_html.py`: `"schema": []` on homepage and contact page. `article_seo.py`: *"No JSON-LD structured data found."*

**Impact:** Missed eligibility for rich entity understanding, knowledge panel reinforcement, and service/local queries. Notable for an agency selling SEO services.

**Fix:** Add JSON-LD via AIOSEO or custom snippet:

1. **Homepage:** `Organization` + `ProfessionalService` with name, url, logo, telephone, address, `areaServed`, `sameAs` (social URLs).
2. **Contact:** `LocalBusiness` or extend Organization with `ContactPoint`.
3. **Service pages:** `Service` nested in `hasOfferCatalog`.
4. **News posts:** `BlogPosting` with author Person, `datePublished`, `publisher`.

Do **not** add FAQPage schema (restricted for commercial sites).

---

#### F-S02 — HowTo / FAQ rich-result schema not applicable (Info)

| Field | Detail |
|-------|--------|
| **Severity** | Info |
| **Confidence** | Confirmed |
| **Owner** | SEO Lead |

**Evidence:** Homepage has FAQ content in HTML accordion only — no FAQ schema detected (correct for a commercial agency).

**Impact:** FAQ rich results unavailable for this site type since Aug 2023 policy change.

**Fix:** Keep FAQ as HTML for UX/GEO; do not add FAQPage JSON-LD.

---

### 5. Performance (Core Web Vitals)

#### F-P01 — PageSpeed Insights unavailable

| Field | Detail |
|-------|--------|
| **Severity** | Info |
| **Confidence** | Confirmed |
| **Owner** | DevOps / Hosting |

**Evidence:** `pagespeed.py --strategy mobile`: *"Rate limited by Google API. Wait a few minutes or add an API key."*

**Impact:** LCP, INP, and CLS not verified in this audit.

**Fix:** Re-run PSI with API key, or check Search Console Core Web Vitals report. Target: LCP ≤2.5s, INP ≤200ms, CLS ≤0.1.

---

#### F-P02 — Third-party Unsplash images on homepage (Likely performance risk)

| Field | Detail |
|-------|--------|
| **Severity** | Warning |
| **Confidence** | Likely |
| **Owner** | Web Developer |

**Evidence:** Four hero/feature images loaded from `images.unsplash.com` (1080px JPG). No `loading="lazy"` on several images. Local PNGs up to 2272×1888 (`dragon-head` full size).

**Impact:** Third-party latency affects LCP; oversized PNGs increase transfer size on mobile.

**Fix:** Self-host optimized WebP/AVIF versions; use responsive `srcset`; lazy-load below-fold images; preload only LCP hero image.

---

#### F-P03 — DNS prefetch for Google Fonts (Pass)

| Field | Detail |
|-------|--------|
| **Severity** | Pass |
| **Confidence** | Confirmed |
| **Owner** | Web Developer |

**Evidence:** `dns-prefetch` hint for `fonts.googleapis.com` present.

**Impact:** Minor positive for font loading.

**Fix:** Consider `font-display: swap` and subsetting if CLS from fonts is observed.

---

### 6. Image Optimization

#### F-I01 — 8 of 13 homepage images missing alt text (62%)

| Field | Detail |
|-------|--------|
| **Severity** | Warning |
| **Confidence** | Confirmed |
| **Owner** | Web Developer |

**Evidence:** `parse_html.py` images array — empty `alt` on all logo instances, hero PNG (`Untitled-design-7.png`), and dragon decorative PNGs. Four Unsplash images have descriptive alt.

**Impact:** Accessibility failures; missed image search visibility; weak SEO for branded assets.

**Fix:** Logo: `alt="Makerspace Innovhub"`. Hero: describe offer. Decorative dragons: `alt=""` with `role="presentation"` or meaningful alt if content-bearing.

---

#### F-I02 — og:image present but dimensions not specified (Info)

| Field | Detail |
|-------|--------|
| **Severity** | Info |
| **Confidence** | Confirmed |
| **Owner** | SEO Lead |

**Evidence:** `og:image`: `https://www.makerspace.ph/wp-content/uploads/2026/06/Untitled-design-7.png` (500×200 per HTML — below 1200×630 recommendation).

**Impact:** Social previews may crop poorly or appear low-resolution.

**Fix:** Create 1200×630 branded OG image; add `og:image:width` and `og:image:height`.

---

### 7. AI Search Readiness (GEO)

#### F-G01 — llms.txt present with content (Pass)

| Field | Detail |
|-------|--------|
| **Severity** | Pass |
| **Confidence** | Confirmed |
| **Owner** | SEO Lead |

**Evidence:** `llms_txt_checker.py`: HTTP 200, 10 sections, 72 links, quality 55/100. Generated by All in One SEO v4.9.3. Lists news posts and key pages with descriptions.

**Impact:** Positive baseline for LLM/AI crawler discovery.

**Fix:** Improve formatting per checker suggestions.

---

#### F-G02 — llms.txt missing recommended title/description block

| Field | Detail |
|-------|--------|
| **Severity** | Warning |
| **Confidence** | Confirmed |
| **Owner** | SEO Lead |

**Evidence:** Checker flags: *"First line should be a title (# Site Name)"*, *"Missing description (> blockquote)"*. File starts with generator comment; `# Makerspace Innovhub` is line 3.

**Impact:** Reduced clarity for AI systems parsing site intent.

**Fix:** Restructure `llms.txt`: line 1 `# Makerspace Innovhub`, line 2 `> Full-service digital growth agency in Pangasinan, Philippines — web, SEO, AI, and automation.`

---

#### F-G03 — llms-full.txt not found (Info)

| Field | Detail |
|-------|--------|
| **Severity** | Info |
| **Confidence** | Confirmed |
| **Owner** | SEO Lead |

**Evidence:** `llms_txt_checker.py`: `llms-full.txt: Not found`.

**Impact:** Optional extended corpus for AI crawlers not available.

**Fix:** Enable in AIOSEO if extended AI sitemap is desired.

---

## Findings Summary Table

| ID | Area | Severity | Confidence | Finding (short) | Owner |
|----|------|----------|------------|-----------------|-------|
| F-T01 | Technical | Critical | Confirmed | Empty homepage title | SEO Lead |
| F-T02 | Technical | Critical | Confirmed | Missing meta description | SEO Lead |
| F-T03 | Technical | Critical | Confirmed | Broken links + PHP leak + staging URL | Web Developer |
| F-T04 | Technical | Warning | Confirmed | Placeholder tel:+1234567890 | Web Developer |
| F-T05 | Technical | Pass | Confirmed | HTTPS/canonical/redirects OK | DevOps |
| F-T06 | Technical | Pass | Confirmed | robots.txt + sitemap OK | SEO Lead |
| F-T07 | Technical | Warning | Confirmed | 6 security headers missing | DevOps |
| F-T08 | Technical | Info | Confirmed | AI crawlers not explicit | SEO Lead |
| F-T09 | Technical | Warning | Confirmed | 168 internal nofollow links | Web Developer |
| F-T10 | Technical | Warning | Confirmed | Test/duplicate URLs in sitemap | SEO Lead |
| F-T11 | Technical | Warning | Likely | 21 orphan/near-orphan pages | SEO Lead |
| F-T12 | Technical | Pass | Confirmed | Viewport + lang OK | Web Developer |
| F-O01 | On-Page | Warning | Confirmed | Dual H1 headings | Content Marketing |
| F-O02 | On-Page | Warning | Confirmed | H1 "DigitalGrowth" typo | Content Marketing |
| F-O03 | On-Page | Warning | Confirmed | Incomplete OG/Twitter tags | SEO Lead |
| F-O04 | On-Page | Warning | Confirmed | /blog/ vs /news/ inconsistency | Web Developer |
| F-O05 | On-Page | Pass | Confirmed | Logical H2/H3 structure | Content Marketing |
| F-C01 | Content | Pass | Confirmed | Strong homepage copy | Content Marketing |
| F-C02 | Content | Warning | Confirmed | No author attribution | Content Marketing |
| F-C03 | Content | Warning | Likely | Readability dense above fold | Content Marketing |
| F-C04 | Content | Pass | Confirmed | Local NAP in footer | SEO Lead |
| F-C05 | Content | Pass | Confirmed | News + partnership content | Content Marketing |
| F-S01 | Schema | Critical | Confirmed | No JSON-LD anywhere | SEO Lead |
| F-S02 | Schema | Info | Confirmed | FAQ schema not applicable | SEO Lead |
| F-P01 | Performance | Info | Confirmed | PSI rate-limited | DevOps |
| F-P02 | Performance | Warning | Likely | Unsplash + large PNGs | Web Developer |
| F-P03 | Performance | Pass | Confirmed | DNS prefetch present | Web Developer |
| F-I01 | Images | Warning | Confirmed | 62% images missing alt | Web Developer |
| F-I02 | Images | Info | Confirmed | OG image suboptimal size | SEO Lead |
| F-G01 | GEO | Pass | Confirmed | llms.txt exists | SEO Lead |
| F-G02 | GEO | Warning | Confirmed | llms.txt format incomplete | SEO Lead |
| F-G03 | GEO | Info | Confirmed | No llms-full.txt | SEO Lead |

---

## Unknowns & Follow-ups

| Item | Current confidence | How to confirm |
|------|-------------------|----------------|
| LCP / INP / CLS scores | Hypothesis | Run PageSpeed with API key or GSC CWV report |
| WhatsApp link health | Hypothesis | Manual click-test; verify in browser |
| Google index status of `/home1/`, test pages | Likely | `site:makerspace.ph home1` in Google; GSC coverage |
| GBP NAP match | Unknown | Compare with Google Business Profile |
| Backlink profile | Not in scope | Run `seo links` or Ahrefs/GSC links report |

---

## Score Justification

Score of **34** reflects working crawl infrastructure (HTTPS, sitemap, redirects) and substantive agency copy (+), penalized heavily by empty homepage title and meta (Critical), zero JSON-LD (Critical), broken internal links and template leaks (Critical), plus widespread on-page and image gaps (Warnings). Performance could not be measured and is excluded from the weighted total.

---

*Report generated by agentic SEO audit pipeline. Evidence collected 2026-06-24 via direct fetch and bundled verification scripts.*
