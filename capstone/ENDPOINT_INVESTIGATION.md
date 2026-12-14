## Live fallback scope
The known hash is a harmless locally compiled training process, not an actual implant. A01–A05 are mentor-executed fixed operations requested by red interns. A02 reads fictional account metadata (possibly rule 110607, not necessarily 110606); A03 starts/observes the shared training process; A04 lists training files; A05 changes a disposable training file. Record native evidence and limitations. Do not label the exercise as actual C2 compromise.

# Operation Silent Signal — endpoint response revision (pending live validation)
This endpoint-only revision supersedes the old ten-objective offline assignment after mentor approval. No network IDS is required. Native endpoint observations must be validated; an offline logtest is not a live detection.
## Rules
110600 level 12: registered executable hash running.
110601 level 10: registered hash in approved evidence directory.
110602 level 5: mentor response confirmed process exit.
110603 level 5: mentor response recorded file quarantine.
110604 level 10: containment pending; process did not exit.
110605 level 5: scoped lab-account execution; not proof of malicious activity.
110606 level 4: scoped account-file read; 110607 level 4: scoped lab file read. Neither proves discovery or intent.
Existing 550/553/554 file integrity, 5402 sudo and 110520–110522 audit rules remain. Old 110500–110509 fixtures are historical offline checks only.
## Investigation
Connect using bash neolabs capstone connect. Wazuh https://localhost:9443 with individual ss account; portal https://localhost:8443 with individual portal account. In Threat Hunting use agent.id: "001" AND rule.groups: "neolabs_capstone_endpoint". Review rule.id, original event id, timestamp, data.sha256, data.pid, data.parent_pid, data.executable, data.start_ticks and data.event_id when present. Match process observations and native FIM/audit events on exact host, path, UTC and identity. Scope execution observations to the mentor-approved account. A hash match establishes exact-byte identity only; it does not establish every action by a process or compromise beyond the known artifact. Discovery performed inside an existing process may not produce execve.
Open incident with alert:ACTUAL_ID, agent, rule, UTC, confirmed hash, PID, start ticks, executable, confidence and proposed containment. Avoid claiming a particular C2 activity from a generic process observation. Do not reveal mentor-only ground truth in advance. After IT records recovery, independently review actual response alerts 110602 and 110603 where applicable, a fresh independent mentor inspect result, FIM evidence and service health. Use actual alert:ID references; a missing repeat alert alone is not proof of removal. Escalate inconsistencies; don't verify until evidence supports it. The old phase7 verifier is only for the disposable FIM probe. Mentor uses export-endpoint-evidence.py and accept-endpoint-case.py for the new bounded response case.
## Five objectives (defensive analysis)
A01 system information discovery (T1082); A02 account discovery (T1087); A03 process discovery (T1057); A04 file/directory discovery (T1083); A05 modification of designated lab files (integrity). Record observed vs not verified for each, explain evidence and gaps. No network detection marks. No student rule edits or root access.
