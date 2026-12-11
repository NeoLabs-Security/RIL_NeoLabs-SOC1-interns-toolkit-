# Operation Silent Signal — SOC foundation

One central Wazuh deployment, one monitored VCC Ubuntu host, individual least-privilege SOC users. Existing local-pod toolkit behavior is untouched.

## Offline rule tests
The capstone/fixture-rules.xml file detects explicitly labeled synthetic events only, not real C2. Its proposed rule IDs 110500–110509 must be checked for collisions in the selected manager before loading. Install in a dedicated test manager's custom rules directory after backup and validate using the supported wazuh-logtest tool; each line of fixtures.jsonl should map to its corresponding proposed rule. No fixture data in live scoring or production dashboards. Negative controls: change mode, scenario, host or signal and ensure the capstone rule does not match. No test manager has been deployed yet.

## Live evidence requirements
Monitor native auditd, authentication and sudo events, FIM, service logs, application health, independent network metadata and endpoint agent health. Build real detection rules only from validated raw evidence; do not use exercise fixture labels as proof of compromise. Correlate host, UTC time, source, process/account and event identifiers. Preserve evidence before containment. Report missing telemetry as a coverage gap.

## Handoff
Use an incident record with title, severity, affected host, UTC timestamps, event IDs, summary, evidence references and proposed response. IT Support owns approved actions; SOC confirms post-response activity and application health. Mentor holds ground truth.

References: https://documentation.wazuh.com/current/user-manual/ruleset/rules/custom.html and https://documentation.wazuh.com/current/user-manual/capabilities/system-calls-monitoring/audit-configuration.html
