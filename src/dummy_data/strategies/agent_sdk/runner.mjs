#!/usr/bin/env node

import fs from "node:fs/promises";
import path from "node:path";
import process from "node:process";

import { query } from "@anthropic-ai/claude-agent-sdk/sdk.mjs";

function formatAssistantMessage(message) {
  const chunks = message?.message?.content;
  if (typeof chunks === "string") {
    return chunks;
  }
  if (!Array.isArray(chunks)) {
    return JSON.stringify(chunks ?? {}, null, 2);
  }
  return chunks
    .map((part) => {
      if (part?.type === "text") {
        return part.text ?? "";
      }
      if (part?.type === "tool_use") {
        return `[[tool:${part.name ?? "unknown"}]]\n${JSON.stringify(part.input, null, 2)}`;
      }
      if (part?.type === "tool_result") {
        return `[[tool-result:${part.name ?? "unknown"}]]\n${JSON.stringify(part.content ?? part.result ?? {}, null, 2)}`;
      }
      return JSON.stringify(part ?? {}, null, 2);
    })
    .join("\n\n");
}

function formatSystemMessage(message) {
  if (message?.subtype === "compact_boundary") {
    return "[system] --- compact boundary ---";
  }
  if (message?.content) {
    return `[system] ${message.content}`;
  }
  return "[system]";
}

function formatUserMessage(message) {
  const content = message?.message?.content;
  if (typeof content === "string") {
    return content;
  }
  return JSON.stringify(content ?? {}, null, 2);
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

  const { metadata, paths, agent } = manifest;
  const repoRoot = paths?.repo_root ?? process.cwd();
  const extractedDir = paths?.extracted_dir;
  const referenceCsv = paths?.reference_csv;
  const migrationDir = paths?.migration_dir;
  const outputDir = paths?.output_dir;
  const sessionDir = paths?.session_dir ?? path.dirname(manifestPath);

  const theme = metadata?.theme ?? "Generic";
  const rows = metadata?.rows_per_table ?? 5;
  const model = agent?.model ?? "claude-3-5-sonnet-latest";
  const maxSteps = agent?.max_steps ?? 50;

  const additionalPrompt = (metadata?.additional_prompt ?? "").trim();

  const prompt = `You are an autonomous Claude Agent operating inside a local repository.\n\n` +
    `Your mission is to generate ${rows} rows of themed dummy data (theme: "${theme}") for every migration template CSV located in:\n` +
    `${migrationDir}.\n\n` +
    (additionalPrompt ? `Additional instructions:\n${additionalPrompt}\n\n` : "") +
    `Context resources:\n` +
    `• Extracted org directory: ${extractedDir}\n` +
    `• Tables & fields reference: ${referenceCsv}\n` +
    `• Output directory for results: ${outputDir}\n` +
    `• Session artifacts should be stored under: ${sessionDir}\n\n` +
    `Workflow requirements:\n` +
    `1. Inspect the reference CSV to understand table schemas and lookup relationships.\n` +
    `2. Update the migration CSV templates by appending ${rows} data rows per table without altering headers or type hint rows.\n` +
    `   Ensure lookup values remain consistent across tables.\n` +
    `3. After editing, run the validator script: python scripts/validate_migration.py ${extractedDir}.\n` +
    `4. If the validator reports issues, iterate until warnings are resolved.\n` +
    `5. Summarize generated files and validator status in your final message.\n\n` +
    `Operational constraints:\n` +
    `• Operate non-interactively; do not wait for human confirmation.\n` +
    `• Prefer the Bash tool for running commands from the repository root (${repoRoot}).\n` +
    `• Use the Edit tool to modify CSV files, keeping CSV formatting intact.\n` +
    `• Avoid installing global packages or modifying unrelated project files.\n` +
    `• End the session with a concise summary when tasks are complete.\n`;

  const options = {
    cwd: repoRoot,
    model,
    permissionMode: "bypassPermissions",
    maxTurns: maxSteps,
    executable: process.execPath,
    additionalDirectories: [
      repoRoot,
      outputDir,
      migrationDir,
      extractedDir,
      sessionDir,
    ].filter(Boolean),
    settingSources: [],
    env: {
      ...process.env,
      DUMMY_DATA_THEME: theme,
      DUMMY_DATA_ROWS: String(rows),
      DUMMY_DATA_REFERENCE_CSV: referenceCsv ?? "",
      DUMMY_DATA_MIGRATION_DIR: migrationDir ?? "",
      DUMMY_DATA_OUTPUT_DIR: outputDir ?? "",
    },
  };

  let exitCode = 0;
  try {
    const stream = query({ prompt, options });
    for await (const message of stream) {
      switch (message.type) {
        case "assistant":
          console.log("\n[assistant]\n" + formatAssistantMessage(message));
          break;
        case "partial_assistant":
          // Streamed updates
          process.stdout.write(message.delta ?? "");
          break;
        case "user":
          console.log("\n[user]\n" + formatUserMessage(message));
          break;
        case "system":
          console.log(formatSystemMessage(message));
          break;
        case "result":
          if (message.subtype !== "success") {
            exitCode = 1;
            console.error("Agent session ended with errors:", JSON.stringify(message, null, 2));
          } else {
            console.log("\n[agent-session]");
            console.log(JSON.stringify(message, null, 2));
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
