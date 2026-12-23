# Assessment Procedures

Read the sections relevant to the checks selected in the security assessment.
The main skill defines the authorization boundary and report requirements.

## Evidence and counterevidence

Trace each material path from actual callers and controlling identities through
effective authority, applicable controls, and sensitive operations to the affected
asset. Check where deployment settings, versions, or configuration differ from
what source code or design claims. Use scoped diffs, configuration, reviewed
plans, logs, and prior authorized results when available.

Try to defeat the claim with an upstream guard, a different supported caller,
a version or configuration mismatch, or safe failure behavior. Record the strongest
counterevidence and the specific missing fact that would change the conclusion.
A documented design can establish a design gap. Observed configuration and runtime
behavior require evidence from the relevant environment.

These techniques adapt defensive principles from [Trail of Bits context building](https://github.com/trailofbits/skills/blob/main/plugins/audit-context-building/skills/audit-context-building/SKILL.md),
[Trail of Bits false-positive checking](https://github.com/trailofbits/skills/blob/main/plugins/fp-check/skills/fp-check/SKILL.md),
and [OpenAI static finding assessment](https://github.com/openai/codex-security/blob/main/plugins/codex-security/references/static-finding-assessment.md).

Use a different source or analysis method to verify significant claims when
practical. For example, compare policy definitions with independently supplied
effective-policy evidence. If using an authorized reviewer, provide the agreed
scope and sanitized evidence. Two alerts alone do not establish independence.
Keep limitations explicit when confirming a defect from static evidence.

## Reviewer handoffs

Give each investigator its mode, a distinct question or scope, permitted evidence
and source references, approved targets and checks, exclusions, and data-handling
limits. Include the Git diff or history it needs, or a readable file that contains
it, and any organizational severity definitions.
Keep requests for diagnostics, external access, or additional authorization
with the main agent. For finding verification, share useful findings where they
avoid duplicate work.

Before granting direct access, consider what the reviewer could reach beyond
the intended evidence. If that access requires technical containment, verify
the relevant controls in the active runtime. Use permitted sanitized
evidence instead when it resolves the risk. If neither option is suitable,
leave the affected work with the main agent within the same authorization
and policy limits. Report the gap if the work cannot proceed.

For independent investigation, withhold your findings and suspicions until the
auditor returns its results. Then compare both sets and check the evidence for any
finding that only one of you reached.

For finding verification, provide the question, scoped primary evidence,
and known constraints first. Withhold the initial conclusion where practical
until the reviewer returns an initial assessment. If withholding it would hide
material evidence or force unnecessary repeat work, share it and state what the
reviewer verified independently. Compare the independent result with the initial
finding before reconciling it. Require each reviewer to return findings with
classification, severity, locations, supporting evidence, counterevidence or what
they checked for, assumptions, checks actually run, and unresolved gaps. Share results only within
the authorized scope and audience.

## Execution isolation

Assess whether the check executes target-controlled code, including through imports,
tests, builds, configuration, hooks, plugins, dependency resolution, or tool servers.
Check effective isolation before any approved execution of that kind:

- Use a disposable environment with OS-enforced controls, a least-privilege
  identity, and no host management socket or privileged mode.
- Mount only required inputs. Keep the assessed files read-only and use separate,
  disposable output space.
- Use synthetic fixtures and verify that no home directory, credential store,
  production secrets, or metadata service is inherited.
- Deny network access by default or limit it to explicitly approved destinations.
  Bound runtime, resource use, and process count, and define cleanup.

Verify actual mounts, privileges, and egress. A virtual environment isolates
dependencies and leaves filesystem, network, and process authority to the OS.
Use static inspection and report the gap if execution permission or effective
isolation is missing.

## Scanner selection and execution

Read relevant existing CI results, check configuration, tool documentation, and
scope before selecting tools. Choose the smallest approved set that addresses
material questions. Examples of families include static source analysis, dependency
advisory matching, and infrastructure configuration checks. Prefer relevant
existing evidence over redundant checks. Run selected checks when permitted,
available, and needed for the agreed assessment.

Check what each scanner reads, executes, writes, and transmits. Treat configuration
and plugins supplied by the target as untrusted. Review telemetry, registry and
database access, private package-name disclosure, and report destinations before use.
Use approved existing tools, rules, and databases. Preserve rules, suppressions,
thresholds, and the assessed target during the review.

Record tool and version, sanitized command, target revision, effective rules or
database age, exclusions, covered inputs, exit status, errors, and completion.
Account for skipped or unsupported files, parse failures, stale data, and timeouts.
Keep these outcomes distinct:

- **Not selected:** deliberately omitted from the relevant toolset.
- **Not applicable:** outside the assessment scope.
- **Unavailable:** the tool, rules, or required data are absent.
- **Blocked:** authorization, policy, isolation, or network controls prevent execution.
- **Unsuccessful:** the run failed or did not complete.
- **Completed:** report findings or no findings within the actual coverage.

Findings and execution errors may coexist. Inspect supporting evidence and counterevidence
for alerts before classifying them. Sanitize tool output before it reaches the
conversation and retain reports only as allowed by policy.

## Tool reference

These examples assume approved, already available versions and scoped,
authorized inputs. Use trusted configurations, rules, and data. Prefer existing
evidence when it answers the question. Tool options do not establish isolation or
permission to transmit data. Apply the execution and output controls above.

- **Bandit — Python security patterns.** Example `bandit -r --ini "$TRUSTED_INI" -c "$TRUSTED_YAML" "$TARGET"`.
  Use for AST-based checks on scoped Python source. Its rules have limited context
  and do not demonstrate runtime behavior. Explicit settings avoid automatic
  discovery of target `.bandit` configuration. Use trusted plugins and protect
  reports that quote source. [Bandit CLI](https://bandit.readthedocs.io/en/latest/man/bandit.html) ·
  [Configuration discovery](https://github.com/PyCQA/bandit/blob/main/bandit/cli/main.py)
- **Semgrep — rule-based static analysis.** Example `semgrep scan --oss-only --config "$LOCAL_RULES" --metrics=off --disable-version-check --no-secrets-validation "$TARGET"`.
  Use reviewed local rules for the supported languages in scope. Record effective
  rules, ignores, skipped files, and parse failures. Local OSS coverage depends on
  the rules and engine. Guard against remote rule fetching, hosted analysis, and
  source excerpts in output. [Semgrep CLI](https://docs.semgrep.dev/cli-reference) ·
  [Trail of Bits Semgrep coverage guidance](https://github.com/trailofbits/skills/blob/main/plugins/static-analysis/skills/semgrep/SKILL.md)
- **pip-audit — Python dependency advisories.** Example `pip-audit --disable-pip --no-deps -r "$PINNED_REQUIREMENTS"`.
  Use an approved, reviewed inventory of exact package pins with no index directives,
  URLs, or local paths. The example disables pip resolution but still sends package
  metadata to the advisory service. Use only an approved service with authorized
  egress or record the gap. Advisories alone leave deployment and reachability
  unverified. Ordinary dependency resolution can execute code.
  [pip-audit options and security model](https://github.com/pypa/pip-audit#security-model)
- **Gitleaks — local secret-pattern detection.** Example `gitleaks dir --config "$TRUSTED_TOML" --redact=100 "$TARGET"`.
  Use on an approved file scope. Git history requires its own scoped review.
  Account for effective excludes and suppressions. Pattern coverage is incomplete,
  and a match does not establish credential validity. Keep debug and trace output
  off and report only sanitized identifiers and locations.
  [Gitleaks modes and flags](https://github.com/gitleaks/gitleaks) ·
  [Diagnostic logging behavior](https://github.com/gitleaks/gitleaks/blob/master/detect/detect.go)
- **Trivy — dependency and IaC findings in local files.** Use approved, compatible
  cached advisory data and checks. Use a protected disposable cache so writes
  stay outside the target and the canonical cache. Record data age, ecosystem and
  parser coverage, and misses caused by offline or missing inputs. The CLI's
  offline setting addresses dependency requests. Egress restrictions, update and
  telemetry settings, and reviewed configuration still matter.
  [Filesystem CLI](https://trivy.dev/docs/latest/guide/references/configuration/cli/trivy_filesystem/) ·
  [Air-gap limitations](https://trivy.dev/docs/v0.72/guide/advanced/air-gap/)

  ```sh
  trivy fs --config "$TRUSTED_YAML" --cache-dir "$SCOPED_CACHE" \
    --scanners vuln,misconfig --offline-scan --skip-db-update --skip-java-db-update \
    --skip-check-update --skip-version-check --disable-telemetry "$TARGET"
  ```

- **Batfish — modeled network policy.** On an existing approved isolated service,
  select the authorized preloaded snapshot and scope the query, for example
  `bf.q.filterLineReachability(nodes=APPROVED_NODES, filters=APPROVED_FILTERS).answer()`.
  Use it to check shadowed or empty firewall rules in the model. Inspect parsing
  and unsupported features before interpreting results. A snapshot represents
  supplied configuration and assumptions. Protect returned rule contents and
  service artifacts. Snapshot upload and initialization are separate operations.
  [Selecting snapshots](https://batfish.readthedocs.io/en/latest/notebooks/interacting.html) ·
  [Filter queries](https://batfish.readthedocs.io/en/latest/notebooks/filters.html)
- **PAN-OS and Prisma Access — native configuration and policy evidence.** Prefer
  supplied snapshots, effective-rule evidence, Policy Optimizer exports, or
  existing Best Practice Assessment reports. For explicitly approved read-only
  nonproduction access, examples include a PAN-OS XML request with
  `type=config&action=show&xpath=<approved-node>` for active configuration
  (`action=get` retrieves candidate configuration) or a Strata Cloud Manager
  `GET /config/security/v1/security-rules?folder=<approved-folder>` with applicable
  rule-position filters and pagination. Confirm management mode, tenant, folder,
  revision, inherited rules, and data sensitivity. Configurations and reports can
  include confidential policy details. Usage statistics depend on the observation
  window. A new BPA configuration upload is an external data transfer and requires
  separate authorization. [PAN-OS XML actions](https://docs.paloaltonetworks.com/ngfw/api/pan-os-xml-api-request-types-and-actions) ·
  [Scoped SCM requests](https://pan.dev/scm/docs/api-best-practices/) ·
  [Configuration snapshots](https://docs.paloaltonetworks.com/strata-cloud-manager/navigation/configuration-scm/operations/config-snapshot) ·
  [Policy Optimizer](https://docs.paloaltonetworks.com/best-practices/security-policy-best-practices/security-policy-best-practices/deploy-security-policy-best-practices/policy-optimizer-best-practices) ·
  [Posture Check APIs](https://pan.dev/scm/api/config/posture-management/checks/posture-check-apis-introduction/)
