# Native log survey — 2026-12-17

Ratios only, and the three totals of the sample, from `prototype/survey.py` on a copy of the native logs of one
machine, made on 2026-12-17 and read without a change (task T0.35), and from the core (the files of `src/` at
`fbb2ac0`) run on the same copy with a temporary home and a temporary store. The prototype is the files of
`prototype/` as task T0.35 lands them, unchanged since the runs. The outputs of the prototype are
`prototype/out/survey-2026-12-17.md` and `prototype/out/validation-2026-12-17.md` (not tracked); they hold the
absolute values. No value of a free-text field, no personal path, no name of a project. The names of the versions, of
the record types, of the keys, and of the models are facts of the format. The core against the prototype on the same
copy is [validation-2026-12.md](validation-2026-12.md).

## The sample

868 files and 358,054 records; 0 lines are not valid JSON (no file without a valid line, no last line without its
line break).

- The roots: the folder of native logs of Claude Code (`cc/`) holds 95.5 % of the files, 99.1 % of the records, and
  97.1 % of the size; the folders of the desktop application (`desktop/<n>/`, numbered by sort, 95.7 % of them with
  files) hold 4.5 % of the files, 0.9 % of the records, and 2.9 % of the size. Main files are 17.3 % of the files,
  files of subagents 82.7 %.
- The range: 2026-02-24 to 2026-12-17, the same in UTC and in the local days of the machine; `cc/` from 2026-11-18,
  the desktop from February to April 2026 and one day of July.
- The versions (the first record of each file that shows one), as shares of the files: `2.1.332` 35.9 %, `2.1.329`
  20.4 %, `2.1.348` 8.2 %, `2.1.334` 6.1 %, `2.1.345` 5.1 %, `2.1.347` 4.4 %, `2.1.328` 4.1 %, `2.1.340` 3.1 %,
  `2.1.336` 2.6 %, `2.1.341` 2.4 %, `2.1.92` 2.2 %, `2.1.346` 1.6 %, `2.1.327` 0.9 %, `2.1.78` 0.8 %, `2.1.51` 0.5 %,
  `2.1.322` 0.5 %, `2.1.64` 0.3 %, `2.1.111` 0.2 %, `2.1.49` 0.2 %, `2.1.202` 0.1 %; no version 0.2 %. The versions
  `2.1.322` to `2.1.348` are those of `cc/`, the versions `2.1.49` to `2.1.202` those of the desktop.
- The entry points (the first record of each file that shows one): `cli` 95.4 %, `local-agent` 3.3 %, none 1.3 %.

## The record types by version

Counted by the top-level key `type` after a JSON parse of each line. Shares of all records: `assistant` 34.84 %,
`user` 20.46 %, `api-request` 14.92 %, `api-request-blob` 8.89 %, `attachment` 5.32 %, `last-prompt` 2.29 %, `mode`
2.24 %, `permission-mode` 2.24 %, `atis-latch` 2.24 %, `queue-operation` 1.41 %, `ai-title` 1.06 %, `session-owner`
0.80 %, `api-request-route` 0.71 %, `bridge-session` 0.67 %, `file-history-delta` 0.48 %, `system` 0.37 %,
`tools-used` 0.32 %, `api-request-shape` 0.31 %, `file-history-snapshot` 0.25 %, `cost-state` 0.10 %, `agent-name`
0.06 %, `progress` 0.016 %, `continued-in` 0.006 %, `pr-link` 0.001 %, `fork-context-ref` 0.001 %, `custom-title`
0.001 %.

By version, the share of each type among the records of the version (the order is that of the counts):

| Version | Share of all records | `assistant` | `user` | `api-request` | `attachment` | `system` | `api-request-shape` |
|---|---|---|---|---|---|---|---|
| `2.1.332` | 29.54 % | 46.57 % | 26.10 % | 19.60 % | 6.76 % | 0.55 % | 0.42 % |
| `2.1.329` | 11.08 % | 46.31 % | 26.27 % | 19.09 % | 7.16 % | 0.62 % | 0.54 % |
| `2.1.348` | 7.10 % | 46.99 % | 27.57 % | 19.26 % | 5.36 % | 0.40 % | 0.41 % |
| `2.1.345` | 5.95 % | 45.21 % | 28.74 % | 19.40 % | 6.13 % | 0.26 % | 0.26 % |
| `2.1.334` | 5.46 % | 42.68 % | 26.97 % | 23.78 % | 5.93 % | 0.30 % | 0.33 % |
| `2.1.336` | 3.31 % | 42.67 % | 27.41 % | 20.11 % | 9.20 % | 0.32 % | 0.30 % |
| `2.1.341` | 3.30 % | 45.55 % | 27.10 % | 21.16 % | 5.72 % | 0.18 % | 0.30 % |
| `2.1.346` | 2.52 % | 46.33 % | 27.48 % | 21.04 % | 4.59 % | 0.28 % | 0.28 % |
| `2.1.340` | 2.38 % | 43.53 % | 25.24 % | 20.14 % | 10.46 % | 0.26 % | 0.38 % |
| `2.1.328` | 2.13 % | 44.65 % | 27.62 % | 15.53 % | 10.99 % | 0.66 % | 0.55 % |
| `2.1.347` | 1.91 % | 37.96 % | 25.55 % | 20.07 % | 14.29 % | 1.32 % | 0.82 % |
| `2.1.92` | 0.51 % | 58.47 % | 40.83 % | — | 0.65 % | 0.05 % | — |
| `2.1.327` | 0.48 % | 42.40 % | 26.22 % | 14.79 % | 14.27 % | 1.80 % | 0.52 % |
| `2.1.322` | 0.22 % | 46.00 % | 26.38 % | 14.62 % | 11.62 % | 0.62 % | 0.75 % |
| `2.1.78` | 0.18 % | 50.40 % | 40.19 % | — | — | — | — (`progress` 9.41 %) |
| `2.1.51`, `2.1.49`, `2.1.202` | 0.16 % | 61 to 67 % | 33 to 38 % | — | — | — | — |
| `2.1.111`, `2.1.64` | 0.04 % | 53 to 55 % | 37 to 43 % | — | 0 to 10 % | 0 to 2 % | — |

The records without `version` are 23.75 % of all, the types that Claude Code writes without it, as shares of them:
`api-request-blob` 37.4 %, `last-prompt` 9.6 %, `mode` 9.4 %, `permission-mode` 9.4 %, `atis-latch` 9.4 %,
`queue-operation` 5.9 %, `ai-title` 4.5 %, `session-owner` 3.4 %, `api-request-route` 3.0 %, `bridge-session` 2.8 %,
`file-history-delta` 2.0 %, `tools-used` 1.4 %, `file-history-snapshot` 1.1 %, `cost-state` 0.4 %, `agent-name`
0.2 %, and `continued-in`, `pr-link`, `fork-context-ref`, and `custom-title` under 0.1 % each.

## `promptSource` and `turnOrigin` beside the origin kinds

The `user` records without `tool_result` and without `isMeta` of the main files (0.24 % of all records; the shares of
the table are over them), by value names; the class of the text is plain, a known tag, another tag by its name, or the
interruption prefix:

| `origin.kind` | `promptSource` | `turnOrigin` | Class of the text | Share |
|---|---|---|---|---|
| `human` | (absent) | `human` | a tag `command-message` | 23.73 % |
| `task-notification` | `system` | `task_notification` | a known tag | 21.30 % |
| `human` | `typed` | `human` | plain | 16.20 % |
| `human` | `typed` | `human` | a tag `pasted_content` | 11.23 % |
| `task-notification` | `system` | (absent) | a known tag | 8.56 % |
| `human` | `queued` | `human` | plain | 2.89 % |
| (absent) | (absent) | (absent) | plain | 2.89 % |
| (absent) | (absent) | (absent) | a tag `command-name` | 2.78 % |
| (absent) | (absent) | `human` | plain | 2.20 % |
| (absent) | (absent) | (absent) | a known tag | 1.74 % |
| `human` | `suggestion_accepted` | `human` | plain | 1.50 % |
| (absent) | (absent) | (absent) | the interruption prefix | 1.39 % |
| (absent) | (absent) | `human` | a known tag | 1.04 % |
| `human` | `queued` | `human` | a tag `pasted_content` | 0.93 % |
| (absent) | (absent) | (absent) | a tag `uploaded_files` | 0.69 % |
| `human` | (absent) | (absent) | a tag `command-message` | 0.58 % |
| (absent) | (absent) | `peer` | plain | 0.23 % |
| (absent) | (absent) | `task_notification` | plain | 0.12 % |

`promptSource` takes `typed`, `queued`, `suggestion_accepted`, or `system`, and sits only on records that hold
`origin`; `turnOrigin` takes `human`, `peer`, or `task_notification`, and sits also on 27.4 % of the records without
`origin`. The same records of the files of subagents (0.21 % of all records, 46.5 % of the two kinds together) hold
none of `origin`, `promptSource`, and `turnOrigin`; their text is plain for 97.2 % and starts with the interruption
prefix for 2.8 %. The records that hold `origin` are 0.43 % of all, and every one names its kind: `peer` 37.8 %,
`human` 31.9 %, `task-notification` 19.2 %, `coordinator` 11.0 %.

## The attachments by type and by key names

The `attachment` records are 5.32 % of all; the share of a type is over the attachments, and the keys are those of
depth one with the JSON type of their value:

| Type | Share | Keys of depth one |
|---|---|---|
| `deferred_tools_record` | 17.15 % | `entries`: array, `toolInputCopies`: array |
| `prompt_snapshot` | 9.25 % | `cliPrefix`, `contextRendering`: string; `cutAtBoundary`, `echoWireToolInputs`, `inlineTools`, `keptReminders`, `reminderFold`, `systemTurns`, `toolChangeHeader`: boolean; `systemPrompt`, `tools`: array |
| `environment` | 8.70 % | `changes`: array, `snapshot`: object |
| `queued_command` | 8.32 % | `commandMode`, `delivery_id`, `humanTurn`, `isMeta`, `origin`, `prompt`, `reminderId`, `resultEndsInWaitingNote`, `rowSource`, `runId`, `source_uuid`, `timestamp`, `toolsUsedDelta`, `usage`, `forwardedIntent` |
| `deferred_tools_delta` | 6.97 % | `addedLines`, `addedNames`, `causeNeutral`, `failedMcpServers`, `loadedBeforeSummaryNames`, `loadedNames`, `pendingMcpServers`, `readdedNames`, `removedNames`, `runsAgainNames`, `surfacedDefinitions`, `surfacedNames`, `wireHiddenNames` |
| `mcp_instructions_delta` | 5.47 % | `addedBlocks`, `addedNames`, `removedNames`: array |
| `model` | 5.01 % | `identity`: object, `text`: string |
| `instructions` | 4.76 % | `besideToolResults`, `changed`, `sendAgain`: boolean; `files`: array; `reason`: string |
| `date` | 4.65 % | `changed`: boolean, `date`: string |
| `remote_session_change` | 4.58 % | `commit`, `pr`: string; `managedCommit`, `managedPr`, `sendUserFileHint`: boolean; `url`: string or null |
| `session_context` | 4.55 % | `changed`, `withdrawsEmail`: boolean; `context`: object; `reason`: string |
| `agent_listing_delta` | 4.00 % | `addedLines`, `addedTypes`, `builtInPluginTypes`, `builtInTypes`, `removedTypes`: array; `isInitial`, `showConcurrencyNote`: boolean |
| `skill_listing` | 4.00 % | `content`: string; `digests`, `names`: array; `isInitial`: boolean; `skillCount`: number |
| `edited_text_file` | 3.33 % | `displayPath`, `filename`, `snippet`: string; `rereadEntry`: object |
| `auto_mode` | 1.61 % | `approvalWording`, `autoModeConsentFlow`, `bashFirst`, `bypass`, `finishExposedWork`, `steerOnly`, `stopOwnProgramsOnly`: boolean; `bashFirstSteer`: string |
| `credential_org` | 1.49 % | `organizationUuid`: string, `thenUnnamed`: boolean |
| `command_permissions` | 1.42 % | `allowedTools`: array |
| `hook_additional_context` | 0.87 % | `content`: array; `hookEvent`, `hookName`, `toolUseID`: string; `isOwnText`, `isStartup`: boolean |
| `hook_success` | 0.86 % | `command`, `content`, `hookEvent`, `hookName`, `stderr`, `stdout`, `toolUseID`: string; `durationMs`, `exitCode`: number |
| `silent_turn_reminder` | 0.60 % | `text`: string |
| `compact_file_reference` | 0.50 % | `displayPath`, `filename`: string; `pathOnly`: boolean |
| `file` | 0.40 % | `content`, `savedCopyFraming`: object; `displayPath`, `filename`: string |
| `auto_mode_rules` | 0.35 % | `text`: string |
| `critical_system_reminder` | 0.25 % | `content`: string; `finishedAgents`, `onlyAsSystemMessage`: boolean |
| `session_cron_carry` | 0.14 % | `tasks`: array |
| `total_tokens_reminder` | 0.11 % | `text`: string |
| `task_status` | 0.11 % | `canContinueAgent`: boolean; `deltaSummary`: string or null; `description`, `outputFilePath`, `status`, `taskId`, `taskType`: string; `shell`: object |
| `goal_status` | 0.10 % | `condition`, `reason`: string; `met`, `sentinel`: boolean |
| `invoked_skills` | 0.10 % | `skills`: array |
| `advisor_tool` | 0.09 % | `available`: boolean; `model`, `toolChange`: string |
| `read_truncation_notice` | 0.08 % | `banner`, `toolUseID`: string |
| `thinking_drop` | 0.04 % | `blockHashes`: array; `clientChange`, `newlyDropped`: object; `firstReportForThreadInProcess`: boolean; `model`, `querySource`, `requestId`: string; `thinkingBlocksSent`, `thinkingTurnsSent`: number |
| `plan_mode` | 0.04 % | `isSubAgent`, `planExists`: boolean; `planFilePath`, `reminderType`: string |
| `diagnostics` | 0.03 % | `files`: array, `isNew`: boolean |
| `task_reminder` | 0.03 % | `content`: array, `itemCount`: number |
| `plan_mode_exit` | 0.02 % | `planExists`: boolean, `planFilePath`: string |
| `skill_mention` | 0.02 % | `skillName`: string |
| `dynamic_skill` | 0.01 % | `displayPath`, `skillDir`: string; `skillNames`: array |

Every type also holds `type`: string. The three types that the plan of the task names are present:
`remote_session_change`, `queued_command`, and `session_context`, which sits in each file, main or of a subagent.
The deeper key paths are in the output of the survey.

## The fields that the adapter reads

The events of the temporary store, joined to the records by the native identifier inside a session
(`survey.py --events`): 99.9 % of the events hold a native identifier; 97.0 % join a record; 2.8 % do not, for a
cause that the survey does not name (the candidates are the copies of the forks, whose event belongs to the original,
and the identifiers that the survey builds otherwise than the adapter); 0.12 % hold none, each a `queued_message`.
On the records joined: `sessionId`, `version`, `cwd`, and `gitBranch` 100.00 %, `entrypoint` 99.67 %, `agentId`
68.94 % (the records of the subagents). Before any join, on the records of the types that give events: `sessionId`
100.00 %, `version`, `cwd`, and `gitBranch` 97.50 %, `entrypoint` 97.20 %, `agentId` 67.09 %; the shares under
100 % are the records of the files that show no `version`, and the records that give no event. The invocation is
`interactive` for 99.4 % of the prompts and `unknown` for the rest (the files without an entry point); no event is of
a headless invocation. Every event carries the tool `claude-code`: the roots of the desktop are recorded under
`claude-code`, which reads a folder of native logs as it stands.

## The forks

- 3.68 % of the native identifiers (`uuid`, `message.id`, the `id` of a `tool_use` block) sit in the files of two
  sessions or more. The sessions of a pair that shares identifiers are 8.0 % of the sessions; the shared identifiers
  of each pair, from the largest, are 29.9 %, 29.6 %, 28.1 %, 7.6 %, 2.4 %, and 2.4 % of them.
- For 66.7 % of the pairs one session alone holds records of its own inside the time range of the shared ones: its
  original is found. For 33.3 % both do: the order of the identifiers decides, and the adapter warns
  `fork_original_unknown`. No pair has neither.
- The copies of a record that differ give the warning `record_copies_differ` (93.4 % of the warnings).
- The events with `forked_from` (an object with `instant` and `session_id`) are 2.1 % of the events: `tool_call`
  36.7 %, `tool_result` 36.7 %, `agent_output` 25.2 %, `prompt` 0.9 %, `notification` 0.4 %, `queued_message` 0.1 %.
  Their `forked_from.session_id` names as many originals as 83.3 % of the pairs: the other pair gives no event after
  its fork instant (no pair shares a session with another).

## The baseline of the format, December 2026

The state against which a later survey reads a change: the record types by version (above), the entry points and the
origin kinds (above), and the key paths of each type with the JSON type of their values, in the output of the survey
(section Key paths). As shares of the key paths: `assistant` 95.5 % (the keys of the inputs and of the results of the
tools), `attachment` 1.9 %, `api-request-shape` 1.4 %, `user` 0.7 %, every other type under 0.2 %; 1.7 % of the paths
hold a key that is data (`<key>`). The main keys of depth one of the types that give events (the whole list is in
the output of the survey), each with the share of the records of its type that hold it when not every record does
(every record holds `type`):

- `assistant`: `message`: object; `cwd`, `gitBranch`: string; `isSidechain`: boolean; `parentUuid`: string (null
  under 0.1 %); `effort`: string 98.4 %; `apiBlockIndex`: number 98.4 %; `perTurnEffort`: string or null 98.5 %;
  `agentId` 68.2 % (the subagents), `entrypoint` 99.7 %, `attributionAgent` 67.3 %, `attributionSkill`: string
  21.3 %, `madeBy` 98.3 %, `advisorModel` 1.6 %; the keys of an API error (`apiError`, `apiErrorStatus`,
  `apiErrorType`, `apiErrorParams`, `error`, `isApiErrorMessage`, `failedResponseHadNoToolCall`) 0.1 to 0.2 %;
  `namesPlanFile` 0.011 %, `isAbortedMidStream` 0.006 %, `isUnmetered` 0.0008 %.
- `user`: `message`: object; `cwd`, `gitBranch`, `isSidechain`; `parentUuid`: string (null 1.0 %);
  `permissionDecision`: object 92.8 %, `isMeta`: boolean 2.8 %, `agentId` 69.4 %, `origin`: object 2.1 %,
  `entrypoint` 99.7 %, `classifierBoundary`: boolean 29.2 %, `permissionMode`: string 1.6 %; under 0.4 % each:
  `isCompactSummary`, `isVisibleInTranscriptOnly`: boolean, `promptId`, `brief`, `ownNote`, `holdsPersonsWords`,
  `interruptedBySendNow`, `interruptedMessageId`, `invokedSkill`, `mcpMeta`, `feedbackTyped`, `hookText`.
- `queue-operation`: `operation`, `sessionId`, `timestamp`: string; `content`: string 80.0 %, `reason` 29.6 %,
  `commandUuid` and `deliveryId` 28.8 %.
- `system`: `subtype`, `cwd`, `gitBranch`, `isSidechain`, `sessionId`, `timestamp`; `isMeta`: boolean 98.2 %;
  `durationMs`, `messageCount`: number 79.5 %; `content` 20.3 %, `slug` 18.1 %, `level` 14.6 %,
  `pendingBackgroundAgentCount` 59.1 %, `compactMetadata`: object 2.9 %, the keys of a hook 0.2 %.

The types without `version` hold `sessionId`: string, and these other keys of depth one: `continued-in`
(`continuedInSessionId`, `timestamp`), `fork-context-ref` (`agentId`, `contextLength`: number, `parentLastUuid`,
`parentSessionId`), `api-request-route` (`credential`, `provider`), `session-owner` (`accountUuid`,
`organizationUuid`, `via` 36.6 %), `bridge-session` (`bridgeSessionId`, `ownerAccountUuid`, `ownerOrganizationUuid`,
`lastSequenceNum`: number), `last-prompt` (`lastPrompt` and `leafUuid` on most of them, `explicit`, `rewound`:
boolean, `cutUuid`), `atis-latch` (`atis`), `mode` (`mode`), `permission-mode` (`permissionMode`), `tools-used`
(`tools`: array), `cost-state` (`modelUsage`: object, `startTime`, `totalAPIDuration`,
`totalAPIDurationWithoutRetries`, `totalCostUSD`, `totalDuration`, `totalLinesAdded`, `totalLinesRemoved`,
`totalToolDuration`: number, `hasUnknownModelCost`: boolean), `agent-name` (`agentName`), `custom-title`
(`customTitle`), `pr-link` (`prNumber`: number, `prRepository`, `prUrl`, `timestamp`), `ai-title` (`aiTitle`),
`file-history-snapshot` (`messageId`, `snapshot`: object, `isSnapshotUpdate`: boolean), `file-history-delta`
(`messageId`, `snapshotMessageId`, `timestamp`, `trackingPath`, `backup`: object), `api-request-shape`
(`shapeHash`, `shape`: object), `api-request-blob` (`hash`: string, `message`: object, `agentId`). Two types with a
`version`: `progress` (`uuid`, `parentUuid`, `timestamp`, `sessionId`, `agentId`, `cwd`, `gitBranch`, `entrypoint`,
`slug`, `userType`, `toolUseID`, `parentToolUseID`: string, `isSidechain`: boolean, `data`: object with `command`,
`hookEvent`, `hookName`, `type`) and `api-request` (`id`, `sessionId`, `timestamp`, `version`, `querySource`,
`requestDigest`, `shapeHash`, `base`: string, `keep`: number, `cacheControl`, `tail`: array, `params`, `thread`:
object, `agentId`, `account`, `echoWireToolInputs`: boolean).

The models of the `assistant` records: `glm-5.4` 47.2 %, `claude-opus-5-5` 23.5 %, `glm-5.3-flash` 15.3 %, `glm-5.3`
11.5 %, `claude-sonnet-5-5` 0.8 %, `claude-opus-4-6` 0.6 %, `claude-haiku-4-5-20251001` 0.4 %, `claude-sonnet-4-6`
0.4 %, a text that starts with `<` 0.2 %, `claude-haiku-5-5` 0.2 %, `claude-sonnet-5` 0.0016 %.

The defenses against a change of the format are those that `ingestion.md` › Adapters gives (a record type or a
structure that the adapter does not know produces a warning and no event) and the warning `unknown_record_type`; no
mechanism is added (ruling R5 of 2026-12-17 on issue #4).

## The warnings of the ingestion

The first ingestion (the `ingest` of `setup`), by code, as shares of its warnings: `record_copies_differ` 93.4 % (the
copies of the forks), `unknown_tool_name` 5.1 %, `unknown_record_type` 1.0 % (one by type and version:
`continued-in`, `api-request-route`, and `fork-context-ref` without a version, `progress` of `2.1.78`),
`fork_original_unknown` 0.5 %. No configuration error, and no session held back on any root. The second ingestion
gives no warning.

## The open points that wait for a real sample

`claude-code-adapter.md` › To be confirmed:

- `provider_hint`: **found as a key, not as a value**. The `api-request-route` records (0.71 % of all) hold
  `credential`, `provider`, `sessionId`, and `type`, all strings: `api-request-route.provider` is the only key path
  whose name holds `provider`. 73.9 % of the `assistant` records name a model of another provider (`glm-5.4`,
  `glm-5.3-flash`, `glm-5.3`), 25.9 % a Claude model: the sample has the case. The adapter writes `provider_hint` on
  no event: the native log shows the provider by the name of the model, and by `api-request-route.provider`, a value
  that the survey does not read.
- The record types `continued-in`, `fork-context-ref`, and `progress`: **found**, 0.006 %, 0.001 %, and 0.016 % of
  the records; their fields by name and type are in the baseline. `continued-in` and `fork-context-ref` hold no
  `version`; `progress` is of `2.1.78`, a version of the desktop. Each gives one warning `unknown_record_type`.
- `api-request-route`: **found**, 0.71 % of the records, none with a `version`; its fields are four strings; one
  warning `unknown_record_type`.
- `promptSource` and `turnOrigin` when `origin` is absent: **found**. 13.1 % of the `user` records without
  `tool_result` and without `isMeta` of the main files have no `origin`; of them the rule of the text tags makes
  68.1 % prompts, 10.6 % interruptions, and 21.2 % no event (the known tags). On those prompts `turnOrigin` says
  `peer` for 2.6 %, `task_notification` for 1.3 %, `human` for 24.7 %, and is absent for 71.4 %; `promptSource` is
  absent on every one.
- The answer of a question counted twice: **found** by the validation of the same copy: 95.9 % of the calls that
  give a decision give two, a `question` and a `permission` ([validation-2026-12.md](validation-2026-12.md)).

`event-schema.md` › To be confirmed:

- The shared events and `forked_from`: **found** (the forks, above): the originals by the records, with the warning
  of the adapter where the order of the identifiers decides, and `instant` and `session_id` on every `forked_from`.
- A fork made with `/branch`: **not found as a structure of its own**. The candidates are `continued-in`
  (`continuedInSessionId` names the session in which a session continues) and `fork-context-ref`
  (`parentSessionId`, `parentLastUuid`, `agentId`, `contextLength`); no record of the copy names a fork instant.
- Which copy of a record names its agent: **found** by the validation of the same copy: 0.35 % of the prompt records
  of the main files ([validation-2026-12.md](validation-2026-12.md)).

`metrics.md` › To be confirmed:

- The token categories of other providers: **found, and they are the same keys**. The responses of the models
  `glm-*` and those of the models `claude-*` all hold `message.usage` with the same keys: `input_tokens`,
  `output_tokens`, `cache_read_input_tokens`, `cache_creation_input_tokens`,
  `cache_creation.ephemeral_1h_input_tokens`, `cache_creation.ephemeral_5m_input_tokens` (number);
  `output_tokens_details.thinking_tokens`; `server_tool_use.web_search_requests` and `web_fetch_requests`; `speed`,
  `service_tier`, `inference_geo` (string); `fallback_credit` (null). The token categories of the adapter cover the
  usage of the other provider: none more, none missing. The array `iterations` is empty on the responses `glm-*`; on
  the responses `claude-*` its items are `message`, and `advisor_message` for 0.14 % of them, which name another
  model (the advisor, which 1.6 % of the `assistant` records name in `advisorModel`).
- The three open points on human time keep their trigger, 20 declared days: a copy of native logs holds no declared
  day, and none of them is read here.

`ingestion.md` › To be confirmed:

- The session that an orchestrator drives: **no event shows it**; no event of the store holds `parent_session_id`.
  The candidate signs in the records: `origin.kind` `coordinator` on 11.0 % and `peer` on 37.8 % of the records that
  hold `origin`; `session-owner` 0.80 % of the records (`via` on 36.6 % of them), and `bridge-session` 0.67 %
  (`bridgeSessionId`). The adapter writes the inputs of a `coordinator` or `peer` origin as `notification` events
  (`input_origin` `coordinator`, `peer`) without a parent.

## The proposals of ruling for T0.38

Each proposal rests on the evidence above. The master ruled them for task T0.38, on the delegation of the owner; this
note rules nothing and changes no page.

1. `api-request-route`: found, 0.71 % of the records, four keys of text, no `version`. Proposal: a type that produces
   no event and no warning, as `api-request` does.
2. `promptSource` and `turnOrigin` when `origin` is absent: on the prompts without `origin`, `turnOrigin` says `peer`
   or `task_notification` for 3.9 % of them. Proposal: such a record is a `notification` with its `input_origin`, as
   a record whose `origin.kind` says the same; the other values change nothing.
3. `continued-in`, `fork-context-ref`, and `progress`: found, 0.006 %, 0.001 %, and 0.016 % of the records; no
   structure of a fork made with `/branch` is found. Proposal: three types that produce no event and no warning, their
   keys in the baseline; the rule of the fork stays as it is.
4. The answer of a question counted twice: two rows of the table of Records and events match the `tool_result` of an
   `AskUserQuestion` call that carries a `permissionDecision.source`. Proposal, to measure first through the real code
   on invented records: the row of the `permissionDecision` does not apply to the `tool_result` of `AskUserQuestion`
   or `ExitPlanMode`, so that one call gives one `decision` and one `decision_request`.

The `isMeta` records of a machine origin, which explain the agent time of the core over the prototype, are in
[validation-2026-12.md](validation-2026-12.md).
