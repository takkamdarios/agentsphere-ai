# CyberShield Europe — risk/incident contract (v0)

Mock adapter contract used by AgentSphere until a live CyberShield endpoint is available.

## `GET /api/v1/risks`

```json
{
  "risks": [
    {
      "risk_id": "RISK-110",
      "severity": "medium",
      "title": "Elevated failed VPN logins",
      "status": "open"
    }
  ]
}
```

## `GET /api/v1/incidents`

```json
{
  "incidents": [
    {
      "incident_id": "INC-CS-01",
      "severity": "high",
      "title": "Phishing campaign detected",
      "status": "investigating"
    }
  ]
}
```

Authorization: bearer token. Timeouts: 10s. All timestamps UTC. Scope by `organization_id`.
