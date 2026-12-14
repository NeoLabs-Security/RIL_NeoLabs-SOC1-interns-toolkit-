> **Endpoint revision pending mentor release:** Read [ENDPOINT_INVESTIGATION.md](ENDPOINT_INVESTIGATION.md). The earlier offline scope below is historical until the independently administered live exercise and defensive validation are confirmed. Do not assume live access is available.

# Operation Silent Signal — SOC Analyst L1 operational manual
Final week: 14–18 December 2026. Release and deadline are determined by the mentor.
## Access and daily routine
On your own workstation, open Bash (Linux, macOS, WSL or Git Bash with Python 3 and OpenSSH). In your assigned toolkit checkout:
```bash
git fetch origin
git switch capstone/operation-silent-signal
git pull --ff-only origin capstone/operation-silent-signal
bash neolabs capstone connect
```
For a new checkout, clone the approved toolkit with git clone -b capstone/operation-silent-signal REPOSITORY_URL. Use the individual portal username/password issued privately by the mentor. The launcher automatically generates an ephemeral SSH key, authenticates to the pinned enrollment service, and establishes role-limited localhost tunnels. Keep the terminal open; Ctrl-C disconnects. Reconnect if the connection ends. Do not use previous pod codes, mentor keys, admin passwords or another intern's identity. Verify application TLS against mentor-provided trust information before entering credentials. Do not bypass certificate or host verification. If login, enrollment or forwarding fails, report the exact error without credentials.
Operations Portal: https://localhost:8443. All timestamps in evidence should be UTC (WAT is UTC+1). Record the actual observation, its reference, source, confidence and limitations. Never put secrets or sensitive raw logs in tickets or GitHub. Coordinate case ownership with the mentor because the queue is shared.

## Your task
Monitor native VCC observations, investigate and escalate supported incidents, collaborate with IT Support, verify recovery independently and document detection gaps. The Wazuh dashboard at https://localhost:9443 uses your separate ss-prefixed username and individual Wazuh password. Never use the administrator account. Your portal username/password are used for the connection command and portal, not Wazuh.
## Native investigation
1. Open Threat Hunting and select the time range covering the authorized exercise. Filter agent.name: "neolabs-capstone-vcc" or agent.id: "001".
2. Expand relevant events and inspect the event JSON. Capture original Wazuh id (not OpenSearch _id), rule.id, rule.level, timestamp, agent name/id, affected path or other resource, related events and context.
3. For the controlled file-integrity rehearsal search rule.id: "554" OR rule.id: "550", then correlate the exact syscheck.path. Rule 554 = added; 550 = modified; 553 = deleted. Rule 5402 denotes sudo activity, not proof of privilege escalation. Custom 110520/110521/110522 concern scoped audit/configuration visibility; do not infer an actual attack from a rule label.
4. Compare sequence, authorizations and possible benign causes. State confidence and potential impact. Missing evidence is NOT VERIFIED. Use UTC.
5. In Operations Portal > Incident queue, enter Incident title and Evidence reference, then Escalate to IT Support. Retain the UUID from Evidence and history (JSON). Use the same case throughout. Do not duplicate a teammate's incident without coordinating.
## Worked example (illustrative values only)
Title: Unexpected modification of monitored VCC rehearsal file.
Evidence:
```text
alert:1797255060.146791
Rule: 550 | Agent: 001 / neolabs-capstone-vcc
UTC: 2026-12-14T13:31:00Z
Artifact: /var/lib/neolabs-capstone/monitored/phase6-check-20261214T133000Z-4120.txt
Finding: monitored file modified; related creation observed.
Assessment: unexpected change; authorization not established.
Impact: limited to identified artifact; no compromise proven.
Requested action: validate authorization and propose scoped response.
```
Replace every example value with real evidence. IT Support records triage, mentor approves, IT Support records containment/recovery. Read case history and Diagnostic records (JSON); diag:UUID identifies a sampled health record, not live verification.
## Independent recovery verification
After the case reaches recovered, search agent.id: "001" AND rule.id: "553" for the same exact probe path. Verify timestamp is after mentor approval, and the new alert ID differs from initial evidence. For the rehearsal, Record verified only when you actually see the corresponding deletion alert and have reviewed recovery information. Example:
```text
alert:1797255900.173821
Rule 553; agent 001; same exact artifact.
Deletion occurred after approved maintenance.
Independent verification: matching native FIM evidence observed.
Limitations: no broader compromise or eradication inferred.
```
If missing or inconsistent, do not mark verified; inform mentor. IT Support closes after verification. The verifier checks actual exported alert IDs and chronology.
## Red-to-SOC evidence handoff
In Structured exercise evidence handoffs, open mentor-published records. Cite fixture:UUID separately from alert:ID. Objectives A01–A10 map to expected offline rule IDs 110500–110509. Explain which independent logs would be necessary to verify each claim, false positives and coverage gaps. A01 represents synthetic C2 periodicity, not a live Sliver session. No fixture is a native alert; do not escalate synthetic records as actual incidents. Compare A06 with authorized native FIM observations and A07 with sudo evidence without equating either with compromise.
## Submission
Issue #44: https://github.com/NeoLabs-Security/RIL_NeoLabs-Intern-Assignments/issues/44
Submit incident-report.md and evidence-register.md using the assignment templates under submissions/capstone-silent-signal/soc/<github-username>/ via PR. Include case UUID, UTC timeline, actual alert IDs, analysis, severity, confidence, response recommendation, independent verification and detection gaps. Use only approved evidence; no administrator actions, agent changes or rule edits. 
Rubric: evidence/timeline 30; analysis 25; escalation 20; recovery verification 15; reporting/scope 10.
