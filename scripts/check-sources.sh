#!/usr/bin/env bash
# Source-provenance gate over docs/research/sources/MANIFEST.toml.
#
# Fails if:
#   0. the manifest is not valid TOML
#   1. a `retrieved` entry's file is missing
#   2. a file no longer hashes to its recorded sha256, or a sha256 is malformed
#   3. a file in docs/research/sources/ has no manifest entry
#   4. a citation is malformed, or any file outside the sources cites a key
#      the manifest lacks or marks `gated`
#
# Citations are written `[[source: <key>]]`, the key in lowercase letters,
# digits, `_` and `-`; the literal `<key>` is the placeholder used in prose.

set -uo pipefail
cd "$(dirname "$0")/.." || exit 1

SRC="docs/research/sources"
MANIFEST="$SRC/MANIFEST.toml"
fail=0

[ -f "$MANIFEST" ] || {
  echo "  FAIL $MANIFEST is missing"
  exit 1
}

tmp=$(mktemp -d)
: >"$tmp/unaccounted"
: >"$tmp/malformed"
trap 'rm -rf "$tmp"' EXIT

# key<TAB>file<TAB>sha256<TAB>status, one per [sources.*] block.
awk '
  /^\[sources\./ {
    if (key != "") print key "\t" file "\t" sha "\t" status
    key = $0; sub(/^\[sources\./, "", key); sub(/\]$/, "", key)
    file = ""; sha = ""; status = ""; next
  }
  /^file *=/   { v = $0; sub(/^file *= *"/, "", v);   sub(/"$/, "", v); file = v;   next }
  /^sha256 *=/ { v = $0; sub(/^sha256 *= *"/, "", v); sub(/"$/, "", v); sha = v;    next }
  /^status *=/ { v = $0; sub(/^status *= *"/, "", v); sub(/"$/, "", v); status = v; next }
  END { if (key != "") print key "\t" file "\t" sha "\t" status }
' "$MANIFEST" >"$tmp/entries"

# ── 0: valid TOML, and the parser sees the same keys as the awk ─────────────
cut -f1 "$tmp/entries" | LC_ALL=C sort >"$tmp/awk-keys"
command -v python3 >/dev/null || {
  echo "  FAIL python3 is not on PATH; devenv provides it"
  exit 1
}
if ! python3 - "$MANIFEST" >"$tmp/toml-keys" 2>"$tmp/toml-err" <<'PY'
import sys, tomllib
with open(sys.argv[1], "rb") as f:
    print("\n".join(sorted(tomllib.load(f)["sources"])))
PY
then
  echo "  FAIL $MANIFEST is not valid TOML: $(tail -n 1 "$tmp/toml-err")"
  exit 1
fi
if ! cmp -s "$tmp/awk-keys" "$tmp/toml-keys"; then
  echo "  FAIL the awk and a TOML parser read different [sources.*] keys:"
  diff "$tmp/awk-keys" "$tmp/toml-keys" | head -5 | sed 's/^/       /'
  fail=1
fi

# ── 1 & 2: retrieved entries exist and still hash ───────────────────────────
while IFS=$'\t' read -r key file sha status; do
  [ "$status" = "retrieved" ] || continue
  if [ ! -f "$SRC/$file" ]; then
    echo "  FAIL $key: status=retrieved but $SRC/$file is missing"
    fail=1
    continue
  fi
  got=$(shasum -a 256 "$SRC/$file" | cut -d' ' -f1)
  if [ "$got" != "$sha" ]; then
    echo "  FAIL $key: $file hashes $got, manifest says $sha"
    fail=1
  fi
done <"$tmp/entries"

# ── 2b: every sha256 is well-formed (external entries cannot be re-hashed) ──
# `cut`, not `read`: tab is IFS whitespace, so `read` would collapse the empty
# `file` field of an external entry and shift the columns.
while IFS= read -r line; do
  key=$(printf '%s' "$line" | cut -f1)
  sha=$(printf '%s' "$line" | cut -f3)
  status=$(printf '%s' "$line" | cut -f4)
  [ -n "$key" ] || continue
  [ "$status" = "gated" ] && continue
  case "$sha" in
  [0-9a-f]*) [ "${#sha}" -eq 64 ] || {
    echo "  FAIL $key: sha256 is ${#sha} chars, want 64"
    fail=1
  } ;;
  *)
    echo "  FAIL $key: sha256 is not lowercase hex: '$sha'"
    fail=1
    ;;
  esac
done <"$tmp/entries"

# ── 3: every source file is accounted for ────────────────────────────────────
cut -f2 "$tmp/entries" | grep -v '^$' | sort -u >"$tmp/known"
find "$SRC" -type f ! -name 'MANIFEST.toml' | while read -r f; do
  b=${f#"$SRC"/}
  grep -qxF "$b" "$tmp/known" || {
    echo "  FAIL $b is in $SRC/ with no manifest entry"
    echo x >>"$tmp/unaccounted"
  }
done
[ -s "$tmp/unaccounted" ] && fail=1

# ── 4: every citation is well-formed and resolves to a readable source ─────
cut -f1 "$tmp/entries" | sort -u >"$tmp/keys"
awk -F'\t' '$4 == "gated" { print $1 }' "$tmp/entries" | sort -u >"$tmp/gated"
find . \( -path ./.git -o -path ./.devenv -o -path ./.direnv -o -path ./docs/research/sources \) -prune \
  -o -type f \( -name '*.md' -o -name '*.py' -o -name '*.sh' -o -name '*.nix' -o -name '*.toml' \
  -o -name '*.yml' -o -name '*.yaml' -o -name '*.json' \) -print0 |
  xargs -0 grep -ohE '\[\[source:[^]]*\]\]' 2>/dev/null | sort -u >"$tmp/all"
grep -vxE '\[\[source: ([a-z0-9_-]+|<key>)\]\]' "$tmp/all" | while read -r bad; do
  echo "  FAIL malformed citation $bad (the key must be lowercase letters, digits, _ or -)"
  echo x >>"$tmp/malformed"
done
[ -s "$tmp/malformed" ] && fail=1
grep -xE '\[\[source: [a-z0-9_-]+\]\]' "$tmp/all" | sed -E 's/\[\[source: (.*)\]\]/\1/' | sort -u >"$tmp/cited"

# A scan that found nothing must not pass: the floor catches a broken `find`
# or a changed citation syntax.
cited_n=$(wc -l <"$tmp/cited" | tr -d ' ')
if [ "$cited_n" -lt 8 ]; then
  echo "  FAIL only $cited_n citations found; the scan is broken"
  exit 1
fi
while read -r c; do
  [ -n "$c" ] || continue
  grep -qxF "$c" "$tmp/keys" || {
    echo "  FAIL a citation names the key $c, which the manifest does not carry"
    fail=1
  }
  grep -qxF "$c" "$tmp/gated" && {
    echo "  FAIL a citation names the key $c, recorded as gated (never read)"
    fail=1
  }
done <"$tmp/cited"
echo "  ok   $cited_n citations resolve, $(wc -l <"$tmp/keys" | tr -d ' ') sources in manifest"

exit $fail
