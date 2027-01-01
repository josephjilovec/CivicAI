# Evidence capture, comparison and human review

CivicAI's evidence endpoints are a **local, append-only application workflow**
for text that you have already obtained and are authorized to use. They do not
fetch URLs, contact agencies, submit records requests, authenticate source
documents, or determine wrongdoing. Do not ingest sensitive or non-public data.
The existing `/data/ingest` workflow remains available for unversioned records;
legacy data is not silently backfilled with invented retrieval dates.

## Synthetic example

Run from `backend` with the project's Python environment active:

```sh
python -m examples.evidence_demo > synthetic-evidence-report.json
```

This creates an isolated in-memory test database containing only two invented
versions and one human review note. It prints a JSON report and comparison.
The example's line diff is:

```diff
--- demo-budget-001@1
+++ demo-budget-001@2
@@ -1,2 +1,2 @@
-Maintenance: 100 dollars
+Maintenance: 120 dollars
 Training: 50 dollars
```

The report contains the exact later excerpt, a self-attested reviewer label, a
`needs_context` disposition, the source URL and retrieval timestamp, content and
manifest hashes, and a note that the reason for the change is not established.
It contains no automated conclusions. Example IDs, local recording/review times,
and manifests depend on the specific run; the content hashes and diff are stable.

## API (interactive documentation at localhost:8000/docs)

All paths below use the prefix `/api/v1/evidence`.

1. Obtain a public record by an authorized process outside CivicAI. Retain the
   original file and record when you obtained it. Paste exact text (up to
   200,000 characters); do not paste credentials, private data, or sensitive
   personal details. Choose a stable, case-sensitive `record_key` for that record.
2. `POST /snapshots` with the first snapshot:

   ```json
   {
     "record_key": "example-budget",
     "source_type": "budget",
     "title": "Synthetic maintenance record",
     "source_url": "https://example.invalid/budget",
     "retrieved_at": "2026-12-01T15:00:00Z",
     "content": "Maintenance: 100 dollars\n",
     "synthetic": true
   }
   ```

   The response returns `snapshot_id`, `data_source_id`, `document_id`, the
   content SHA-256, and the provenance manifest SHA-256. `retrieved_at` is
   supplied by the user, must contain a timezone and is normalized to UTC;
   `recorded_at` is when this application stored the snapshot.
3. For each later capture, use the same record key, the new retrieval time and
   exact text, and set `expected_previous_snapshot_id` to the current last ID.
   This prevents accidentally overwriting or branching the record. Captures
   must be chronological and cannot mix synthetic with non-synthetic records.
   Repeated content is permitted: it records an observation that text was unchanged.
   A stale predecessor/concurrent revision returns 409; reload the current record.
4. `GET /snapshots/{snapshot_id}` retrieves the original stored text and manifest.
   `GET /diff?before_id=...&after_id=...` compares two chronological versions of
   the same logical record. Diff is line-oriented; line-ending-only differences
   may yield an empty diff while `content_changed=true` and hashes differ.
5. After **human review**, `POST /reviews` with the snapshot ID, one-based inclusive
   start and end lines (up to 50 lines/10,000 characters), a reviewer label,
   disposition (`checked_in_context`, `needs_context`, `not_relevant`), and a
   context note. The application extracts the exact cited text rather than
   trusting a supplied quotation and records the snapshot digest and review hash.
   Treat context notes as unverified interpretations; a label is not authentication.
6. `GET /records/{record_key}` exports the full manifest chain and source-cited
   review entries. The response includes a clear qualification and
   `automated_conclusions: []`. `data_source_id` may also be passed to the existing
   `/api/v1/analysis/run` endpoint to explore heuristics; these are not promoted to
   reviewed evidence or findings.

## Integrity model and limitations

- Exact user-supplied text is stored in the existing document table and
  independently hashed as UTF-8 without normalization. These are text
  snapshots, **not** original PDF/image/file-byte preservation; retain originals
  outside CivicAI and verify transcription/OCR and metadata independently.
- Snapshot manifests use SHA-256 of canonical JSON (sorted keys, compact
  separators, UTF-8, no ASCII escaping). The manifest payload is the response
  excluding `manifest_sha256`, `qualification`, and `content`. It includes a
  schema version, identity and links to the previous snapshot and manifest.
  Review hashes use the same serializer on the review response excluding
  `review_sha256` and `qualification`. A report's review entries additionally
  display source URL, retrieval timestamp, revision, content hash and
  interpretation status for convenience (these additional display fields are
  not included in the review digest).
- The chain and cited review excerpts are revalidated before reporting. A
  detected mutation returns HTTP 409 rather than a successful report.
  Application endpoints are append-only; there are no API update/delete
  operations for snapshots or reviews. This is **not** cryptographic
  notarization, nonrepudiation or tamper-proof storage: a database operator
  could rewrite data and hashes, delete the latest revision/review, or restore
  an old database. Preserve exported manifests and original sources separately
  as trusted comparison material; backups/access controls remain necessary.
- The application does not validate the truth of a provided source URL, user
  retrieval timestamp, identity, review note or interpretation. The source URL
  is never fetched by this workflow. No conclusion about misconduct,
  responsibility, legality, cost appropriateness or intent follows from a
  textual change or reviewer note.
- On startup, existing SQLite databases keep their legacy data; new evidence
  tables are added using the existing SQLAlchemy metadata initializer. The
  evidence workflow is tested against SQLite only; concurrent-write conflict
  logic is guarded by a unique database revision constraint but multiuser
  operation and PostgreSQL migration behavior are not certified. No production
  authentication, signing or retention controls are provided. Keep the service
  local and do not use it as the sole evidence system in a legal proceeding.
