# otel-a2a-relay chart

Helm chart for the o2r relay (the `otel-a2a-relay-core` service), served over
HTTP. Translates A2A traffic into OTel spans and exports them to any OTLP/HTTP
collector.

This chart lives **in-tree** alongside the code it deploys, so the chart, the
`otel-a2a-relay-core` package, and the relay image all version together from one
commit. The packaged chart is published as an OCI artifact to the homelab
registry; the GitOps deployment state (per-env values, namespace, tailnet
exposure, ArgoCD `Application`) lives in the `coilyco-bridge/deploy` repo, not
here.

## Install

Run from the workspace root:

```
helm install o2r ./core/chart                                  # peerless, traces to SigNoz
helm install o2r ./core/chart --set relay.peers='A=https://a,B=https://b'
```

The image is built from [`core/Dockerfile`](../Dockerfile):

```
docker build -f core/Dockerfile -t <ref> core
```

## Key values

- `image.repository` / `image.tag` - container image (`tag` defaults to `.Chart.appVersion`)
- `otlp.endpoint` - `OTEL_EXPORTER_OTLP_ENDPOINT`, defaults to the in-cluster SigNoz collector
- `relay.peers` - peer registry string; the chart creates a Secret (key `peers`)
- `relay.existingSecret` - instead, reference a Secret that already holds key `peers`
- `relay.starEnforce` - enforce star topology (orchestrator-only fan-out), off by default
- `ingress.enabled` - expose externally, off by default (homelab reaches it over the tailnet)
- `autoscaling.enabled` - turn on the HorizontalPodAutoscaler

## Production knobs

- `livenessProbe` / `readinessProbe` / `startupProbe` - values-driven probe blocks, default to httpGet on `/healthz`. Set a block to `{}` to disable it.
- `extraEnv` / `extraEnvFrom` - extra env vars and envFrom sources.
- `extraVolumes` / `extraVolumeMounts` - extra volumes and mounts.
- `podDisruptionBudget.enabled` - render a PDB with `minAvailable` / `maxUnavailable`.
- `networkPolicy.enabled` - render a NetworkPolicy allowing DNS egress, OTLP + HTTPS egress, and ingress to the http port.
- `command` / `args` - override the container entrypoint and arguments.
- `lifecycleHooks` - container lifecycle hooks block.
- `commonLabels` / `commonAnnotations` - merged onto every rendered resource.
- `revisionHistoryLimit`, `terminationGracePeriodSeconds`, `serviceAccount.automountServiceAccountToken` - Deployment / pod hardening knobs.

## Test

```
helm test o2r
```
