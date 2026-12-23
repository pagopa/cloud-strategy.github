# Event Pipeline Architecture

## Intended use

The platform board will use this document to choose the shared event pipeline.

## Components

- **Ingest API:** receives events from partner systems. Owner: platform team.
- **Queue:** stores events until a consumer reads them. Owner: platform team.
- **Consumers:** each product team runs its own consumer.
- **Dead-letter queue:** stores events that a consumer cannot process.

## Flow

1. A partner sends an event to the ingest API.
2. The ingest API writes the event to the queue.
3. A consumer reads the event and retries until it succeeds.
4. Failed events move to the dead-letter queue.

## Implementation note

The retry loop is in `consumer/retry.py`. Its backoff may have an off-by-one
error.
