# Dellivery NDR Rescue — pilot discovery

## Who needs what

A customer who missed a delivery needs a simple way to choose a workable slot, repair an address, change payment mode or decline the parcel in their own language. The 40-person Gurugram desk needs a history it can trust and a way to intervene before a courier leaves. Couriers need one correct instruction per shipment. Brand managers need evidence that the pilot reduces returns at a sustainable cost.

Today the desk calls from a spreadsheet and reaches about 35% of customers, often after the return decision. About 18% of COD shipments fail their first attempt. That figure describes first attempts. The client's separate pilot RTO baseline is 31%. Confirm the baseline cohort with operations before comparing results. Each return costs an estimated ₹150–₹200 in freight.

## Pilot scope

Poll the transport management system (TMS) for failed deliveries. Deduplicate by tenant and NDR ID. Start a WhatsApp-style web conversation within 30 minutes of the failed attempt in English, Hinglish, Hindi or Tamil. Track historical imports separately so backlog does not obscure live response times.

For an unreachable customer or future delivery request, confirm a date and slot. Accept today through three days ahead in India time, excluding Sundays. For an address issue, collect the house or flat number, street, landmark, city and pincode. Validate serviceability before confirmation. Offer prepaid for cash problems and let the TMS send its own link. Clarify a disputed order once and respect a confirmed return. Never infer refusal from abuse or silence.

Record the customer's choice, the confirmed details and the TMS result in one shipment timeline. Send a single reminder after silence, then transfer to a person. Proposed timing for the pilot is a reminder after 30 minutes and handoff after 60 minutes of silence, subject to desk approval. Human takeover suspends automation. An opt-out blocks further outreach immediately.

Exclude real WhatsApp onboarding, voice calls, payment collection, refunds, discounts, free delivery promises and courier routing. The sandbox can prove that an instruction was accepted. Actual delivery and savings require subsequent courier outcomes.

## Measures and decisions

| Measure | Definition and target |
|---|---|
| Timely outreach | Share of eligible new NDRs with first outbound message within 30 minutes. Aim for 100%. Count replies separately. |
| Four-week RTO rate | Returned shipments divided by eligible pilot shipments in a mature cohort using the same denominator as the 31% baseline. Target below 24%. |
| Reattempt success | Successful deliveries divided by completed reattempts. Target above 70%. Show pending attempts separately. |
| Resolution | Median elapsed time from failure to terminal outcome under two hours. Report unresolved backlog and age alongside it. |
| Cost | Divide pilot spend by distinct confirmed rescues. Flag costs above ₹10 each for review. Until delivery data arrives, report cost per accepted recovery action as a proxy. |

In week one, compare similar brands and failure reasons with the manual process. Review missed contacts, incorrect bookings, opt-outs, failed writes and handoffs daily by language. Investigate every duplicate booking and post-opt-out message immediately.

## Failure controls

Persist a unique action key before writing. Reuse it after a timeout and check shipment history before declaring success. Rate-limit per tenant key. Keep personal details out of model prompts and logs. If intent is uncertain, ask a focused question or transfer to the desk. Confirm reminder timing, reporting denominators and the source of final delivery data with operations before expanding the pilot.

*Basis — Dellivery pilot pack v1.1, client brief and kickoff transcript. Proposed timings and reporting definitions are design choices.*
