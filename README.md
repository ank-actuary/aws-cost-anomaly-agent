# aws-cost-anomaly-agent

Watches daily AWS cost per service across accounts, flags spikes with a **robust z-score (median + MAD)** so a single spike cannot hide itself, and hands the agent a short explanation to investigate (new instances? NAT traffic? a forgotten test cluster?).

> Costs in `data/` are **sample data**.

## Flow
```mermaid
flowchart LR
  A[Cost Explorer<br/>get-cost-and-usage] --> B[daily_cost.csv]
  B --> C[anomaly.py<br/>median / MAD]
  C -->|score > 3.5| D[Spike list]
  D --> E[Agent drills down:<br/>usage type, resource, tag]
  E --> F[Report + suggested action]
```

## Triage workflow
```mermaid
sequenceDiagram
  participant Cron as Daily schedule
  participant Ag as Agent
  participant CE as Cost Explorer
  participant U as Owner
  Cron->>Ag: run anomaly check
  Ag->>CE: last 30 days by service
  CE-->>Ag: costs
  Ag->>Ag: robust z-score
  Ag->>CE: group spike day by USAGE_TYPE
  Ag-->>U: "EC2 +190% on 7 Nov: 12 new m5.4xlarge"
```

## Sample run
```bash
uv run src/anomaly.py
```
| Service | Date | Cost | Typical | Score |
|---|---|---|---|---|
| EC2 | 2026-11-07 | $118.4 | $41.2 | 43.5 |

```mermaid
xychart-beta
  title "EC2 daily cost USD (sample)"
  x-axis [1,2,3,4,5,6,7]
  y-axis "USD" 0 --> 140
  line [41.2, 40.8, 41.5, 42.0, 41.1, 40.9, 118.4]
```

## Why median/MAD
A mean/standard-deviation test is dragged by the spike itself; the median is not, so detection stays sensitive on short histories.
