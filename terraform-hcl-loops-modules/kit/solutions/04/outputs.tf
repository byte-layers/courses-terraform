output "review_url" {
  description = "Adresse du WordPress de review"
  value       = module.wp_review.url
}

output "staging_url" {
  description = "Adresse du WordPress de staging"
  value       = module.wp_staging.url
}
