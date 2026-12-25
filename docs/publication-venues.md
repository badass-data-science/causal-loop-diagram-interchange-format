# Where a standard like this gets published

Notes from 2026-12-19. **Status: from general knowledge, not yet
researched with sources.** Verify each venue's process and terms before
relying on it or citing it in the paper.

## Routes, from lightest to heaviest

1. **Self-published open specification (the usual starting point)**
   - A versioned spec document and JSON Schema in a public GitHub repo,
     with the schema served at a stable `$id` URL
     (`https://w3id.org/cldif/schema/0.1`, D59; live since 2026-12-24,
     perma-id/w3id.org#7635). JSON Graph Format works this way (see
     [prior-art-review.md](prior-art-review.md)).
   - Each release archived on Zenodo for a citable DOI.
   - The schema listed on SchemaStore.org, so editors such as VS Code
     validate files automatically. Done for `*.cldif.json` on
     2026-12-25 (SchemaStore/schemastore#7026).
2. **A media type registered with IANA**, such as
   `application/vnd.<name>+json` (for this standard,
   `application/vnd.cldif+json`; D28). Registrations in IANA's vendor
   ("vnd.") tree go through a simple form, with no standards body
   involved.
3. **Papers alongside the spec**
   - The design rationale in a journal such as *System Dynamics Review*,
     or at the International System Dynamics Conference.
   - The reference validator in the *Journal of Open Source Software*.
   - arXiv for preprints.
4. **A W3C Community Group.** Free to start, with a light process and a
   patent agreement covering the final specification. It suits building
   a cross-organization community before anything formal.
5. **Formal standards bodies**
   - **OASIS** is the natural fit, since it published XMILE through a
     technical committee. Members pay, and the process takes years.
   - **IETF** suits internet protocols and formats more than domain
     modeling formats.
   - **ISO** works through national bodies and is the slowest route.

## Recommendation

Start with routes 1–3, and build a community through the System
Dynamics Society and groups like SDXorg (which hosts PySD). Consider
OASIS only once other organizations are using the format.

XMILE's path suggests that a working format with users and tools comes
first, and a formal standard later.

## To verify before citing

- [ ] IANA vendor-tree registration process and requirements (RFC 6838).
- [ ] W3C Community Group process and the Final Specification Agreement.
- [ ] OASIS technical committee process, costs and typical timeline;
      XMILE's history from proposal to OASIS Standard (December 2015).
- [x] SchemaStore.org submission process. Checked 2026-12-21 in
      <https://github.com/SchemaStore/schemastore/blob/master/CONTRIBUTING.md>:
      a self-hosted schema needs only a catalog entry (`name`,
      `description`, `fileMatch`, `url`, optional `versions`); draft-07
      is recommended and later drafts "not yet recommended".
- [x] w3id.org permanent identifiers, for the schema address (D59).
      Checked 2026-12-21 in <https://github.com/perma-id/w3id.org> and
      <https://docs.w3id.org/guides/create-an-id>: a pull request adds
      `ids/<name>/.htaccess` with redirect rules and a maintainer
      contact including a GitHub username; the target must be live over
      HTTPS first; 302 redirects are the default.
- [ ] Zenodo's GitHub release integration for DOIs.
- [ ] *Journal of Open Source Software* scope and review criteria.
- [ ] SDXorg's scope and activity.
