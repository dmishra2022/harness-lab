# Architecture

```mermaid
flowchart LR
  M[Model] -- one action --> L[Loop]
  L --> P{Allowed?}
  P -- yes --> T[Tools]
  P -- no --> M
  T --> W[(Workspace copy)]
  T --> S[Sandbox runs code]
  S --> V[Judge on host]
  V -- failures --> M
  V -- visible and hidden pass --> D([Done])
  L --> C[(Checkpoint)]
```
