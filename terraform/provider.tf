provider "docker" {
  host = "unix:///var/run/docker.sock"
}

# Remote host
#provider "docker" {
#  host     = "ssh://user@remote-host:22"
#  ssh_opts = ["-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null"]
#}
