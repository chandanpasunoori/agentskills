---
name: contract-first-proto
description: Contract-first workflow for Protocol Buffer APIs. Never edit generated code; never change a .proto without the user's explicit permission; keep wire compatibility (never reuse or renumber fields, reserve what you remove); prefix enum values even where lint allows otherwise; register access rules for new RPCs. Use when a task needs a new or changed RPC, message, field, enum or endpoint, when the user says "add an endpoint", "change the API" or "edit the proto", or when reviewing a proto diff.
---

# Contract-first proto

The `.proto` files are the API contract. Server stubs, gateway code and client SDKs are
generated from them. A careless proto edit breaks every client compiled against the old one.

## Hard rules

1. **Ask before editing any `.proto` file.** State the exact change (message, field, number,
   type) and wait for the user's yes for that change. If a fix seems to need a proto change, the
   change goes back to the user as a proposal, not into the code.
2. **Never edit generated code.** Change the `.proto`, then regenerate. A diff that touches
   generated files without a matching proto change is a finding.
3. **Don't commit formatter churn in generated files.** If a different local toolchain reformats
   generated code, restore those files and leave them out of the diff.

## Compatibility

- **Never reuse or renumber a field number,** and never change a field's type or cardinality in
  place. Add a new field instead.
- **Removing a field:** add `reserved <number>;` and `reserved "<name>";`. Also reserve numbers
  that ever shipped in a preview or pre-release build: someone may still send them.
- **Enums:** prefix every value with the enum's name (`STATUS_ACTIVE`), and make the zero value
  `<ENUM>_UNSPECIFIED`. **A disabled lint rule is not permission.** Rules switched off for legacy
  protos don't license new code to break the convention.
- **Integer widths:** match the types the schema already uses. Don't narrow a type (`uint32`
  instead of `uint64`) to bound a value; validate the value instead.
- New fields need a consumer. A field nothing reads yet is a question for the user, not
  something to add "for later".
- No internal names in field names, enum values or comments that clients will see.

## Workflow

1. Get permission for the specific proto change.
2. Edit the schema, keeping the change minimal.
3. Lint and regenerate with the repo's targets (for example `buf lint`, `buf generate`, or the
   Makefile equivalents). Regenerate the client SDKs the repo generates when the change affects
   them.
4. Implement the server side for new or changed RPCs.
5. **Register access rules for new RPCs.** If the service keeps an access or permission map per
   method, every new RPC needs an entry. Run the repo's access check if it has one. Mutating
   RPCs need a write-level permission, not just read.
6. Run the full validation loop: format, build, the access check, then tests.

## Done means

- The `.proto` changed only with permission, and generated code changed only by regenerating it.
- Removed field numbers and names are reserved, and every new enum value carries its prefix.
- Lint, generation, build, the access check and tests pass.
