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

published_release_run() {
  local tag=$1 refs sha runs run_id jobs
  refs=$(git ls-remote origin "refs/tags/$tag" "refs/tags/$tag^{}") || return
  sha=$(awk -v peeled="refs/tags/$tag^{}" '$2 == peeled {print $1; found=1} NR == 1 {first=$1} END {if (!found) print first}' <<< "$refs")
  [[ -n "$sha" ]] || return 0
  runs=$(gh api --method GET "repos/$GITHUB_REPOSITORY/actions/workflows/release-security.yml/runs" \
    -f branch="$tag" -f event=push -f head_sha="$sha" -F per_page=20 \
    --jq '.workflow_runs[].id') || return
  for run_id in $runs; do
    jobs=$(gh api --paginate --slurp \
      "repos/$GITHUB_REPOSITORY/actions/runs/$run_id/jobs?filter=latest&per_page=100") || return
    if jq -e 'any(.[].jobs[]; .name == "publish" and .conclusion == "success")' \
        <<< "$jobs" > /dev/null; then
      printf '%s\n' "$run_id"
      return 0
    fi
  done
}

write_release_badges() {
  local tag=$1 release='{}' url='' wheel='' provenance=unavailable sbom=unavailable
  local assets run_id='' quality=unavailable runtime=unavailable supply_chain=unavailable
  if [[ -n "$tag" ]]; then
    release=$(gh release view "$tag" --repo "$GITHUB_REPOSITORY" --json url,assets,body)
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
  if [[ "$provenance" == verified && "$sbom" == verified ]]; then
    run_id=$(published_release_run "$tag")
    if [[ -n "$run_id" ]]; then
      quality=passed
      runtime=passed
      supply_chain=passed
      if jq -e '.body | split("\n") | any(startswith("OS integration passed for ") and endswith(" not tested."))' \
          <<< "$release" > /dev/null; then
        quality=partial
      fi
    fi
  elif [[ "$provenance" == unverified || "$sbom" == unverified ]]; then
    supply_chain=unverified
  fi
  release_badge "Software Quality" "$quality" "$tag" > release-quality.json
  release_badge "Runtime Security" "$runtime" "$tag" > release-runtime.json
  release_badge "Software Supply Chain Security" "$supply_chain" "$tag" > release-supply-chain.json
  jq --arg tag "$tag" --arg url "$url" --arg wheel "$wheel" \
    --arg provenance "$provenance" --arg sbom "$sbom" \
    --arg run "$run_id" --arg quality "$quality" --arg runtime "$runtime" --arg supply_chain "$supply_chain" \
    '.release = {$tag, $url, $wheel, $provenance, $sbom, $run, $quality, $runtime, $supply_chain}' status.json > status.next
  mv status.next status.json
}

release_badge() {
  jq -n --arg label "$1" --arg status "$2" --arg tag "$3" '
    {schemaVersion: 1, $label,
     message: ((if $status == "passed" then "last release passed"
                elif $status == "partial" then "last release partially passed"
                else $status end) + if $tag == "" then "" else " · " + $tag end),
     color: (if $status == "verified" or $status == "passed" then "brightgreen"
             elif $status == "partial" then "orange"
             elif $status == "unverified" then "red" else "lightgrey" end)}
  '
}
