# Regional Recovery Plan

## Intended use

The operations board will use this plan as proof that the payments service
recovers within 4 hours of a regional outage. The 4 hours start when the outage
starts. They end when the standby payments service in the second region accepts
payments.

## Procedure

1. The on-call engineer declares the outage.
2. The database team restores the last backup in the second region.
3. The network team moves traffic to the second region.

## Evidence

Annex B holds the measured time of each step and the measured total, from the
start of the outage to the first accepted payment.

## Contacts

- On-call engineer: rota in the operations calendar.
- Network team: `network-oncall` channel.
- Questions about the wording of this document: `net-ops` channel.

## Change log

- March: the network team closed `net-ops` and moved to `network-oncall`.
