variable "debug" {
  description = "Whether to activate a debug mode or not"
  type        = bool
  default     = true
}

variable "timezone" {
  description = "Specify a default timezone"
  type        = string
  default     = "UTC"
}

variable "project_name" {
  description = "Specify a project name"
  type        = string
  default     = "devops-info-service"
}

variable "docker_image_path" {
  description = "Specify a docker image from registry to be downloaded"
  type        = string
  default     = "ghcr.io/smugljanka/devops-info-service:latest"
}
