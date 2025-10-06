#!/usr/bin/env node

import fs from "node:fs/promises";
import path from "node:path";
import process from "node:process";

import { query } from "@anthropic-ai/claude-agent-sdk/sdk.mjs";

function renderAssistant(message) {
  const chunks = message?.message?.content;
  if (typeof chunks === "string") {
    return chunks;
  }
  if (!Array.isArray(chunks)) {
    return JSON.stringify(chunks ?? {}, null, 2);
  }
  return chunks
    .map((part) => {
      switch (part?.type) {
        case "text":
          return part.text ?? "";
        case "tool_use":
          return `[[tool:${part.name ?? "unknown"}]]\n${JSON.stringify(part.input, null, 2)}`;
        case "tool_result":
          return `[[tool-result:${part.name ?? "unknown"}]]\n${JSON.stringify(part.content ?? part.result ?? {}, null, 2)}`;
        default:
          return JSON.stringify(part ?? {}, null, 2);
      }
    })
    .join("\n\n");
}

function renderUser(message) {
  const content = message?.message?.content;
  if (typeof content === "string") {
    return content;
  }
  return JSON.stringify(content ?? {}, null, 2);
}

function renderSystem(message) {
  if (message?.subtype === "compact_boundary") {
    return "[system] --- compact boundary ---";
  }
  if (message?.content) {
    return `[system] ${message.content}`;
  }
  return "[system]";
}

function buildPrompt(manifest) {
  const systemPrompt = manifest?.prompt?.system ?? "You are a Claude agent assisting with migration automation.";
  const sessionType = manifest?.session_type ?? "migration_session";
  const paths = manifest?.paths ?? {};
  const commands = manifest?.commands ?? {};
  const metadata = manifest?.metadata ?? {};
  const context = manifest?.prompt?.context ?? {};

  const sections = [systemPrompt.trim()];

  const addSection = (title, lines) => {
    if (!lines.length) return;
    sections.push(`${title}:\n${lines.join("\n")}`);
  };

  const commonLines = [];
  if (paths.repo_root) commonLines.push(`• Repository root: ${paths.repo_root}`);
  if (paths.extracted_dir) commonLines.push(`• Extracted org: ${paths.extracted_dir}`);
  if (paths.subprojects_root) commonLines.push(`• Subprojects root: ${paths.subprojects_root}`);
  if (paths.source_dir) commonLines.push(`• Source data: ${paths.source_dir}`);
  if (paths.templates_dir) commonLines.push(`• Templates: ${paths.templates_dir}`);
  if (paths.reference_csv) commonLines.push(`• Reference CSV: ${paths.reference_csv}`);
  if (paths.todo_state) commonLines.push(`• To-do state: ${paths.todo_state}`);
  addSection("Key Paths", commonLines);

  const contextLines = Object.entries(context).map(([key, value]) => `• ${key}: ${Array.isArray(value) ? value.join(", ") : value}`);
  addSection("Context", contextLines);

  const commandLines = Object.entries(commands).map(([name, cmd]) => `• ${name}: ${Array.isArray(cmd) ? cmd.join(" ") : cmd}`);
  addSection("Commands", commandLines);

  if (sessionType === "migration_organizer") {
    addSection("Organizer Notes", [
      "• Review source CSV files and templates to define focused migration subprojects.",
      "• Populate subproject directories that already exist; do not delete existing work unless necessary.",
      "• Update each subproject's state.json with status, notes, and dependencies.",
      "• Do not run data validation or generate new data rows in this phase.",
    ]);
  } else if (sessionType === "migration_orchestrator") {
    addSection("Orchestrator Notes", [
      "• Manage the migration to-do list, launching migrator sub-sessions as needed.",
      "• After each migrator run, execute the validation command and update task statuses.",
      "• Record dependencies and blockers inside todo_state.json and subproject state files.",
      "• Continue until validation succeeds without warnings across all tables.",
    ]);
  } else if (sessionType === "migration_migrator") {
    addSection("Migrator Goals", [
      "• Transform the provided source CSV data so it matches the target template schema.",
      "• Keep headers and type-hint rows intact; operate only within the subproject directory.",
      "• Request validation via the orchestrator (if available) and report any dependencies you cannot resolve.",
      "• Success is achieved when validate_migration.py runs cleanly for this subproject's tables.",
    ]);
  }

  sections.push("Operate non-interactively, using the Bash tool for commands and Edit tool for file updates. Summarize completed actions and outstanding work before ending the session.");

  return sections.join("\n\n");
}

async function main() {
  const manifestPath = process.argv[2];
  if (!manifestPath) {
    console.error("Usage: runner.mjs <manifest.json>");
    process.exit(1);
  }

  let manifest;
  try {
    const payload = await fs.readFile(manifestPath, "utf-8");
    manifest = JSON.parse(payload);
  } catch (error) {
    console.error(`Failed to read manifest at ${manifestPath}:`, error);
    process.exit(2);
  }

  const { paths = {}, agent = {} } = manifest;
  const repoRoot = paths.repo_root ?? process.cwd();
  const maxSteps = agent.max_steps ?? 60;
  const model = agent.model ?? "claude-sonnet-4-5-20250929";
  const sessionDir = paths.session_dir ?? path.dirname(manifestPath);

  const prompt = buildPrompt(manifest);

  const directories = new Set([
    repoRoot,
    paths.extracted_dir,
    paths.subprojects_root,
    paths.source_dir,
    paths.templates_dir,
    paths.todo_state ? path.dirname(paths.todo_state) : undefined,
    sessionDir,
  ]);

  const options = {
    cwd: repoRoot,
    model,
    permissionMode: "bypassPermissions",
    maxTurns: maxSteps,
    executable: process.execPath,
    additionalDirectories: Array.from(directories).filter(Boolean),
    env: {
      ...process.env,
      MIGRATION_SESSION_TYPE: manifest.session_type ?? "migration_session",
      MIGRATION_EXTRACTED_DIR: paths.extracted_dir ?? "",
      MIGRATION_SUBPROJECTS_ROOT: paths.subprojects_root ?? "",
      ANTHROPIC_BETA: process.env.ANTHROPIC_BETA ?? "context-1m-2025-08-07",
    },
  };

  let exitCode = 0;
  try {
    const stream = query({ prompt, options });
    for await (const message of stream) {
      switch (message.type) {
        case "assistant":
          console.log("\n[assistant]\n" + renderAssistant(message));
          break;
        case "partial_assistant":
          process.stdout.write(message.delta ?? "");
          break;
        case "user":
          console.log("\n[user]\n" + renderUser(message));
          break;
        case "system":
          console.log(renderSystem(message));
          break;
        case "result":
          if (message.subtype !== "success") {
            exitCode = 1;
            console.error("Agent session ended with errors:", JSON.stringify(message, null, 2));
          } else {
            console.log("\n[agent-session]\n" + JSON.stringify(message, null, 2));
          }
          break;
        default:
          console.log(JSON.stringify(message, null, 2));
      }
    }
  } catch (error) {
    console.error("Agent runner encountered an error:", error);
    exitCode = 1;
  }

  process.exit(exitCode);
}

main();
