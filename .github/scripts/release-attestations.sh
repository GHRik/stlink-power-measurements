#!/usr/bin/env bash
# Shared verification for the built artifact and the assets in GitHub Releases.

verify_provenance() {
  local wheel=$1 ref=$2
  shift 2
  gh attestation verify "$wheel" --repo "$GITHUB_REPOSITORY" \
    --signer-workflow "$GITHUB_REPOSITORY/.github/workflows/release-security.yml" \
    --source-ref "$ref" "$@"
}

verify_sbom() {
  local wheel=$1 sbom=$2 ref=$3 evidence
  shift 3
  evidence=$(gh attestation verify "$wheel" --repo "$GITHUB_REPOSITORY" \
    --signer-workflow "$GITHUB_REPOSITORY/.github/workflows/release-security.yml" \
    --source-ref "$ref" --predicate-type https://cyclonedx.org/bom --format json "$@") || return
  if ! jq -e --slurpfile sbom "$sbom" \
    'any(.[]; .verificationResult.statement.predicate == $sbom[0])' <<< "$evidence" > /dev/null; then
    printf 'The signed SBOM does not match %s\n' "$sbom" >&2
    return 1
  fi
}

latest_release_tag() {
  gh release list --repo "$GITHUB_REPOSITORY" --exclude-drafts --exclude-pre-releases \
    --limit 100 --json tagName,isLatest --jq '.[] | select(.isLatest) | .tagName'
}

write_release_badges() {
  local tag=$1 release='{}' url='' wheel='' provenance=unavailable sbom=unavailable
  local assets
  if [[ -n "$tag" ]]; then
    release=$(gh release view "$tag" --repo "$GITHUB_REPOSITORY" --json url,assets)
    url=$(jq -r '.url' <<< "$release")
    wheel=$(jq -r '[.assets[].name | select(test("^[A-Za-z0-9][A-Za-z0-9._+-]*\\.whl$"))] | if length == 1 then .[0] else empty end' <<< "$release")
    if [[ -n "$wheel" ]] && jq -e 'any(.assets[]; .name == "sbom.cdx.json")' <<< "$release" > /dev/null; then
      assets=$(mktemp -d)
      gh release download "$tag" --repo "$GITHUB_REPOSITORY" --dir "$assets" \
        --pattern "$wheel" --pattern sbom.cdx.json
      provenance=unverified
      sbom=unverified
      if verify_provenance "$assets/$wheel" "refs/tags/$tag"; then
        provenance=verified
      fi
      if verify_sbom "$assets/$wheel" "$assets/sbom.cdx.json" "refs/tags/$tag"; then
        sbom=verified
      fi
    fi
  fi

  release_badge "Release Provenance" "$provenance" "$tag" > release-provenance.json
  release_badge "Release SBOM" "$sbom" "$tag" > release-sbom.json
  jq --arg tag "$tag" --arg url "$url" --arg wheel "$wheel" \
    --arg provenance "$provenance" --arg sbom "$sbom" \
    '.release = {$tag, $url, $wheel, $provenance, $sbom}' status.json > status.next
  mv status.next status.json
}

release_badge() {
  jq -n --arg label "$1" --arg status "$2" --arg tag "$3" '
    {schemaVersion: 1, $label,
     message: ($status + if $tag == "" then "" else " · " + $tag end),
     color: (if $status == "verified" then "brightgreen"
             elif $status == "unverified" then "red" else "lightgrey" end)}
  '
}
