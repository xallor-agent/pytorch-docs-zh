#!/bin/bash
# Run only as the unprivileged site owner. No scripts are executed from Git.
set -euo pipefail
cd /srv/pytorch-docs
exec 9>publish.lock
flock -n 9 || exit 0
export GIT_TERMINAL_PROMPT=0
repo="$PWD/repo.git"
cd public
old=$(readlink current || true)
switch_to() {
    ln -sfn "$1" .next
    mv -Tf .next current
}
case "${1:-sync}" in
  rollback)
    next=$(readlink previous)
    [[ $next =~ ^releases/[0-9a-f]{40}$ && -s $next/versions.json ]]
    rev=${next#releases/}
    ;;
  sync)
    ref=refs/heads/production
    rev=$(git -C "$repo" ls-remote --exit-code origin "$ref" | cut -f1)
    [[ $rev =~ ^[0-9a-f]{40}$ ]]
    next=releases/$rev
    [[ $next != "$old" ]] || exit 0
    if [[ ! -d $next ]]; then
        git -C "$repo" fetch --depth=1 --no-tags origin "$ref"
        [[ $(git -C "$repo" rev-parse FETCH_HEAD) == "$rev" ]]
        stage=$(mktemp -d releases/.stage.XXXXXXXX)
        trap 'rm -rf -- "$stage"' EXIT
        git -C "$repo" archive "$rev:site" | tar -xf - --no-same-owner -C "$stage"
        [[ -z $(find "$stage" -type l -print -quit) ]]
        for path in tutorials/index.html tutorials/sitemap.xml cppdocs/index.html cppdocs/search.html cppdocs/sitemap.xml BUILD-MANIFEST.txt versions.json; do
            test -s "$stage/$path"
        done
        docs=("$stage"/docs/*/)
        [[ -d ${docs[0]} ]]
        for dir in "${docs[@]}"; do
            test -s "$dir/index.html"
            test -s "$dir/search.html"
            test -s "$dir/sitemap.xml"
        done
        printf '%s\n' "$rev" > "$stage/deployed-revision.txt"
        chmod 755 "$stage"
        mv -T "$stage" "$next"
        trap - EXIT
    fi
    ;;
  *) exit 2 ;;
esac

probe() {
    curl --resolve pytorch.xallor.com:443:127.0.0.1 --fail --silent --show-error \
        --location --max-redirs 1 --max-time 15 "https://pytorch.xallor.com/$1"
}
check_site() {
    [[ $(probe deployed-revision.txt) == "$rev" ]] || return 1
    probe tutorials/index.html | grep '欢迎阅读 PyTorch 教程' >/dev/null || return 1
    probe cppdocs/index.html | grep 'PyTorch C++ API 中文文档' >/dev/null || return 1
    probe cppdocs/search.html | grep '搜索 PyTorch' >/dev/null || return 1
    probe versions.json | cmp -s - "$next/versions.json" || return 1
    for dir in "$next"/docs/*/; do
        [[ -d $dir ]] || return 1
        name=${dir%/}
        name=${name##*/}
        probe "docs/$name/index.html" | grep 'PyTorch 文档' >/dev/null || return 1
    done
}
switch_to "$next"
if ! check_site; then
    if [[ -n $old ]]; then switch_to "$old"; fi
    echo "Failed production check: $rev; restored $old" >&2
    exit 1
fi
if [[ -n $old && $old != "$next" ]]; then ln -sfn "$old" previous; fi
echo "Serving $rev"
for dir in releases/*; do
    if [[ $dir =~ ^releases/[0-9a-f]{40}$ && $dir != "$old" && $dir != "$next" ]]; then
        rm -rf -- "$dir"
    fi
done
