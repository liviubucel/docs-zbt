# ZebraByte documentation migration — Fern foundation

## Source coverage

Pinned upstream: https://github.com/getprobo/probo.com/tree/2ce094544a736eebb9db266c63a20fdc21684bee/src/content/docs/docs (MIT). Local historical snapshot: website commit 0299552b30e9749202034b12543093de83acd293. The manifest inventories **303 unique page paths and 11 Mermaid diagrams**: 291 current upstream pages plus 12 historical-only pages, with 7 new upstream pages absent from the local snapshot. 284 current upstream pages overlap the local snapshot. All 314 entries have SHA-256 source fingerprints. Historical-only entries require explicit keep/replace/retire decisions rather than being silently discarded.

The upstream MIT license is preserved in PROBO-LICENSE. Keep required notices for adaptations; don't represent upstream authorship as ZebraByte's. Do not copy unlicensed third-party media or use upstream screenshots as evidence of ZebraByte features.

## Destination

The existing main branch is a Mintlify starter, not a Fern site. Its logos include Mintlify placeholders. Preserve existing files and deployments until the actual Fern instance, linked repository and branch are verified. The Fern MCP returned an organization authorization failure, so no remote Fern edit, deployment or DNS change is attempted. The draft in fern-foundation contains first-party light/dark logo SVGs and favicon from the ZebraByte website, the current repository's green accent palette, a nondeployable Fern configuration template, and four explicitly unpublished navigation foundation pages. The instance URL is intentionally unresolved. Do not publish this scaffold as complete documentation.

## Migration acceptance criteria

1. Lock the actual Fern domain, org, repository/branch; confirm MCP permissions and read the Fern editing guide. Use docs.yml and native components, not Mintlify or Astro runtime.
2. Use the pinned manifest for page-by-page reconciliation. Refresh upstream before final cutover, compare path and content changes, preserve all supported topics and redirects. Every row must be approved, revised, replaced, or explicitly retired, with an evidence reference. No omitted pages without a decision.
3. Convert Starlight LinkCard, CardGrid, Steps, TabItem, Aside, Badge, custom DocImage, MermaidDiagram, GlossaryTable, PageTabs, AccordionStep and AccordionSteps into supported Fern constructs. Handle only actual MDX components outside fenced code; preserve legitimate example imports and code semantics. Render diagrams and check links/assets. Never mechanically replace package names, endpoints, config keys or auth scopes.
4. Review real ZebraByte product and backend capabilities, exact API base URLs, GraphQL schema, MCP tool inventory, CLI package names, deployment modes, security facts and supported integrations. Distinguish available, gated, roadmap and unsupported capabilities. Replace screenshots with verified ZebraByte captures; omit or clearly mark anything unsupported. No upstream console endpoints, inherited third-party branding, invented claims or unverified data regions in published ZebraByte docs. Respect necessary license notices and factual third-party references.
5. Preserve documentation depth, hierarchy, slugs where possible and developer examples. Confirm Romanian/English strategy before translation; never automatically translate code identifiers.
6. Generate native Fern navigation from reviewed pages, use verified ZebraByte logo assets, theme and support links. Add complete source attribution, redirects, link checks, MDX compile, image/diagram review, and human review of critical product/API/security docs. Compare manifest coverage and render preview before publishing. Do not change website, CRM, Meetings, Newsletter, Cloudflare Workers or DNS in this repository migration.
7. Publish only after all in-scope content has passed validation; verify actual Fern URL, sitemap, search and Ask AI indexing. A preview is not a live production release.

## Current state

Source inventory complete; native branding foundation prepared; no full content conversion or deployment yet. The existing website and live docs configuration are untouched. Treat the migration manifest as a review queue, not proof of supported product capability.


## Conversion draft (2026-12-04)

Fern organization `zebrabyte`, instance `zebrabyte.docs.buildwithfern.com`, connected GitHub repository `liviubucel/docs-zbt`, public live, Ask AI enabled (verified by Fern MCP). Native `fern/` project created with 302 navigable MDX pages and 11 Mermaid source files. One upstream editorial template is intentionally kept outside navigation. All 314 source entries accounted for; 986 original fenced code blocks preserved verbatim. Current source references, technical identifiers, licensing and draft warnings retained. Thirty screenshot references and two video demonstrations need first-party replacements. Source prose branding substitutions are draft only; technical claims still need review against the actual product. No automatic changes to package names or API endpoints. The light theme accent was darkened to #15803D to satisfy WCAG AA contrast. `fern check --local --warnings`: 0 errors, 2 warnings (CLI authentication needed for live redirects check and 5.02:1 contrast below AAA). This is static configuration validation, not a full rendered MDX or functional QA. The draft must not be merged or published until content, links, media, and production build checks pass. Romanian translation and custom domain remain subsequent work. No production or DNS change.

Strict local broken-link validation subsequently passed: 6 contact links use the verified HTTP200 ZebraByte contact page, 18 unverified download links are visibly marked for replacement, and 2 upstream blog references require review. No upstream binaries have been approved as ZebraByte releases. The 986 code blocks remain unchanged.
