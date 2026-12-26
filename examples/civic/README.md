# A civic proposal as a whitepaper project

Keep the existing [technical whitepaper](../../templates/technical-whitepaper/README.md)
profile. Its draft gate, claim and source registers, citations, dual outputs and
reproducibility checks already cover discovery. This example owns its question,
evidence and process notes. Promote a separate profile only if several agencies
require the same extra structured fields or packaging checks.

## Rebuild the discussion draft

With the parent profile's prerequisites, run from the Beacon root in Bash.

```bash
scratch=$(mktemp -d)
cp -R templates/technical-whitepaper/. "$scratch/"
cp -R examples/civic/{manuscript,evidence,metadata} "$scratch/"
(cd "$scratch" && python3 scripts/tasks.py check)
printf '%s\n' "$scratch/build/whitepaper.pdf" "$scratch/build/web/index.html"
```

Read both outputs and compare the requested action, stopping rule and citations.
The scratch directory inherits draft status, pending reviews and disabled
publication. No network check or submission is needed for this exercise.

## Reuse the outline

1. Write a one-sentence request and intended benefit. Name affected people,
   jurisdiction, current measures and the untested assumption.
2. List observations separately from evidence. For each factual claim, assign
   a visible ID, source URL, section, access date, status and limitation. Mark
   hypotheses explicitly. Check past proposals, alternatives and contradictions.
3. Describe the smallest reversible test, who runs it, costs, measures,
   possible harms, alternatives including no change, and stopping conditions.
4. Add references, revision and intended recipient. Keep correspondence and
   identity-bearing forms in the private project. Attach only what is required.

## Recipient worksheet and example

Recheck these fields just before any handoff. Official pages reviewed 2026-12-26.

| Check | Massachusetts example |
| --- | --- |
| Authority and baseline | Consult [current regulations](https://masscannabiscontrol.com/public-documents/regulations/) and section 500.140(6) in the [effective text](https://masscannabiscontrol.com/document/935-cmr-500-000-adult-use-of-marijuana-effective-09-11-26-pdf/). Inventory prior education efforts before inferring a gap. |
| Intended decision | Explore staff interest in a voluntary review. Confirm the responsible team via [Commission contact](https://masscannabiscontrol.com/contact/). No rule change or medical recommendation requested. |
| Alternative route | For adoption, amendment or repeal, verify the [petition form](https://masscannabiscontrol.com/contact/#petitions) and [instructions](https://masscannabiscontrol.com/2026/04/new-form-available-to-request-changes-to-adult-and-medical-use-cannabis-regulations/). Petitions are rolling. A docket comment follows its own notice, channel, deadline and time zone. No docket or deadline selected here. |
| Form and attachments | For a petition, verify name, address, contact, authority of any representative, electronic completion and signature, proposed language, marked paper and electronic copies for changes, authority and supporting reasons. Recheck form version and delivery method. |
| Privacy | Petition discussion may occur in a public meeting. Assume possible disclosure. Resolve records, redaction and consent questions before collecting contact details. Omit personal stories, medical history, hidden document fields and third-party identifiers. |
| Review | A human verifies the current law, procedural fit, clinical and accessibility boundaries and costs. Track unclear requirements as blockers. Never insert a signature or file on another person's behalf. |

## Private handoff log

Example v0.1.0 remains **draft, unsubmitted**. Editorial, evidence, technical and
accessibility reviews are pending. No approval, recipient confirmation, signed
attachment, receipt or response exists.

For real work retain one private row per version with owner, route, verified
date and sources, review results, approved artifact hashes, explicit sending
authorization, actual channel and timestamp, receipt, response and next review.
Use draft → reviewed → authorized → sent → acknowledged → resolved only as
evidence arrives. Reset to draft after a change. Keep send authorization
separate from preparing a packet. Beacon never sends it.
