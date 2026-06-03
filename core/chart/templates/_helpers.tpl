{{- define "otel-a2a-relay.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "otel-a2a-relay.fullname" -}}
{{- if .Values.fullnameOverride -}}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- printf "%s-%s" .Release.Name (include "otel-a2a-relay.name" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- end -}}

{{- define "otel-a2a-relay.labels" -}}
app.kubernetes.io/name: {{ include "otel-a2a-relay.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
helm.sh/chart: {{ printf "%s-%s" .Chart.Name .Chart.Version }}
{{- with .Values.commonLabels }}
{{ toYaml . }}
{{- end }}
{{- end -}}

{{- define "otel-a2a-relay.selectorLabels" -}}
app.kubernetes.io/name: {{ include "otel-a2a-relay.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}

{{- define "otel-a2a-relay.serviceAccountName" -}}
{{- if .Values.serviceAccount.create -}}
{{- default (include "otel-a2a-relay.fullname" .) .Values.serviceAccount.name -}}
{{- else -}}
{{- default "default" .Values.serviceAccount.name -}}
{{- end -}}
{{- end -}}

{{/*
The Secret holding the peer registry (key `peers`). Either an existing Secret
the operator points at, or the chart-managed one named after the release.
*/}}
{{- define "otel-a2a-relay.peersSecretName" -}}
{{- if .Values.relay.existingSecret -}}
{{- .Values.relay.existingSecret -}}
{{- else -}}
{{- include "otel-a2a-relay.fullname" . -}}
{{- end -}}
{{- end -}}

{{/*
Whether a peer registry is configured at all (inline or via existing Secret).
*/}}
{{- define "otel-a2a-relay.peersEnabled" -}}
{{- if or .Values.relay.peers .Values.relay.existingSecret -}}true{{- end -}}
{{- end -}}

{{- define "otel-a2a-relay.image" -}}
{{- printf "%s:%s" .Values.image.repository (.Values.image.tag | default .Chart.AppVersion) -}}
{{- end -}}
