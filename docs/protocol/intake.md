# Custodian’s file guide

This guide is for a prospective, permissioned study on a controlled local machine. No field enrollment or preregistration is included. Read [the protocol](field.md) first. Do not use a recording from an unknown person, an online video or a moving recorder. Never include private artifacts in a repository or a fork.

## Check the workflow before enrollment

From the project root, install the versions in [requirements.txt](../../requirements.txt) before disconnecting. On the offline machine run

```sh
.venv/bin/python -m unittest -v tests.test_field
```

The tests generate tones, a 45-minute example with three passages, fake consent fixtures and virtual references in an isolated temporary directory. No microphone or external service is needed. One test runs all 12 and 20 case slots with no eligible recording. Another checks a successful synthetic intake, a changed digest, a no-pass record and a successful reveal. The tests never populate the real study vault.

## Private file layout

Create a new `.local/vault/` under this checkout, readable only by the designated operators. For the commands below, replace capitalized labels with actual local codes or independently retained hashes. The program accepts exactly two phase names, `development` and `blind`.

| Path inside this vault | Created by | Purpose |
| --- | --- | --- |
| `consent/SITE.txt` | Custodian | Nonempty signed permission record for the station, retained only locally |
| `PHASE.json` | Custodian | Prospective enrollment and fixed schedule |
| `PHASE.registration` | Register | One-time local commitment to plan, rules and code |
| `intake/ID.json` | Custodian | Status of every scheduled recording |
| `intake/ID.wav`, `intake/ID.jsonl` | Custodian | Reviewed audio and reports for a ready session only |
| `PHASE.answers` | Analyze | Locked decisions, time ordering and private uncertainty regions |
| `reveal/PHASE.json` | Custodian, after the answer lock | Detached GPS references and secret nonces |
| `PHASE-score.json` | Score | All trial outcomes, status counts, comparisons and grouped diagnostics |

SITE and ID are separate, randomly generated 16-character lowercase hexadecimal codes. Use `secrets.token_hex(8)` locally. A repeated site retains its code across phases. The site code must have no relationship to a person's name, country, coordinates or address. Use a new random 32-character hexadecimal nonce per reference with `secrets.token_hex(16)`. Save it only with the detached GPS object.

## Enrollment and commitment

Each phase file is one JSON object. Only the following fields are accepted. Numbers must be finite and flags must be literal JSON booleans. Use UTC ISO 8601 strings with an explicit UTC offset such as the suffix `Z`.

| Field | Meaning |
| --- | --- |
| `version` | Exactly `SKYHARMONIC-2` |
| `phase` | Matches the phase name in the file path |
| `feed` | Either `measured` for report receipt times or `injected-6s` for a six-second delay |
| `region` | Object with `origin_lat`, `origin_lon` in degrees, `height_m`, `side_m` equal to 20000, and UTC `start`, `end`. Use the same region and enclosing archive interval for both phases |
| `sites` | Object keyed by SITE. Each value has `consent`, `owned`, `stationary`, `no_third_party`, `cue_checked` and `receipt_sha256`. Verify each condition independently before attesting it. The hash is over the exact bytes of the permission record |
| `sessions` | Array in prespecified order. Each entry has `id`, `site`, `utc` and `commitment`. The last is SHA-256 of the canonical, nonce-protected GPS object for this entry. Do not supply that object to the analysis role |

The detached GPS document is an object keyed by ID. Its values have exactly `lat`, `lon`, `horizontal_accuracy_m` and `nonce`. Use the same numeric representation at commitment and reveal. A withdrawn entry is null at reveal. The custodian should honor withdrawal through the approved protocol and withhold any affected recording. If withdrawal happens after analysis, do not modify the locked file or disclose a withdrawn key. Suspend the affected release and resolve the change with the custodian.

Use `sky.study.common.digest(object)` for a canonical JSON commitment and `sky.study.common.filehash(path)` for the exact bytes of a file. These functions run locally. The first sorts JSON keys, uses ASCII escaping and comma and colon separators with no spaces or final newline. A code or timestamp alone is insufficient entropy for a secret commitment.

### Register before collecting

```sh
.venv/bin/python -m sky.study.field register development
```

The command requires 12 nonoverlapping same-site sessions at two or more sites and fails if the first slot has started. Keep the returned digest with an independent custodian. A registration file on the same machine cannot prove when it was written. Complete development analysis and scoring before making the blind plan. Register the frozen protocol, model and exact schedule externally with a timestamp before blind collection. This project never submits material automatically.

## Prepare each intake

A manifest has exactly `status`, `utc` (identical to the planned string), `clock_verified`, `reviewed`, `audio_sha256` and `reports_sha256`. The permitted statuses are `ready`, `no_data`, `withdrawn`, `clock_violation`, `cue_exclusion`, `equipment_failure` and `not_stationary`. For a non-ready case, retain the schedule row, set unavailable hashes to null and record truthful flags. A ready case needs both flags true and exact file digests. Never substitute another session for a failed intake.

The approved WAV contains at least 2,700 seconds, integer PCM at 4–96 kHz, one or two channels, 8, 16, 24 or 32 bits. Strip identifying and ancillary data before hashing. The scorer verifies the header and byte count of every ready file before replay, even if its traffic stream is empty. A malformed capture must be recorded as a failure. No analyst listens to the recording. The scorer reconstructs sample frames in memory without RIFF tags, downmixes and resamples to 4,096 Hz. Name it by the random code only. A digest check reads all bytes but extracts no sound features. Only reserved intervals are decoded for analysis.

The report file is UTF-8 JSON Lines, one object per line, sorted by increasing receipt time. A legitimate empty file represents no received traffic. Each line has exactly these fields.

| Field | Units and convention |
| --- | --- |
| `track` | Random 16-character lowercase hexadecimal token, consistent only within this session |
| `t` | Observation seconds since scheduled UTC start, from 0 to 2700 |
| `received` | Availability seconds on the same clock, never before observation. In the injected arm use `t + 6` |
| `east`, `north` | Metres relative to the declared square center, east and north positive |
| `height` | Geometric metres above the declared reference surface. Convert source heights to the same datum before subtraction |

Do not include event names, microphone identifiers, addresses, callsigns, airport names, absolute times or geographic coordinates in this stream. The internal forecast uses the first suitable pair of positions 5–40 seconds apart and speed 25–275 m/s. The short horizon is 60–180 seconds. Reservation occurs no later than 60 seconds before predicted center. The two-minute inspection completes 60 seconds after it.

## Lock, reveal, then score

At analysis remove **both** GPS documents from the analysis account. Wait until every scheduled 45-minute window has ended. A custodian runs

```sh
.venv/bin/python -m sky.study.field analyze development --registration REGISTRATION_HASH
```

Supply the complete answer digest to the independent custodian before the reference file is returned. Only now place `reveal/development.json` in the private vault. Run

```sh
.venv/bin/python -m sky.study.field score development --registration REGISTRATION_HASH --answers ANSWER_HASH
```

Keep the scored development file for the subsequent registration. Detach its GPS file again before any blind analysis. Supply the independent score digest when registering the new phase. The custodian must retain the complete development score, answers and registration files. A three-field summary cannot stand in for a completed phase.

```sh
.venv/bin/python -m sky.study.field register blind --development-score DEVELOPMENT_SCORE_HASH
.venv/bin/python -m sky.study.field analyze blind --registration BLIND_REGISTRATION_HASH
# Only after delivery of the answer digest and the custodian's GPS release
.venv/bin/python -m sky.study.field score blind --registration BLIND_REGISTRATION_HASH --answers BLIND_ANSWER_HASH
```

 The blind schedule needs 20 slots, at least four sites, three dates and two previously unseen sites. Every blind slot follows the last development window. For the final scoring step alone, the custodian supplies both reference documents to verify physical novelty and continuity.

Locked files are exclusive and the scorer rejects hash or source changes. Preserve failed attempts, refusals and all missing inputs. Inspect `site_checks`, `intake_counts`, `false_control_matches`, `matched_policies`, `matched_methods` and each trial row before interpreting any point-error target. Check `unavailable_controls` before calculating a corruption rate. The per-arm records are private even when the scorer has removed geographic fields. No field report is automatically added to the public site.
