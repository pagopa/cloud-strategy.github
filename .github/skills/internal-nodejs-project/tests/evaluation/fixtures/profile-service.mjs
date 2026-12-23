import { displayName } from "./display-name.mjs";

export class DirectoryUnavailable extends Error {}

// `directory` calls the remote company directory over HTTP.
export async function loadProfile(id, directory) {
  try {
    const person = await directory.find(id);
    return { status: "ok", name: displayName(person) };
  } catch (error) {
    return { status: "unavailable" };
  }
}
