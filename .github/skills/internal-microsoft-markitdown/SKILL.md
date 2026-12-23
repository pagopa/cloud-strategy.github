---
name: internal-microsoft-markitdown
description: Use when converting any file, URL, or YouTube video to Markdown with markitdown, when a YouTube transcript is requested, or when markitdown extras or plugins are mentioned. Route Markdown structure, fence, or link review to /internal-markdown, and workbook or tabular data integrity to /internal-excel.
---

# Internal Microsoft Markitdown

Convert the source to Markdown with markitdown.

## When to use

- Any request to convert a document, page, or media source to Markdown with
  markitdown.
- YouTube transcript extraction through markitdown.
- Choosing between the markitdown CLI, the Python API, and plugins.

## When not to use

- Markdown structure, fence, or link review: route it to `/internal-markdown`.
- Workbook or tabular data integrity: route it to `/internal-excel`.
- Summarizing or rewriting a transcript after conversion; the contract ends at
  Markdown output.

## Privilege and input safety

Markitdown performs I/O with the privileges of the current process, including
network fetches for URI inputs.

- In shared or hosted contexts, sanitize untrusted paths and URIs before
  conversion:
  - Accept only `http` and `https` URIs.
  - Reject private, loopback, and link-local addresses, also after redirects.
  - Keep file paths inside the allowed folder: the one set in the configuration or
    by the person who runs the service, never by the sender of the path.
  - Resolve the path, including symbolic links, before you check it.
  - If no allowed folder is set, ask the person who runs the service. Without an
    answer, do not convert.
- If the source is untrusted, prefer local files over remote URIs.

## Execution rules

- Use the smallest command that yields the artifact. Do not re-read the source,
  except to list its main headings for [Validation](#validation).
- For one-shot conversions and file outputs, prefer the CLI.
- If the result feeds code, prefer the Python API:
  `from markitdown import MarkItDown; MarkItDown().convert(source, **kwargs).text_content`.
  `source` is a path, URI, or stream. `kwargs` include
  `youtube_transcript_languages`.
- If a conversion returns an error, read
  [`references/failure-modes.md`](references/failure-modes.md) before retrying.
  Most observed failures are environmental. Flags do not fix transcript
  failures. For an unsupported format, check the `-x` and `-m` hints first.

## Environment map

The CLI and the Python API can resolve to different installs. Before debugging,
identify the serving install (the one running your command or code):

- CLI: `command -v markitdown` and `pipx list`.
- Python API:
  `<python> -c 'import markitdown, sys; print(markitdown.__file__, sys.executable)'`,
  where `<python>` is the interpreter that runs your code.

A missing extra in one install is not a missing feature; verify the serving
install first. Install missing extras there:

- CLI installed with pipx (isolated venv): `pipx inject markitdown <package>`.
  Inject the dependency package directly (for example
  `youtube-transcript-api`), not an extra-spec string such as
  `markitdown[<extra>]`.
- Python API or CLI outside pipx:
  `<python> -m pip install 'markitdown[<extra>]'`, where `<python>` is the
  interpreter that serves it.

## Commands

With the CLI, always save conversions with `-o`; do not rely on truncated
console output as evidence.

- File: `markitdown FILE -o OUT.md`.
- URL: `markitdown 'URL' -o OUT.md`.
- YouTube: use the canonical form,
  `markitdown 'https://www.youtube.com/watch?v=<ID>' -o OUT.md`. Transcript
  output requires the `youtube-transcription` extra in the serving install.
  Transcripts are auto-generated captions joined as plain text, without
  timestamps.
- Stdin stream without a usable filename:
  `<producer> | markitdown -x <extension> -o OUT.md`. If the hint changes
  detection, add `-m <mimetype>` or `-c <charset>`.
- Plugins: `markitdown --list-plugins` to enumerate, `-p` to enable.

## Validation

Confirm that the output contains the expected section anchors. With the CLI, or
if the user asked for a file, also confirm that the output file exists.

The expected section anchors are:

- YouTube: the heading `### Transcript` and any heading that the user names.
- Other sources: the headings that the user names. If the user names none, the
  main headings of the source.

If YouTube output contains title, description, and chapters but no
`### Transcript` section, the serving install lacks `youtube-transcript-api`.
Install it as [Environment map](#environment-map) describes, then convert and
validate once more.

If a source other than YouTube has no headings and the user names none, confirm
that the output is not empty. Deliver it, and report that there were no headings
to check and that completeness is not verified.

If the output is empty, or if an expected file or anchor is still missing after
the second conversion or is missing for any other reason, stop and report the
conversion as unverified.
