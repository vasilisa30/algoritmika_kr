import fs from "fs";
import path from "path";
const roots = ["backend", "frontend/src"].map((p) => path.resolve(process.cwd(), p));
const extensions = /\.(py|txt|env|jsx?|css|json|html|js|mjs)$/i;
function walk(dir) {
  if (!fs.existsSync(dir)) return;
  for (const name of fs.readdirSync(dir)) {
    if (name === "node_modules" || name === ".venv" || name === "__pycache__") continue;
    const filePath = path.join(dir, name);
    if (fs.statSync(filePath).isDirectory()) { walk(filePath); continue; }
    if (!extensions.test(name)) continue;
    const buffer = fs.readFileSync(filePath);
    if (!buffer.includes(0)) continue;
    fs.writeFileSync(filePath, buffer.toString("utf16le"), "utf8");
    console.log("fixed", filePath);
  }
}
for (const root of roots) walk(root);