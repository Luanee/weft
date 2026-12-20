import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";

const [repository, ...extra] = process.argv.slice(2);
if (!/^[\w.-]+\/[\w.-]+$/.test(repository) || extra.length) {
  console.error("Usage: pnpm labels:sync OWNER/REPO");
  process.exit(1);
}

const catalog = new URL("../.github/labels.json", import.meta.url);
const labels = JSON.parse(readFileSync(catalog, "utf8"));

for (const { name, color, description } of labels) {
  execFileSync(
    "gh",
    [
      "label",
      "create",
      name,
      "--repo",
      repository,
      "--color",
      color,
      "--description",
      description,
      "--force",
    ],
    { stdio: "inherit" },
  );
}
