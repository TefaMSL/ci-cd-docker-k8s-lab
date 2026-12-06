{{- define "devops-demo-api.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "devops-demo-api.fullname" -}}
{{- printf "%s-%s" .Release.Name (include "devops-demo-api.name" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}
