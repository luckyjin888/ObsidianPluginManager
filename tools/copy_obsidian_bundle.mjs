import { copyFileSync, existsSync, statSync } from "node:fs";

const source = new URL("../mobile-plugin/main.js", import.meta.url);
const destination = new URL("../main.js", import.meta.url);

if (!existsSync(source) || !statSync(source).isFile() || statSync(source).size === 0) {
  console.error("Obsidian adapter bundle is missing or empty. Run the mobile-plugin build first.");
  process.exit(1);
}

copyFileSync(source, destination);
console.log("Created root-level main.js for Obsidian Community Directory build verification.");
