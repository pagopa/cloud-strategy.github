# Failure Modes

Observed failures and their recovery paths. Flags do not fix transcript
failures; changing the environment or waiting does. For an unsupported format,
check the hints first.

## Empty transcript body

- Symptom: `xml.etree.ElementTree.ParseError: no element found: line 1,
  column 0` during transcript fetch, with per-attempt retry failures printed.
- Cause: the YouTube timedtext endpoint returned an empty body, typically bot
  detection or throttling. The video page and caption listing still work.
- Recovery: retry later. A CLI attempt may succeed where an API attempt failed
  in the same minute.
- Limit: do not loop retries beyond the built-in three. If they fail, stop and
  report. Suggest a later retry or a CLI attempt.

## Rate limiting

- Symptom: HTTP 429 with a Google `Sorry... automated queries` HTML body from
  the timedtext endpoint.
- Recovery: back off and retry in a later session.
- Adding query parameters or headers does not bypass it.

## Unsupported format

- Symptom: `UnsupportedFormatException: Could not convert stream to Markdown.
  No converter attempted a conversion`.
- Cause: no converter accepted the stream.
- Recovery: check the `-x` extension and `-m` mimetype hints first. Caption dump
  formats such as raw VTT or SRV3 XML are outputs, not supported inputs.

## Transcript missing while metadata renders

- Symptom: YouTube output contains title, description, and chapters but no
  `### Transcript` section, or fetch fails with a missing-module error.
- Cause: the serving install lacks `youtube-transcript-api`.
- Recovery: `pipx inject markitdown youtube-transcript-api` for a CLI installed
  with pipx, or `<python> -m pip install 'markitdown[youtube-transcription]'` for
  the Python API or a CLI outside pipx, where `<python>` is the interpreter that
  serves it. Then convert and validate once more.
- Limit: one new conversion. If the error or the missing section remains, stop
  and report the conversion as unverified.
