# PR115 image dispositions and code review —4 December2026

Review baseline:96374b8, still unmerged. This follow-up supersedes the earlier unverified explanation of the82/89 difference; earlier raw scans remain historical. [Detailed per-package dispositions](dispositions.json) retain all82 hosted High matches, vendor evidence, applicability, next action and explicit absence of organizational risk acceptance.

| Technical disposition | Raw High matches | Decision |
| --- | ---: | --- |
| Vendor fix installed; scanner disagreement |27|OpenSSL installed version meets the vendor fixed version. Keep raw matches and track feed correction; no VEX/custom ignore added.|
| Vulnerable component absent |2|Perl Pod::Text and Archive::Tar cannot load in the exact inspected image; the base interpreter alone does not supply the vulnerable modules. Reopen if dependencies change.|
| Active native-library risk |9|Six libstdc++ matches plus three SQLite matches remain open. libstdc++ is loaded; SQLite actually includes FTS5/session. Lack of a direct FTS5/changeset API is not a safety proof. Prioritize supported backports or a reviewed base/runtime change.|
| Runtime-precondition dependent |44|Local/privileged/CLI paths remain installed. Tested non-root/no-capabilities/no-new-privileges/read-only controls, empty fstab and default locale reduce relevant preconditions. This is conditional on configuration, not blanket non-applicability or accepted risk.|

## Resolve the catalog discrepancy

The same exported local image was cataloged using Windows and Linux Syft1.57.2, with the same overlap settings and no custom exclusions. The image config digest is identical. Windows gives131 entries/89 High; Linux gives123 entries/82 High using the unchanged Grype0.122.1 database. Linux inventory package tuples and High matches align with the hosted scan. Thus the discrepancy is reproduced catalog-platform overlap behavior, not eight additional installed packages.

Windows-only records include binary bash/gzip/OpenSSL and source aliases gcc-14/util-linux/libzstd/shadow/systemd alongside owning distro packages. The seven extra High matches are two gcc source aliases, four util-linux source aliases and one gzip binary-version signal. Dpkg ownership and Debian backport version evidence distinguish the gzip1.13 binary from patched Debian1.13-1+deb13u1. Both raw inventories are retained; scan counts were not edited to obtain a badge.

The canonical engineering comparison now uses the documented Linux tool image digest, no network or Docker socket, read-only image archive, and owned scratch space. This standardizes the measurement; it is not a new vulnerability remediation or risk waiver. Scanner/database and image identities are in the JSON.

## Review correction

Found and fixed a reproducible verifier resource/evidence defect: a host timeout left its daemon-owned Docker container running; a fresh nested output directory could also mask failure evidence. The revised verifier uniquely labels its container, cleans only matching owned resources on timeout/failure, fails closed when ownership/cleanup is uncertain, creates its output directory, preserves private failure logs and creates receipts exclusively. Real Docker reproduction observed one remaining owned container before the fix and zero after it. Five regression cases passed; all21 governed-image API checks passed again. Application dispatch/authentication/schema modules are unchanged by this follow-up.

Existing363-pass/2-skip and prior hosted CI results retain source96374b8; they are not relabelled as new-head passes. New-head CI is recorded separately in the PR and follow-up receipt. NAWA agreement remains pending. Existing-account workspace/data/settings and cloud infrastructure are unchanged. No merge is performed.

## Remaining dependency and next priority

Technical disposition is complete; remediation is not complete. The53 open native/control-dependent matches need supported vendor fixes or independently verified scope/control decisions before any deployment acceptance. Debian unstable fixes are not blindly mixed into this stable runtime. No organizational owner or risk approval is invented. Prioritize the nine active native-library matches, then validate the remaining conditional paths against the actual intended deployment. Keep the PR unmerged pending explicit authorization.
