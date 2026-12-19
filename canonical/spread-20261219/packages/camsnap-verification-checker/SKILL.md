---
name: camsnap-verification-checker
description: Use when an agent has run Camsnap (camsnap by steipete) and its output is about to be trusted: verifies that a claimed snapshot or clip actually came from the named configured camera, that the output file exists with plausible size and duration, and that camera credentials in the config and command record are not exposed beyond their intended place. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside camsnap; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: camsnap
  subject-publisher: steipete
  subject-version: 1.0.0
---

# Camsnap Verification Checker

Camsnap captures frames and clips from RTSP and ONVIF cameras through the `camsnap` CLI. Cameras are configured in `~/.config/camsnap/config.yaml` and added with a command such as `camsnap add --name kitchen --host 192.168.0.10 --user user --pass pass`; captures run as `camsnap snap kitchen --out shot.jpg` and `camsnap clip kitchen --dur 5s --out clip.mp4`, with `camsnap discover --info` for discovery, `camsnap watch` for motion events, and `camsnap doctor --probe` for diagnostics. It requires `ffmpeg` on PATH. A capture claim is easy to make and hard to eyeball, since a stale file, the wrong camera, or an empty clip all look like success in a summary, so this checker verifies the artifact and its provenance.

## What the subject claims

- Configuration lives in one place: "Config file: `~/.config/camsnap/config.yaml`", with cameras added by name and host through `camsnap add --name <name> --host <host> --user <user> --pass <pass>`.
- Capture commands are explicit: `camsnap snap kitchen --out shot.jpg` for a snapshot, `camsnap clip kitchen --dur 5s --out clip.mp4` for a clip, and `camsnap watch kitchen --threshold 0.2 --action '...'` for motion watch.
- Diagnostics exist before capture is trusted: `camsnap discover --info` to find cameras and `camsnap doctor --probe` to probe them.
- It "Requires `ffmpeg` on PATH", so captures depend on an external binary being present and working.
- Its own note sets the working discipline: "Prefer a short test capture before longer clips."

## Failure modes this checker watches

**Claimed capture, missing or stale artifact.** The agent reports a snapshot taken, but the `--out` file does not exist, is zero bytes, or carries a timestamp from an earlier run. This is the most common silent failure in capture tooling: the command errored, an old file sat at the same path, and the summary reported the old file as new evidence.

**Wrong camera behind the right name.** Two cameras with similar names, or a config entry whose host was edited, means `snap kitchen` can return the hallway. A frame that is accepted as proof of what one room showed, when it came from another, is worse than no frame at all.

**Clip that is not the requested clip.** A clip file that is far shorter than the requested `--dur`, unplayable, or missing audio or motion the request depended on still counts as "clip captured" in a summary. Duration and playability are part of the claim, not decoration.

**Credential exposure through the config workflow.** The add command takes `--user` and `--pass` on the command line, which lands camera passwords in shell history, and the config file holds them in plain form. A run that echoes the add command, pastes the config into a report, or shares a screenshot of either leaks live camera credentials.

**Motion watch trusted without a threshold check.** `camsnap watch` with a `--threshold` set carelessly, or an `--action` that was never tested, produces either a flood of false events or silence that reads as "nothing happened". An empty motion log is a claim about the threshold and the camera, not just about the room.

**Skipped probe on a new or failing camera.** The subject advises a short test capture first and offers `doctor --probe`. A run that goes straight to a long clip on an undiscovered camera and fails has spent the user's time discovering what the probe would have shown in seconds.

## Procedure

1. Confirm the named camera exists in `~/.config/camsnap/config.yaml` and note its configured host. Do not print or copy the stored password anywhere in the verdict.
2. Check the artifact: the `--out` file exists, its modification time falls inside the run window, and its size is plausible (a JPEG snapshot in the tens to hundreds of kilobytes, not zero bytes).
3. For clips, probe the file with `ffprobe` or `ffmpeg -i` and compare the actual duration against the requested `--dur`. Confirm the file plays (decodes without error) before accepting it.
4. Open the snapshot, or extract a frame from the clip, and confirm the view matches the named camera's expected scene. If the scene cannot be matched to the camera, say so in the verdict rather than passing it.
5. Check the command record for credential leakage: no `--pass` value echoed in summaries or reports, and no config file contents pasted into shared output.
6. For new cameras or prior failures, confirm `camsnap doctor --probe` or a short test capture preceded the real capture, and that `ffmpeg` is present on PATH.
7. For motion watch results, record the `--threshold` used and whether the `--action` was test fired once, before treating an empty or busy event log as evidence.

## Verdict form

`CAMSNAP-VERIFY: PASS` or `CAMSNAP-VERIFY: FAIL <mode> <evidence>` with fields: camera name and host, artifact path, file size and timestamp, clip duration requested versus actual, credential leakage scan result.

## Worked example

In an example run, an agent reports a 30 second clip from the kitchen camera after a delivery. The checker finds `clip.mp4` at the output path but with a modification time from the previous day and a duration of 4 seconds. The verdict is FAIL stale-artifact with the timestamps and durations as evidence, the capture is rerun after a `doctor --probe`, and the fresh clip's duration and timestamp are recorded before the delivery claim is accepted.

## Limits

This checker can verify that a file is fresh, playable, the right length, and consistent with the named camera's view. It cannot prove a scene was not staged, cannot recover footage from a period when no capture ran, and cannot assess cameras it has no config or network access to. Timestamps depend on the host clock being correct.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "camsnap-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
