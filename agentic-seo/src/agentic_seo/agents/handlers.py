"""Specialist agent task handlers — deterministic + LLM-assisted."""

from __future__ import annotations

import re
from typing import Callable

from langchain_core.messages import HumanMessage, SystemMessage

from agentic_seo.config import Settings, get_settings
from agentic_seo.state import Task, TaskResult
from agentic_seo.tools.content_gen import (
    ALT_TEXT_MAP,
    CLOUDFLARE_HEADERS,
    CONTACT_META,
    HOMEPAGE_META,
    HOMEPAGE_TITLE,
    H1_FIXES,
    LINK_REPLACEMENTS,
    LLMS_TXT_HEADER,
    REDIRECT_RULES,
    ROBOTS_AI_POLICY_ALLOW,
    SERVICES_META,
    TEST_PAGE_SLUGS,
)
from agentic_seo.tools.wordpress import (
    WordPressClient,
    build_organization_schema,
    schema_to_html_snippet,
)


def _llm(settings: Settings):
    if settings.llm_provider == "anthropic" and settings.anthropic_api_key:
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(model=settings.llm_model, api_key=settings.anthropic_api_key)
    if settings.openai_api_key:
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(model=settings.llm_model, api_key=settings.openai_api_key)
    return None


def _result(task: Task, agent: str, status: str, summary: str, **kwargs) -> TaskResult:
    return TaskResult(
        task_id=task.id,
        agent=agent,
        status=status,  # type: ignore[arg-type]
        summary=summary,
        **kwargs,
    )


def _manual(task: Task, agent: str, steps: list[str], summary: str) -> TaskResult:
    return _result(task, agent, "needs_human", summary, manual_steps=steps)


def _apply_or_dry(task: Task, agent: str, summary: str, artifacts: dict, apply_fn: Callable[[], dict] | None = None) -> TaskResult:
    settings = get_settings()
    if settings.execution_mode == "apply" and apply_fn and settings.wp_configured:
        try:
            applied = apply_fn()
            return _result(task, agent, "completed", summary, artifacts={**artifacts, "applied": applied})
        except Exception as exc:
            return _result(
                task,
                agent,
                "failed",
                f"{summary} — apply failed: {exc}",
                artifacts=artifacts,
                manual_steps=[f"Retry manually: {exc}"],
            )
    return _result(task, agent, "completed", f"[dry_run] {summary}", artifacts=artifacts)


# --- SEO Lead handlers ---

def _seo_title_meta(task: Task) -> TaskResult:
    action_lower = task.action.lower()
    if "contact" in action_lower:
        title, desc = "Contact Us | Makerspace Innovhub", CONTACT_META
    elif "services" in action_lower or "persona" in action_lower:
        title, desc = "Services | Makerspace Innovhub", SERVICES_META
    else:
        title, desc = HOMEPAGE_TITLE, HOMEPAGE_META

    def apply():
        wp = WordPressClient(get_settings())
        page = wp.get_homepage()
        if not page:
            raise RuntimeError("Homepage not found via REST API")
        return wp.set_aioseo_meta(page["id"], title=title, description=desc)

    return _apply_or_dry(
        task,
        "seo_lead",
        f"Set title and meta description",
        {"title": title, "description": desc, "aioseo_keys": ["_aioseo_title", "_aioseo_description"]},
        apply,
    )


def _seo_redirect(task: Task) -> TaskResult:
    return _apply_or_dry(
        task,
        "seo_lead",
        "Add 301 redirect /blog/ → /news/",
        {"redirects": REDIRECT_RULES},
        None,
    ) if get_settings().execution_mode == "dry_run" else _manual(
        task,
        "seo_lead",
        [
            "Install Redirection plugin or add Cloudflare bulk redirect rule",
            "Source: /blog/ → Target: /news/ (301)",
            "Test: curl -I https://www.makerspace.ph/blog/",
        ],
        "Redirect requires WordPress admin or Cloudflare — not exposed via core REST API",
    )


def _seo_noindex_test_pages(task: Task) -> TaskResult:
    artifacts = {"slugs": TEST_PAGE_SLUGS}

    def apply():
        wp = WordPressClient(get_settings())
        return [wp.noindex_page_by_slug(slug) for slug in TEST_PAGE_SLUGS]

    if get_settings().execution_mode == "apply" and get_settings().wp_configured:
        return _apply_or_dry(task, "seo_lead", "Noindex test pages", artifacts, apply)
    return _manual(
        task,
        "seo_lead",
        [f"AIOSEO → Pages → {slug}: set Robots Meta to No Index" for slug in TEST_PAGE_SLUGS],
        "Mark test/duplicate pages as noindex in AIOSEO",
    )


def _seo_sitemap(task: Task) -> TaskResult:
    return _manual(
        task,
        "seo_lead",
        [
            "WordPress → All in One SEO → Sitemap Settings",
            "Exclude post types: elementskit_content, elementskit_template, metform-form, cpt_layouts",
            "Disable user sitemap (wp-sitemap-users-1.xml)",
            "Exclude pages: home1, landingpagetest, sample, typography",
        ],
        "Sitemap tuning requires AIOSEO admin UI",
    )


def _seo_og(task: Task) -> TaskResult:
    artifacts = {
        "og:title": HOMEPAGE_TITLE,
        "og:description": HOMEPAGE_META,
        "og:url": get_settings().site_url.rstrip("/") + "/",
        "twitter:card": "summary_large_image",
    }

    def apply():
        wp = WordPressClient(get_settings())
        page = wp.get_homepage()
        if not page:
            raise RuntimeError("Homepage not found")
        return wp.set_aioseo_meta(page["id"], title=HOMEPAGE_TITLE, description=HOMEPAGE_META)

    return _apply_or_dry(task, "seo_lead", "Configure Open Graph and Twitter Card meta", artifacts, apply)


def _seo_schema(task: Task) -> TaskResult:
    schema = build_organization_schema(get_settings().site_url)
    snippet = schema_to_html_snippet(schema)
    return _manual(
        task,
        "seo_lead",
        [
            "AIOSEO → Schema Graph → add Organization + ProfessionalService",
            "Or inject via child theme header/footer:",
            snippet[:200] + "...",
        ],
        "JSON-LD schema rollout via AIOSEO Schema Graph or theme snippet",
        artifacts={"schema": schema},
    )


def _seo_llms(task: Task) -> TaskResult:
    return _apply_or_dry(
        task,
        "seo_lead",
        "Improve llms.txt header with title and description blockquote",
        {"llms_txt_prefix": LLMS_TXT_HEADER},
        None,
    ) if get_settings().execution_mode == "dry_run" else _manual(
        task,
        "seo_lead",
        ["AIOSEO → llms.txt settings: prepend title and blockquote description", LLMS_TXT_HEADER],
        "Update llms.txt formatting in AIOSEO",
    )


def _seo_robots(task: Task) -> TaskResult:
    return _manual(
        task,
        "seo_lead",
        ["Append explicit AI crawler rules to robots.txt or Cloudflare managed robots", ROBOTS_AI_POLICY_ALLOW.strip()],
        "Document AI crawler policy in robots.txt",
        artifacts={"policy_snippet": ROBOTS_AI_POLICY_ALLOW},
    )


def _seo_dedupe(task: Task) -> TaskResult:
    return _manual(
        task,
        "seo_lead",
        [
            "Identify canonical service URLs for *-2 duplicates",
            "Add 301 redirects: website-build-custom-2 → website-build-custom, etc.",
            "Set duplicates to draft after redirect is live",
        ],
        "Consolidate duplicate service pages with 301 merges",
    )


def _seo_nap(task: Task) -> TaskResult:
    return _manual(
        task,
        "seo_lead",
        [
            "Compare site NAP with Google Business Profile",
            "Ensure: 001 Zinnia St., Nilombot, Mapandan, Pangasinan +63 917 179 8813",
        ],
        "Verify NAP consistency with GBP",
    )


def _seo_llms_full(task: Task) -> TaskResult:
    return _manual(task, "seo_lead", ["AIOSEO → enable llms-full.txt if extended AI corpus is desired"], "Optional llms-full.txt")


SEO_HANDLERS: list[tuple[Callable[[str], bool], Callable[[Task], TaskResult]]] = [
    (lambda a: "title" in a or "meta description" in a, _seo_title_meta),
    (lambda a: "redirect" in a and "blog" in a, _seo_redirect),
    (lambda a: "noindex" in a or "test pages" in a, _seo_noindex_test_pages),
    (lambda a: "sitemap" in a or "user sitemap" in a, _seo_sitemap),
    (lambda a: "open graph" in a or "twitter" in a, _seo_og),
    (lambda a: "json-ld" in a or "schema" in a or "blogposting" in a or "localbusiness" in a, _seo_schema),
    (lambda a: "llms.txt" in a and "llms-full" not in a, _seo_llms),
    (lambda a: "llms-full" in a, _seo_llms_full),
    (lambda a: "crawler" in a or "robots" in a, _seo_robots),
    (lambda a: "duplicate" in a or "301 merges" in a, _seo_dedupe),
    (lambda a: "nap" in a or "google business" in a, _seo_nap),
]


def run_seo_lead(task: Task, audit_context: str) -> TaskResult:
    action = task.action.lower()
    for matcher, handler in SEO_HANDLERS:
        if matcher(action):
            return handler(task)
    return _llm_fallback(task, "seo_lead", audit_context)


# --- Web Developer handlers ---

def _web_links(task: Task) -> TaskResult:
    def apply():
        wp = WordPressClient(get_settings())
        page = wp.get_homepage()
        if not page:
            raise RuntimeError("Homepage not found")
        content = page.get("content", {}).get("rendered", "")
        return wp.replace_in_page_content(page["id"], content, LINK_REPLACEMENTS)

    return _apply_or_dry(
        task,
        "web_developer",
        "Fix broken links, PHP leak, staging URL, placeholder phone",
        {"replacements": LINK_REPLACEMENTS},
        apply,
    )


def _web_h1(task: Task) -> TaskResult:
    def apply():
        wp = WordPressClient(get_settings())
        page = wp.get_homepage()
        content = page.get("content", {}).get("rendered", "")
        return wp.replace_in_page_content(page["id"], content, H1_FIXES)

    steps = [
        "Elementor → Homepage hero: demote breadcrumb 'Home' from H1 to span/p",
        "Fix heading text: 'Digital Growth' (add space)",
    ]
    if get_settings().execution_mode == "apply" and get_settings().wp_configured:
        return _apply_or_dry(task, "web_developer", "Fix H1 structure and typo", {"h1_fixes": H1_FIXES}, apply)
    return _manual(task, "web_developer", steps, "H1 fixes require Elementor widget edits")


def _web_alt(task: Task) -> TaskResult:
    return _manual(
        task,
        "web_developer",
        [f"Media Library / Elementor: set alt for images matching '{key}'" for key in ALT_TEXT_MAP],
        "Add alt text to homepage images",
        artifacts={"alt_map": ALT_TEXT_MAP},
    )


def _web_nofollow(task: Task) -> TaskResult:
    return _manual(
        task,
        "web_developer",
        [
            "Inspect footer menu in Elementra theme / Elementor",
            "Remove rel='nofollow' from internal service category links",
        ],
        "Remove internal nofollow from navigation",
    )


def _web_orphan_paths(task: Task) -> TaskResult:
    return _manual(
        task,
        "web_developer",
        [
            "Search site for malformed URLs ending in services.html",
            "Update links to canonical /services/{slug}/ paths",
            "Remove or redirect bare /website-build-custom style paths",
        ],
        "Fix malformed orphan service paths",
    )


def _web_images_perf(task: Task) -> TaskResult:
    return _manual(
        task,
        "web_developer",
        [
            "Download Unsplash hero images; convert to WebP",
            "Self-host in wp-content/uploads; add srcset + loading=lazy",
            "Preload only LCP hero image",
        ],
        "Self-host and optimize hero images",
    )


def _web_broken_link_monitor(task: Task) -> TaskResult:
    return _apply_or_dry(
        task,
        "web_developer",
        "Schedule monthly broken-link check",
        {"cron": "0 9 1 * * python3 broken_links.py $SITE_URL"},
        None,
    )


WEB_HANDLERS: list[tuple[Callable[[str], bool], Callable[[Task], TaskResult]]] = [
    (lambda a: "broken" in a or "php" in a or "staging" in a or "phone" in a or "blog/" in a, _web_links),
    (lambda a: "h1" in a or "dual h1" in a or "typo" in a or "digital growth" in a, _web_h1),
    (lambda a: "alt text" in a, _web_alt),
    (lambda a: "nofollow" in a, _web_nofollow),
    (lambda a: "orphan" in a or "services.html" in a, _web_orphan_paths),
    (lambda a: "hero images" in a or "webp" in a, _web_images_perf),
    (lambda a: "broken-link check" in a, _web_broken_link_monitor),
]


def run_web_developer(task: Task, audit_context: str) -> TaskResult:
    action = task.action.lower()
    for matcher, handler in WEB_HANDLERS:
        if matcher(action):
            return handler(task)
    return _llm_fallback(task, "web_developer", audit_context)


# --- Content Marketing handlers ---

def _content_og_image(task: Task) -> TaskResult:
    return _manual(
        task,
        "content_marketing",
        [
            "Design 1200×630 branded OG image with logo + tagline",
            "Upload to Media Library; set in AIOSEO Social Meta",
            "Add og:image:width=1200 and og:image:height=630",
        ],
        "Create branded Open Graph image",
    )


def _content_internal_links(task: Task) -> TaskResult:
    return _manual(
        task,
        "content_marketing",
        [
            "For each news post, add 1-2 contextual links to relevant /services/ pages",
            "Add 'Related services' block template in blog layout",
        ],
        "Build internal linking from news to service pages",
    )


def _content_authors(task: Task) -> TaskResult:
    return _manual(
        task,
        "content_marketing",
        [
            "Add author byline to news post template",
            "Link author name to /our-team/ profile pages",
            "Add Person schema via AIOSEO for team members",
        ],
        "Add author attribution for E-E-A-T",
    )


def _content_hero(task: Task) -> TaskResult:
    suggested = (
        "Makerspace Innovhub helps Philippine businesses, startups, and agencies grow online. "
        "We build websites, SEO, social media, and AI automation — start with a free 15-minute consultation."
    )
    return _result(
        task,
        "content_marketing",
        "completed",
        "Proposed simplified hero copy",
        artifacts={"hero_copy": suggested},
        manual_steps=["Replace homepage hero paragraph in Elementor with suggested copy"],
    )


CONTENT_HANDLERS: list[tuple[Callable[[str], bool], Callable[[Task], TaskResult]]] = [
    (lambda a: "og image" in a or "1200" in a, _content_og_image),
    (lambda a: "internal linking" in a or "orphan" in a, _content_internal_links),
    (lambda a: "author" in a or "byline" in a or "e-e-a-t" in a, _content_authors),
    (lambda a: "hero copy" in a or "above-the-fold" in a or "readability" in a, _content_hero),
    (lambda a: "digital growth" in a and "space" in a, _content_hero),
]


def run_content_marketing(task: Task, audit_context: str) -> TaskResult:
    action = task.action.lower()
    for matcher, handler in CONTENT_HANDLERS:
        if matcher(action):
            return handler(task)
    return _llm_fallback(task, "content_marketing", audit_context)


# --- DevOps handlers ---

def _devops_headers(task: Task) -> TaskResult:
    return _manual(
        task,
        "devops",
        [
            "Cloudflare → Rules → Transform Rules → Modify Response Header",
            *[f"Add {h['name']}: {h['value']}" for h in CLOUDFLARE_HEADERS],
        ],
        "Add security headers via Cloudflare",
        artifacts={"headers": CLOUDFLARE_HEADERS},
    )


def _devops_pagespeed(task: Task) -> TaskResult:
    return _manual(
        task,
        "devops",
        [
            "Add PAGESPEED_API_KEY to .env",
            "Run pagespeed.py --strategy mobile after rate limit clears",
            "Address LCP (hero image), INP (third-party scripts), CLS (fonts)",
        ],
        "Measure and remediate Core Web Vitals",
    )


def _devops_cache(task: Task) -> TaskResult:
    return _manual(
        task,
        "devops",
        [
            "Cloudflare → Caching → Cache Rules for /wp-content/* static assets",
            "Review active plugins; disable unused Elementor widgets",
        ],
        "Enable Cloudflare caching and reduce plugin bloat",
    )


DEVOPS_HANDLERS: list[tuple[Callable[[str], bool], Callable[[Task], TaskResult]]] = [
    (lambda a: "security header" in a, _devops_headers),
    (lambda a: "pagespeed" in a or "lcp" in a or "cwv" in a, _devops_pagespeed),
    (lambda a: "caching" in a or "plugin" in a, _devops_cache),
    (lambda a: "broken-link check" in a, _web_broken_link_monitor),
]


def run_devops(task: Task, audit_context: str) -> TaskResult:
    action = task.action.lower()
    for matcher, handler in DEVOPS_HANDLERS:
        if matcher(action):
            return handler(task)
    return _llm_fallback(task, "devops", audit_context)


def _llm_fallback(task: Task, agent: str, audit_context: str) -> TaskResult:
    settings = get_settings()
    model = _llm(settings)
    if not model:
        return _manual(
            task,
            agent,
            [f"Review action plan item: {task.action}", f"Findings: {', '.join(task.findings)}"],
            "No deterministic handler or LLM API key — manual execution required",
        )

    system = f"""You are the {agent.replace('_', ' ')} agent for makerspace.ph SEO remediation.
Produce concrete WordPress/Elementor/AIOSEO/Cloudflare steps. Do NOT recommend FAQPage or HowTo schema.
Return: summary (2 sentences), manual_steps (numbered list), artifacts (JSON-serializable dict)."""

    response = model.invoke(
        [
            SystemMessage(content=system),
            HumanMessage(
                content=f"Audit context excerpt:\n{audit_context[:4000]}\n\nTask:\n{task.model_dump_json()}"
            ),
        ]
    )
    text = response.content if isinstance(response.content, str) else str(response.content)
    steps = [line.strip("0123456789. ") for line in text.splitlines() if re.match(r"^\d+\.", line.strip())]
    if not steps:
        steps = [text[:500]]
    return _result(
        task,
        agent,
        "needs_human",
        text[:300],
        manual_steps=steps[:8],
        artifacts={"llm_response": text},
    )
