# Execution State Machine

## Run States
`queued` -> `validating` -> `running` -> (`paused-for-human` | `completed` | `failed` | `cancelled` | `interrupted`) -> `rolled-back`.

## Step States
`pending` -> `ready` -> `running` -> (`retrying` | `falling-back` | `waiting-human` | `completed` | `failed` | `cancelled`) -> `rolled-back`.
