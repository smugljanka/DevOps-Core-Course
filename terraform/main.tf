# Pulls the image
resource "docker_image" "svc" {
  name = var.docker_image_path

  keep_locally = true
}

# Create a container
resource "docker_container" "svc" {

  image = docker_image.svc.image_id
  name  = var.project_name

  read_only = true
  rm        = true

  ports {
    internal = 8080
    external = 5000
    ip       = "0.0.0.0"
    protocol = "tcp"
  }

  env = [
    "DEBUG=${var.debug}",
    "TIMEZONE=${var.timezone}"
  ]

  # Define container labels here as a map
  labels {
    label = "environment"
    value = "development"
  }

  labels {
    label = "team"
    value = "devops"
  }

  labels {
    label = "app"
    value = "backend"
  }

  capabilities {
    drop = ["ALL"]
  }

}

