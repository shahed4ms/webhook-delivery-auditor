# Webhook Delivery Auditor

Review a delivery export and find events whose latest recorded attempt returned a non-2xx HTTP status. This Python CLI demonstrates JSON Lines validation, deduplication, and subprocess integration testing.

## Run

Python 3.9+ is sufficient. No packages or live service are required.

```sh
python3 audit.py demo.jsonl
python3 -m unittest -v
```

## Sample

Each line has an event ID, a positive attempt number, and an HTTP status. All demo records are synthetic. For example:

```json
{"event_id":"order-102","attempt":1,"status":503}
```

That record yields this entry in the JSON report:

```json
{"event_id":"order-102","latest_attempt":1,"status":503,"needs_review":true}
```

The included demo also shows an out-of-order retry that succeeded. Identical retries in the export collapse into one record. Conflicting statuses for the same event and attempt fail the whole run with a line number.

## Limitations

The auditor trusts the export's attempt numbers and holds unique attempts in memory. It does not infer missing attempts, verify the receiving application processed a delivery, or send retries.

## Resume bullet

Built a Python CLI to audit webhook delivery exports, deduplicate retry records, and flag failed latest attempts, with integration tests for out-of-order input and conflicting duplicate records.
