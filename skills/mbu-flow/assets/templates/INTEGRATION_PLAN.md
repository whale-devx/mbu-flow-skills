---
status: draft
---

# Integration plan

## Inputs
State the readiness decision and its reason. Name any work that can start now.
List existing unit PRs and the agreed contract revision. Copy a digest only from
verified evidence. If no digest was supplied or computed, write "digest unverified".

## Producer-to-consumer check
For each interface, name the producer operation, its output artifact or message, the
consumer operation that receives that same output, and the expected observable result.
Use the transport and example values from the agreed contract.

| Producer and input | Output passed to consumer | Consumer and expected result | Observed result and evidence |
| --- | --- | --- | --- |
| Describe the planned producer run | Identify its output | Describe the planned reader check | Pending execution |

For example, if an approved CSV contract maps an empty name to a missing value,
export record 8 with an empty name. Give the file from that run to the importer and
check that the imported record has ID 8 and a missing name. A separately prepared
CSV fixture can still support isolated unit tests.

If the contract is a draft, describe the future transfer and comparison, identify
the decision owner, and leave disputed values open. A draft can still name the
producer, the file passed to the reader and the future comparison. Record observations after execution.

## Gates
Require real contract and integration tests, CI, review, and risk-appropriate security checks.
Unit tests with mocks do not establish end-to-end compatibility.

## Conflicts and recovery
Route contract changes back to the Mob. Stop affected work, preserve other completed units,
and record replan/rollback decisions. Do not mark a Bolt delivered merely because PRs exist.
