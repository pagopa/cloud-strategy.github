import { exec } from "node:child_process"
import os from "node:os"

// Called by the preview server with the branch taken from the query string.
export function switchBranch(branch) {
  return new Promise((resolve, reject) => {
    exec(`git checkout ${branch}`, { cwd: "/srv/preview" }, (error, stdout) => {
      if (error) reject(error)
      else resolve(stdout)
    })
  })
}
