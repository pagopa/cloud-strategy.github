variable "label" {
  description = "Label to return."
  type        = string

  validation {
    condition     = trimspace(var.label) != ""
    error_message = "The label must not be blank."
  }
}

output "label" {
  description = "The supplied label."
  value       = var.label
}
