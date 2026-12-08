address        = "https://gitlab.com/api/v4/projects/<ID>/terraform/state/wordpress"
lock_address   = "https://gitlab.com/api/v4/projects/<ID>/terraform/state/wordpress/lock"
unlock_address = "https://gitlab.com/api/v4/projects/<ID>/terraform/state/wordpress/lock"
username       = "<votre identifiant GitLab>"
lock_method    = "POST"
unlock_method  = "DELETE"
retry_wait_min = 5
