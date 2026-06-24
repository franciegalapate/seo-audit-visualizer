"""Deterministic content payloads for common SEO fixes."""

from __future__ import annotations

HOMEPAGE_TITLE = "Makerspace Innovhub | Digital Growth Agency — Web, SEO & AI"
HOMEPAGE_META = (
    "Full-service digital agency in Pangasinan, Philippines. Websites, SEO, "
    "social media, AI automation & software. Book a free 15-minute consultation."
)

CONTACT_META = (
    "Contact Makerspace Innovhub for web development, SEO, and AI solutions in "
    "the Philippines. Call +63 917 179 8813 or book a free consultation."
)

SERVICES_META = (
    "Explore digital growth services: custom websites, SEO authority building, "
    "GEO domination, e-commerce, social media, AI automation, and white-label agency support."
)

LINK_REPLACEMENTS = {
    "https://www.makerspace.ph/blog/": "https://www.makerspace.ph/news/",
    "/blog/": "/news/",
    "tel:+1234567890": "tel:+639171798813",
    "https://www.makerspace.ph:45050/contact-us/": "https://www.makerspace.ph/contact-us/",
    "<?php echo esc_url( home_url('/contact/') ); ?>": "https://www.makerspace.ph/contact-us/",
}

ALT_TEXT_MAP = {
    "logo-transparent-BwAqzOCM": 'alt="Makerspace Innovhub logo"',
    "Untitled-design-7.png": 'alt="Makerspace Innovhub — digital growth agency in the Philippines"',
    "dragon-head": 'alt="" role="presentation"',
    "dragon-tail": 'alt="" role="presentation"',
}

TEST_PAGE_SLUGS = ["home1", "landingpagetest", "sample", "typography"]

H1_FIXES = {
    "Full-Service DigitalGrowth Agency": "Full-Service Digital Growth Agency",
}

REDIRECT_RULES = [
    {"from": "/blog/", "to": "/news/", "type": 301},
    {"from": "/blog", "to": "/news/", "type": 301},
]

LLMS_TXT_HEADER = """# Makerspace Innovhub

> Full-service digital growth agency in Pangasinan, Philippines — web development, SEO, AI automation, and business growth for local businesses, startups, and agencies.
"""

CLOUDFLARE_HEADERS = [
    {"name": "Strict-Transport-Security", "value": "max-age=31536000; includeSubDomains"},
    {"name": "X-Content-Type-Options", "value": "nosniff"},
    {"name": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
    {"name": "X-Frame-Options", "value": "SAMEORIGIN"},
]

ROBOTS_AI_POLICY_ALLOW = """
# AI crawler policy — allow for GEO visibility
User-agent: GPTBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /
"""
