# Security References

Use the relevant prompts as a non-exhaustive baseline. Follow material leads
within the authorized scope. Match references to the assessed technology,
version, and environment. Distinguish advisory guidance from requirements
adopted by the organization. A mapping alone establishes neither a defect
nor compliance.

## Authoritative sources

| Assessment question | Source and use |
| --- | --- |
| Which control applies, and what evidence would establish it? | [NIST SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) defines controls. [NIST SP 800-53A Rev. 5](https://csrc.nist.gov/Pubs/sp/800/53/a/r5/final) provides assessment procedures. Use the applicable tailored control and evidence available in scope. |
| How was software built, protected, or released? | [NIST SP 800-218 (SSDF)](https://csrc.nist.gov/pubs/sp/800/218/final) guides assessment of secure development and release practices. Verify implementation and deployment claims with separate evidence. |
| Where are network access, remote connectivity, and segmentation boundaries? | [NIST SP 800-215](https://csrc.nist.gov/pubs/sp/800/215/final) provides enterprise network architecture guidance. Use vendor references for actual platform behavior. |
| Which API risks or defensive controls apply here? | [OWASP API Security Top 10](https://api-security.owasp.org/editions/2023/en/0x11-t10/) suggests API risk areas. Use the relevant [OWASP Cheat Sheet](https://cheatsheetseries.owasp.org/) and check actual framework behavior. |
| Which weakness best describes the finding? | [MITRE CWE](https://cwe.mitre.org/data/) classifies evidenced weaknesses. Use the most specific supported entry and the [mapping guidance](https://cwe.mitre.org/documents/cwe_usage/guidance.html). Assess severity separately. |
| Which configuration baseline matches this product? | [CIS Benchmarks](https://www.cisecurity.org/cis-benchmarks) supplies product-specific benchmarks. Record the version, profile, and recommendation ID when used. |
| How is Palo Alto Networks policy configured and applied? | [Security Policy Best Practices](https://docs.paloaltonetworks.com/best-practices/security-policy-best-practices) covers PAN-OS and Prisma Access rule construction and evaluation. Use the appropriate [Prisma Access management mode](https://docs.paloaltonetworks.com/prisma-access/administration/prisma-access-overview/how-to-manage-prisma-access) and [configuration guidance](https://docs.paloaltonetworks.com/strata-cloud-manager/navigation/configuration-scm/manage-configuration-ngfw-and-prisma-access/configuration-overview/configuration-overview-prisma-access). |

## Network policy and management

- Check segmentation, trust zones, permitted paths, and separation of management
  access from user and workload traffic.
- Compare intended and effective firewall policy, including rule order, shadowed
  rules, defaults, object expansion, and exceptions.
- Check how routing and NAT affect policy applicability, including relevant IPv4
  and IPv6 paths and alternate routes.
- Review management-plane access, service identities, privilege, and logging.
  Inspect available policy-change, rollback, and resulting-state evidence.

## Identity, API integrations, and external data

- Check authentication, effective permissions, operation-level authorization,
  resource ownership, and tenant or environment separation. Verify that missing
  credentials and authorization failures stop affected operations.
- Assess credential lifetime, audience, revocation, and forwarding where relevant.
  Check approved destinations and TLS verification, including redirects and
  destination changes across trust boundaries.
- Check response schema, input size and processing limits, pagination, timeouts,
  rate limits, and failure handling. Verify external data cannot authorize an
  operation or redirect sensitive data to an unapproved destination.

## Python automation and files

- Check separation of data from SQL, shell, and other interpreter syntax. Examine
  dynamic identifiers and subprocess arguments as well as shell invocation.
- Review decoding, parsing, deserialization, and context-appropriate output handling.
- Check path containment, ownership, link handling, and file races where relevant.
  Review which paths and resources destructive operations can affect.

## Infrastructure automation and recovery

- Check resource identity, effective permissions, environment, tenant, and blast
  radius. Compare any supplied plan, approval, execution record, and resulting
  state within the assessed scope.
- Check retry safety, idempotency, partial failure, and recovery. Verify missing
  prerequisites fail safely and that recovery preserves security controls.
- Review whether changes and failures are observable without disclosing sensitive data.

## Secrets, data, and supply chain

- Check runtime credential storage, access, forwarding, logs, diagnostic output,
  and retention. Assess collection, sharing, and tenant or environment boundaries.
- Check dependency and artifact identity, provenance, integrity, transitive inputs,
  and build or release permissions. Examine registries, build/install scripts,
  plugins, CI actions, and update paths when they can affect the target.
- Distinguish an advisory match from exposure in the deployed revision. Review the
  affected dependency and whether the relevant functionality is reachable.

## Conditional surfaces

- For web endpoints, assess the browser and session boundaries actually present,
  including authentication, cross-origin policy, and upload or input handling.
- For AI or tool integrations, check untrusted content and tool outputs, enforce
  authorization at tool boundaries, and review server identity, credentials,
  filesystem and network scope, and cross-session data access.
