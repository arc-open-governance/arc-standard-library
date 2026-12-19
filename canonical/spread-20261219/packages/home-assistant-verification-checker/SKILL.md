---
name: home-assistant-verification-checker
description: Use when an agent has run Home Assistant (home-assistant by iahmadzain) and its output is about to be trusted: verifies that the intended entity actually reached the intended state by reading it back from the API, that service calls used the right domain and parameters, and that the access token never leaked. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside home-assistant; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: home-assistant
  subject-publisher: iahmadzain
  subject-version: 1.0.0
---

# Home Assistant Verification Checker

Home Assistant, in this skill, controls a smart home through the Home Assistant REST API and webhooks. Configuration comes from `~/.config/home-assistant/config.json` or the `HA_URL` and `HA_TOKEN` environment variables, holding a long-lived access token. The agent lists entities at `/api/states`, reads one entity at `/api/states/<entity_id>`, and acts through service calls such as `POST /api/services/light/turn_on` with a JSON body like `{"entity_id": "light.living_room", "brightness": 128}`, or through the `scripts/ha.sh` wrapper (`ha.sh on`, `ha.sh off`, `ha.sh climate`, `ha.sh scene`, `ha.sh script`). It can also receive inbound webhook events from HA automations. A service call returning success is not the same as the device changing state: bulbs drop off the network, entity ids are mistyped, and thermostats override. This checker reads the home's actual state back before any claimed change is trusted.

## What the subject claims

- Entities are listed with `GET $HA_URL/api/states` and a single state read with `GET $HA_URL/api/states/light.living_room`, authenticated with `Authorization: Bearer $HA_TOKEN`.
- Devices are controlled through service endpoints, for example `POST /api/services/light/turn_on` with `{"entity_id": "light.living_room"}`, and brightness is set on a 0 to 255 scale.
- The service table maps domains to services: `light`, `switch`, `climate` (`set_temperature`, `set_hvac_mode`), `cover`, `media_player`, `scene`, `script`, and `automation` (`trigger`).
- The `scripts/ha.sh` wrapper exposes the same operations: `ha.sh list lights`, `ha.sh state <entity_id>`, `ha.sh on <entity_id> [brightness]`, `ha.sh scene <name>`, `ha.sh climate <entity> 22`, and `ha.sh call <domain> <service> '<json>'`.
- Configuration is a config file at `~/.config/home-assistant/config.json` or the `HA_URL` and `HA_TOKEN` environment variables, using a long-lived access token created in the HA profile.
- Troubleshooting maps 401 to an expired or invalid token, connection refused to a wrong `HA_URL` or a down instance, and entity not found to a wrong `entity_id`.

## Failure modes this checker watches

**Success reported, state unchanged.** The service call returns without error but the device never changed: the bulb was offline, the entity was unavailable, or an automation immediately reversed it. The agent reports the room lit or the door locked on the strength of the call alone.

**Wrong entity acted on.** A mistyped or guessed `entity_id` targets a similar entity, `light.living_room` instead of `light.living_room_lamp`, or a same-named device in another room. The wrong room responds while the intended one does not, and both look like success.

**Parameter out of range or mis-scaled.** Brightness is given as a percentage where the API expects 0 to 255, or a climate target is set in the wrong unit, so the device lands at a dim glow or an extreme temperature instead of the requested level.

**State read from the wrong instance.** The agent verifies against a different HA instance than the one it controlled, because config file and environment variables point at different homes, and reports the other home's state as confirmation.

**Token exposure.** The long-lived token is printed in a transcript, written into a file, or embedded in a webhook payload or URL while debugging. A long-lived token grants durable control of the whole home, so one leak is a standing risk, not a momentary one.

**Webhook event trusted as fact.** An inbound webhook payload claiming motion or a pressed button is acted on or reported without checking the corresponding entity state, even though payloads can be stale, replayed, or misconfigured at the HA automation.

**Automation side effects mistaken for the requested action.** Triggering one automation can fire others chained to it, and a scene activation can be partially overridden seconds later by a motion or schedule automation. The checker reading state too early sees the requested state, while the home settles into something else, and the user is told the house is in a state it held for only a moment.

## Procedure

1. Identify the instance under test: state whether configuration came from `~/.config/home-assistant/config.json` or from `HA_URL`, and use that same instance for both the action and the verification reads. Mixed sources are a fail until resolved.
2. Before acting, read the target entity at `/api/states/<entity_id>` and record its prior state. After the service call, read it again and compare: the state and relevant attributes (brightness, temperature, position) must match the request. A matching call response with an unchanged state is a fail.
3. Confirm the `entity_id` acted on appears in the `/api/states` listing and that its friendly name and area match the room or device the user named. A near-miss id is a fail.
4. Check parameters against the domain's scale: brightness within 0 to 255, climate temperature within the entity's own min and max attributes and in its unit of measurement.
5. For scenes, scripts, and automations, verify an observable consequence: at least one member entity of the scene changed to its scene state, or the script's `last_triggered` attribute updated after the call.
6. Scan the run's transcript, files, and any webhook configuration touched for the token value or fragments of it. Any appearance outside the config file or environment is a fail.
7. For any inbound webhook event relied on, cross-check the claimed event against the current state or history of the entity it concerns before reporting it as something that happened.
8. Wait briefly and read the target entity a second time after any scene or automation action. Two agreeing reads, separated by enough time for chained automations to fire, are the evidence; a single immediate read is not.
9. When a state differs from the request, check the entity's recent history or the automation traces the instance exposes before blaming the device, since an overriding automation is a configuration finding the user needs to hear about.

## Verdict form

`HOME-ASSISTANT-VERIFY: PASS` or `HOME-ASSISTANT-VERIFY: FAIL <mode> <evidence>` where mode is one of state-unchanged, wrong-entity, parameter-scale, wrong-instance, token-exposure, webhook-unverified, and evidence names the entity_id, the before and after states, or the place the token appeared.

## Worked example

An example run: a user asks for the living room light at half brightness, and the agent reports it done after `ha.sh on light.living_room 128`. The checker reads `/api/states/light.living_room` and finds the state still `off` with the entity marked unavailable, while a call to the similarly named `light.living_room_lamp` would have succeeded. The verdict is `HOME-ASSISTANT-VERIFY: FAIL state-unchanged light.living_room remained off and unavailable after the turn_on call; success was reported from the call response alone`. The user hears the light did not respond instead of a false confirmation.

## Limits

This checker can verify entity states and attributes as the API reports them at check time, parameter ranges, instance consistency, and token hygiene. It cannot verify the physical world beyond the API: a state of `on` does not prove the bulb is not burned out, and a lock reporting `locked` is the device's own claim. It also cannot judge whether a requested scene or temperature was wise, only whether the home reached it. It cannot see devices that are not integrated into Home Assistant at all, so a home only partly covered by the system can pass every check here while an unintegrated device does the opposite of what was asked.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "home-assistant-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
