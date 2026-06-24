# SEO Action Plan — makerspace.ph

**Audit date:** 2026-06-24  
**Site:** https://www.makerspace.ph/  
**Overall score:** 34 / 100 (Poor)  
**Target score (90-day):** 70+ (Good)

This plan prioritizes fixes by impact and dependency order. Each action maps to finding IDs in `FULL-AUDIT-REPORT.md`.

---

## Owner Legend

| Owner | Responsibilities |
|-------|------------------|
| **SEO Lead** | Titles, meta, schema, sitemap, redirects, llms.txt, AI crawler policy |
| **Web Developer** | WordPress/Elementor fixes, links, alt text, performance assets |
| **Content Marketing** | Copy, headings, E-E-A-T, readability, author bylines |
| **DevOps / Hosting** | Cloudflare headers, caching, PSI monitoring |

---

## Phase 1 — Immediate Blockers (Week 1)

Fix indexing and trust-breaking issues first. These directly affect SERP appearance and crawl quality.

| Priority | Action | Findings | Owner | Effort | Type |
|----------|--------|----------|-------|--------|------|
| P0 | Set homepage **title tag** (50–60 chars) in AIOSEO | F-T01 | SEO Lead | 15 min | Quick win |
| P0 | Set homepage **meta description** (120–155 chars) with CTA | F-T02 | SEO Lead | 15 min | Quick win |
| P0 | Fix **broken `/blog/` links** → `/news/` across header, footer, widgets | F-T03, F-O04 | Web Developer | 1 hr | Quick win |
| P0 | Add **301 redirect** `/blog/` → `/news/` in WordPress or Cloudflare | F-O04 | SEO Lead | 15 min | Quick win |
| P0 | Fix **raw PHP link** in FAQ/consultation block — replace with `/contact-us/` | F-T03 | Web Developer | 30 min | Quick win |
| P0 | Remove **staging URL** `makerspace.ph:45050/contact-us/` from Elementor CTA | F-T03 | Web Developer | 15 min | Quick win |
| P0 | Replace **placeholder phone** `tel:+1234567890` with `tel:+639171798813` | F-T04 | Web Developer | 5 min | Quick win |
| P0 | **noindex or draft** test pages: `/home1/`, `/landingpagetest/`, `/sample/`, `/typography/` | F-T10 | SEO Lead | 30 min | Quick win |

### Phase 1 Acceptance Criteria

- [ ] View Source shows non-empty `<title>` and `<meta name="description">` on homepage
- [ ] `broken_links.py` reports zero 404s on homepage internal links
- [ ] No PHP syntax visible in rendered HTML
- [ ] No `:45050` URLs in homepage HTML
- [ ] `/blog/` redirects to `/news/` with 301

---

## Phase 2 — Quick Wins (Week 1–2)

High-impact optimizations with moderate effort.

| Priority | Action | Findings | Owner | Effort | Type |
|----------|--------|----------|-------|--------|------|
| P1 | Configure **Open Graph + Twitter Card** for homepage and templates in AIOSEO | F-O03, F-I02 | SEO Lead | 1 hr | Quick win |
| P1 | Create **1200×630 branded OG image**; set width/height meta | F-I02 | Content Marketing | 2 hr | Quick win |
| P1 | Fix **dual H1** — demote "Home" label; single H1 for value prop | F-O01 | Web Developer | 30 min | Quick win |
| P1 | Fix H1 typo: **"Digital Growth"** (add space) | F-O02 | Content Marketing | 5 min | Quick win |
| P1 | Add **alt text** to all homepage images (logos, hero, decorative) | F-I01 | Web Developer | 45 min | Quick win |
| P1 | Add meta descriptions to **Contact**, **Services**, persona landing pages | F-T02 | SEO Lead | 2 hr | Quick win |
| P1 | Remove **`rel="nofollow"`** from internal footer/service nav links | F-T09 | Web Developer | 1 hr | Quick win |
| P1 | Exclude **test/duplicate pages** and low-value CPTs from XML sitemap (AIOSEO) | F-T10 | SEO Lead | 1 hr | Quick win |
| P1 | Disable or noindex **user sitemap** (`wp-sitemap-users-1.xml`) if not needed | F-T10 | SEO Lead | 15 min | Quick win |
| P1 | Improve **llms.txt** header: `# Title` + `> description` blockquote | F-G02 | SEO Lead | 30 min | Quick win |

### Phase 2 Acceptance Criteria

- [ ] `social_meta.py` score ≥ 80/100 on homepage
- [ ] Exactly one H1 on homepage
- [ ] All homepage images have appropriate alt (or empty alt for decorative)
- [ ] Sitemap excludes `/home1/`, `/landingpagetest/`, template CPTs

---

## Phase 3 — Strategic Improvements (Week 2–6)

Structural SEO and E-E-A-T investments.

| Priority | Action | Findings | Owner | Effort | Type |
|----------|--------|----------|-------|--------|------|
| P2 | Implement **Organization + ProfessionalService** JSON-LD on homepage | F-S01 | SEO Lead | 3 hr | Strategic |
| P2 | Add **LocalBusiness/ContactPoint** schema on contact page with NAP | F-S01, F-C04 | SEO Lead | 2 hr | Strategic |
| P2 | Add **Service** schema on top 10 money pages (GEO, SEO, automation, web build) | F-S01 | SEO Lead | 4 hr | Strategic |
| P2 | Add **BlogPosting** schema on news posts with author Person + dates | F-S01, F-C02 | SEO Lead | 4 hr | Strategic |
| P2 | Build **internal linking** from news → services; fix orphan service URLs | F-T11, F-C05 | Content Marketing | 1 day | Strategic |
| P2 | Add **author bylines** on news posts linking to `/our-team/` profiles | F-C02 | Content Marketing | 1 day | Strategic |
| P2 | Consolidate **duplicate service pages** (`*-2` slugs) with 301 merges | F-T10 | SEO Lead | 4 hr | Strategic |
| P2 | Fix malformed orphan paths (e.g. `/services/.../services.html`) | F-T11 | Web Developer | 2 hr | Strategic |
| P2 | Decide and document **AI crawler policy** in robots.txt | F-T08 | SEO Lead | 1 hr | Strategic |
| P2 | Self-host and optimize **hero images** (WebP, srcset, lazy-load) | F-P02 | Web Developer | 1 day | Strategic |
| P2 | Simplify **above-the-fold hero copy** (2–3 sentences, clear CTA) | F-C03 | Content Marketing | 2 hr | Strategic |

### Phase 3 Acceptance Criteria

- [ ] JSON-LD validates in Google Rich Results Test on homepage + 3 service pages + 1 news post
- [ ] No orphan service pages with ≤1 internal link (re-crawl with `internal_links.py`)
- [ ] Each news post shows named author with link to profile
- [ ] Duplicate `*-2` service URLs 301 to canonical versions

---

## Phase 4 — Infrastructure & Performance (Week 4–8)

| Priority | Action | Findings | Owner | Effort | Type |
|----------|--------|----------|-------|--------|------|
| P3 | Add **security headers** via Cloudflare (HSTS, nosniff, Referrer-Policy, X-Frame-Options) | F-T07 | DevOps | 2 hr | Maintenance |
| P3 | Run **PageSpeed Insights** with API key; fix LCP/INP/CLS if failing | F-P01, F-P02 | DevOps + Web Developer | Ongoing | Strategic |
| P3 | Enable **Cloudflare caching** rules for static assets; review plugin bloat | F-P02 | DevOps | 4 hr | Strategic |
| P3 | Verify **NAP consistency** with Google Business Profile | F-C04 | SEO Lead | 1 hr | Maintenance |
| P3 | Optional: enable **llms-full.txt** in AIOSEO | F-G03 | SEO Lead | 30 min | Maintenance |
| P3 | Set up **monthly broken-link check** (CI or scheduled script) | F-T03 | DevOps | 2 hr | Maintenance |

### Phase 4 Acceptance Criteria

- [ ] `security_headers.py` score ≥ 70/100
- [ ] Mobile PSI: LCP ≤ 2.5s, INP ≤ 200ms, CLS ≤ 0.1 (or documented exceptions)
- [ ] GSC Core Web Vitals: majority "Good" URLs

---

## 90-Day Roadmap

```mermaid
gantt
    title makerspace.ph SEO Roadmap
    dateFormat  YYYY-MM-DD
    section Blockers
    Title meta and broken links     :2026-06-24, 7d
    section Quick Wins
    OG tags alt text sitemap        :2026-07-01, 14d
    section Strategic
    Schema and internal linking     :2026-07-08, 28d
    section Performance
    CWV and security headers        :2026-07-22, 21d
```

---

## KPI Targets

| Metric | Baseline (audit) | 30-day target | 90-day target |
|--------|------------------|---------------|---------------|
| SEO Health Score | 34 | 55 | 70+ |
| Homepage title | Empty | Set | Optimized A/B |
| JSON-LD pages | 0 | Homepage + contact | All money pages + posts |
| Broken homepage links | 5 | 0 | 0 |
| Images missing alt (homepage) | 62% | 0% | 0% sitewide |
| OG social score | 15/100 | 80+ | 90+ |
| Orphan service pages | 21 | <10 | 0 |

---

## Do Not Do

| Action | Reason |
|--------|--------|
| Add **FAQPage** schema | Restricted to government/healthcare authority sites |
| Add **HowTo** schema | Rich results deprecated Sept 2023 |
| Use Microdata/RDFa | JSON-LD only per current best practice |
| Reference **FID** | Replaced by INP (Sept 2024) |

---

## Finding → Action Index

| Finding ID | Phase | Action summary |
|------------|-------|----------------|
| F-T01 | 1 | Set homepage title |
| F-T02 | 1–2 | Meta descriptions sitewide |
| F-T03 | 1 | Fix broken links, PHP leak, staging URL |
| F-T04 | 1 | Fix placeholder phone |
| F-T07 | 4 | Security headers |
| F-T08 | 3 | AI crawler robots policy |
| F-T09 | 2 | Remove internal nofollow |
| F-T10 | 1–3 | Sitemap cleanup, noindex tests, dedupe services |
| F-T11 | 3 | Internal linking to orphans |
| F-O01–O04 | 1–2 | H1, typo, OG, blog/news |
| F-C02–C03 | 3 | E-E-A-T authors, readability |
| F-S01 | 3 | JSON-LD rollout |
| F-P01–P02 | 4 | CWV measurement and image optimization |
| F-I01–I02 | 2 | Alt text and OG image |
| F-G02–G03 | 2–4 | llms.txt improvements |

---

## Next Audit

Re-run verification after Phase 2 completion (~2 weeks):

```bash
python3 ~/.claude/skills/seo/scripts/broken_links.py https://www.makerspace.ph/
python3 ~/.claude/skills/seo/scripts/parse_html.py /tmp/page.html --url https://www.makerspace.ph/ --json
python3 ~/.claude/skills/seo/scripts/social_meta.py https://www.makerspace.ph/
python3 ~/.claude/skills/seo/scripts/internal_links.py https://www.makerspace.ph/ --depth 1 --max-pages 20
python3 ~/.claude/skills/seo/scripts/pagespeed.py https://www.makerspace.ph/ --strategy mobile
```

---

*Prioritized from FULL-AUDIT-REPORT.md evidence collected 2026-06-24.*
