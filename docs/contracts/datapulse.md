# DataPulse 360 — metrics contract (v0)

## `GET /api/v1/metrics/approved`

```json
{
  "metrics": [
    {"name": "mttr_hours", "value": 4.2, "period": "7d"},
    {"name": "open_incidents", "value": 2, "period": "current"}
  ],
  "organization_id": "eurotrans-demo"
}
```

Authorization: bearer token. Only pre-approved metric names are returned. No arbitrary SQL.
