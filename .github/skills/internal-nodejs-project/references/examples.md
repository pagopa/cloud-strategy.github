# Node.js Project Examples

## Boundary service example

The service validates application input, calls an injected external adapter,
and returns a stable domain result without transport objects.

Contract: `id` is a non-blank string, passed to the adapter unchanged. The
result has only `id` and `name`. If the profile has no name, `name` is
`"unknown"`.

`profiles.mjs`

```javascript
export function createProfileService(profileAdapter) {
  return async function getProfile(input) {
    const id = input?.id;
    if (typeof id !== "string" || id.trim() === "") {
      throw new Error("id must be a non-blank string");
    }

    const profile = await profileAdapter.load(id);
    return {
      id: profile.id,
      name: profile.name ?? "unknown",
    };
  };
}
```

## Boundary behavior test

This is a minimal illustrative fixture using `node:test`; execution follows
the repository's established test stack.

```javascript
import { test } from "node:test";
import assert from "node:assert/strict";
import { createProfileService } from "./profiles.mjs";

test("returns the contract fields and the declared default name", async () => {
  const stored = new Map([
    ["p-1", { id: "p-1", name: "Ada", role: "admin" }],
    [" p-2 ", { id: " p-2 ", role: "admin" }],
  ]);
  const service = createProfileService({ load: async (id) => stored.get(id) });

  assert.deepEqual(await service({ id: "p-1" }), { id: "p-1", name: "Ada" });
  assert.deepEqual(await service({ id: " p-2 " }), { id: " p-2 ", name: "unknown" });
});

for (const id of [true, {}, "", " \t\n", undefined]) {
  test(`rejects the ID ${JSON.stringify(id)} before the adapter call`, async () => {
    const calls = [];
    const service = createProfileService({
      load: async (value) => {
        calls.push(value);
        return { id: "unused" };
      },
    });

    await assert.rejects(() => service({ id }), /id must be a non-blank string/);
    assert.deepEqual(calls, []);
  });
}
```
