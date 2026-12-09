#!/usr/bin/env bash
# Builds local files only; does not publish anything. Requires Python 3.8+, git, npm, Node 20+.
# Usage: bash build-wiki.sh [--with-archives] [--site URL] [--output NEW_DIRECTORY]
set -euo pipefail
here="$(cd -- "$(dirname -- "$0")" && pwd)"
site='https://cr-chromium-24.github.io/GoobooWiki/'; archives=upstream; out="$PWD/gooboo-pages-preview"
while (($#)); do case "$1" in
 --site) site="$2"; shift 2;; --output) out="$2"; shift 2;; --with-archives) archives=local; shift;;
 *) echo "Unknown argument: $1" >&2; exit 2;; esac; done
[[ ! -e "$out" ]] || { echo "Output already exists; choose a new directory." >&2; exit 2; }
work="$(mktemp -d)"; trap 'if [[ -n "${work:-}" && -d "$work" ]]; then rm -rf -- "$work"; fi' EXIT
main_sha=8328a067805b6ddcd42fb29c9747b18d7de6730c; old_sha=30b132281dacc90a044bce68389205eced33349a
# A local clone can be supplied for an offline build when its npm dependencies are already cached.
remote="${GOOBOO_WIKI_SOURCE:-https://github.com/starysnow/GoobooWiki.git}"
git init -q "$work/repo"; git -C "$work/repo" fetch -q --depth=1 "$remote" "$main_sha"
if [[ "$archives" == local ]]; then git -C "$work/repo" fetch -q --depth=1 "${GOOBOO_WIKI_158_SOURCE:-$remote}" "$old_sha"; fi
build(){
 local version=$1 sha=$2 dest=$3 d="$work/$1"; mkdir -p "$d" "$dest"
 git -C "$work/repo" archive "$sha" .vitepress/config.mts .vitepress/theme about api-examples.md data index.md js pages public text toolscript package.json package-lock.json | tar -x -C "$d"
 python3 "$here/prepare-wiki.py" "$d" --site "$site" --version "$version" --archives "$archives"
 if [[ "$version" == 1.6.3 ]]; then
  # Install the shared reader only for the latest version. Each page gets its own data bundle.
  cp "$here/HordeOverview-1.6.3.vue" "$d/.vitepress/theme/components/OverviewReader.vue"
  cp "$here/horde-data-1.6.3.json" "$d/pages/horde/"
  python3 "$here/apply-overviews-1.6.3.py" "$d"
  cat > "$d/pages/horde/index.md" <<'HORDE_PAGE'
---
pageClass: full-width-page
---
<script setup>
import HordeOverview from '../../.vitepress/theme/components/OverviewReader.vue'
import hordeRows from './horde-data-1.6.3.json'
import HordeFAQ from '@/text/horde-faq.md'
import WikiPatchNotes from '@/text/v163-horde.md'
</script>

<WikiPatchNotes />

<TwoSectionsLayout>
  <template #data-section><HordeOverview :rows="hordeRows" /></template>
  <template #faq-section><HordeFAQ /></template>
</TwoSectionsLayout>
HORDE_PAGE
 fi
 (cd "$d"
  npm ci --ignore-scripts --no-audit --no-fund
  # Package the already lockfile-pinned upstream MathJax, avoiding an extra CDN dependency.
  mkdir -p public/wiki-vendor/mathjax
  cp -a node_modules/mathjax-full/es5/{tex-mml-chtml.js,input,output,a11y,adaptors,sre,ui} public/wiki-vendor/mathjax/
  cp node_modules/mathjax-full/LICENSE public/wiki-vendor/mathjax/LICENSE
  node toolscript/build-data-index.js
  node node_modules/vitepress/bin/vitepress.js build
 )
 cp -a "$d/.vitepress/dist/." "$dest/"
}
mkdir -p "$work/site"; build 1.6.3 "$main_sha" "$work/site"
if [[ "$archives" == local ]]; then build 1.6.0 "$main_sha" "$work/site/v1.6.0"; build 1.5.8 "$old_sha" "$work/site/v1.5.8"; fi
touch "$work/site/.nojekyll"; mkdir -p "$out"; cp -a "$work/site/." "$out/"; printf 'Static output: %s\n' "$out"
