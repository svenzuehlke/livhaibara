#!/usr/bin/env bash
# Build the Kino page for Cloudflare (Workers static assets or Pages) into dist/.
# Only the files the page needs go live; orbit/, dioramas/, props/ and tools/ stay in the repo.
# wrangler.jsonc runs this automatically before every deploy.
set -euo pipefail
cd "$(dirname "$0")/.."
SITE="https://livhaibara.com"
rm -rf dist && mkdir -p dist
cp index.html sitemap.xml llms.txt dist/
cp -r img video fonts audio brand dist/
rm -f dist/brand/overview.png dist/brand/favicon-a* dist/brand/favicon-c* dist/brand/og-b.jpg dist/brand/og-c.jpg

# share links and the preview image point to the real domain instead of GitHub Pages
sed -i "s#https://svenzuehlke.github.io/livhaibara/#${SITE}/#g" dist/index.html

# staging (any branch other than main) must not show up in search engines
BRANCH="${CF_PAGES_BRANCH:-${WORKERS_CI_BRANCH:-main}}"
{
  echo "/*"
  if [ "$BRANCH" != "main" ]; then echo "  X-Robots-Tag: noindex, nofollow"; fi
  echo "  X-Content-Type-Options: nosniff"
  echo "  Referrer-Policy: strict-origin-when-cross-origin"
  echo "/video/*"
  echo "  Cache-Control: public, max-age=604800"
  echo "/img/*"
  echo "  Cache-Control: public, max-age=604800"
  echo "/audio/*"
  echo "  Cache-Control: public, max-age=604800"
} > dist/_headers
if [ "$BRANCH" != "main" ]; then
  printf "User-agent: *\nDisallow: /\n" > dist/robots.txt
  sed -i 's#<meta name="description"#<meta name="robots" content="noindex, nofollow">\n<meta name="description"#' dist/index.html
else
  # search engines and AI crawlers (GPTBot, ClaudeBot, PerplexityBot, Google-Extended …) are all welcome
  printf "User-agent: *\nAllow: /\n\nSitemap: ${SITE}/sitemap.xml\n" > dist/robots.txt
fi
echo "built dist/ for branch ${BRANCH}"
du -sh dist
