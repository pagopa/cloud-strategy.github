run "keeps_label" {
  command = plan

  variables {
    label = "sample"
  }

  assert {
    condition     = output.label == "sample"
    error_message = "The output did not preserve the label."
  }
}
