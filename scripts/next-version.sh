#!/usr/bin/env bash
# next-version.sh -- the next release version, derived from git.
#
# Releases are git tags of the form vMAJOR.MINOR.PATCH; the tag history *is*
# the release history, and the package version is read from it at build time
# (hatch-vcs). Nothing else stores a version.
#
# Usage:
#   scripts/next-version.sh [next]   the version the next release would get
#   scripts/next-version.sh last     the latest release tag's version (empty
#                                    if there is none yet)
#
# The bump is read from the commit subjects since the last release. main is
# squash-merged, so each subject is a PR title, and PR titles are checked
# against Conventional Commits (.github/workflows/lint-pr-title.yml):
#
#   major 0 (pre-1.0)
#     "feat:", "<type>!:" or a "BREAKING CHANGE:" footer  -> minor
#     anything else                                      -> patch
#   major >= 1
#     "<type>!:" or a "BREAKING CHANGE:" footer           -> major
#     "feat:"                                            -> minor
#     anything else                                      -> patch
#
# Below 1.0 a breaking change bumps only the minor version: SemVer treats 0.x
# as unstable, and reaching 1.0.0 should be a deliberate decision, not a side
# effect of a commit message. Bump to 1.0.0 by pushing the tag v1.0.0 by hand.
#
# A subject that doesn't parse counts as a patch rather than failing: the
# result may understate a change, but never blocks a release over a message.
set -euo pipefail

# The first release, when no release tag exists yet.
FIRST_VERSION="0.1.0"

last_version() {
    # Version sort, so v0.10.0 ranks above v0.9.0. Only exact vX.Y.Z tags
    # count; anything else (pre-releases, stray tags) is ignored. No tags is
    # the normal state before the first release, so grep finding nothing is
    # not an error.
    git tag --list 'v[0-9]*' --sort=-v:refname \
        | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' \
        | head -1 \
        | sed 's/^v//' || true
}

# The strongest signal among the commits since the last release:
# 2 = breaking, 1 = feature, 0 = anything else.
strongest_signal() {
    local range=$1 signal=0 subject
    # Subjects decide breaking (!) and feature; bodies only add the footer.
    while IFS= read -r subject; do
        if [[ $subject =~ ^[a-zA-Z]+(\([^\)]*\))?!: ]]; then
            echo 2
            return
        elif [[ $subject =~ ^feat(\([^\)]*\))?: ]]; then
            signal=1
        fi
    done < <(git log --format=%s ${range:+"$range"})
    if git log --format=%B ${range:+"$range"} | grep -qE '^BREAKING[ -]CHANGE: '; then
        echo 2
        return
    fi
    echo "$signal"
}

next_version() {
    local last major minor patch signal
    last=$(last_version)
    if [[ -z $last ]]; then
        echo "$FIRST_VERSION"
        return
    fi
    IFS=. read -r major minor patch <<<"$last"
    signal=$(strongest_signal "v${last}..HEAD")
    if ((major == 0)); then
        if ((signal >= 1)); then
            echo "0.$((minor + 1)).0"
        else
            echo "0.${minor}.$((patch + 1))"
        fi
    else
        case $signal in
            2) echo "$((major + 1)).0.0" ;;
            1) echo "${major}.$((minor + 1)).0" ;;
            *) echo "${major}.${minor}.$((patch + 1))" ;;
        esac
    fi
}

case ${1:-next} in
    next) next_version ;;
    last) last_version ;;
    *)
        echo "usage: next-version.sh [next|last]" >&2
        exit 64
        ;;
esac
