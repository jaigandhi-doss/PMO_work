# Automated DOSS Data Upload System

This directory contains tools for automatically uploading migration data to DOSS, including support for parent-child table relationships.

## Directory Structure

```
automated_upload/
├── scripts/          # Executable scripts for each phase
├── src/              # Reusable modules and core logic
└── test_data/        # Sample data for testing
```

## Workflow Overview

1. **Prep Migration** - Organize CSVs into child/non-child folders, add Parent Row ID column
2. **Upload Non-Child Tables** - Upload parent and independent tables in dependency order
3. **Download Parent Tables** - Re-download parent tables with DOSS-generated Row IDs
4. **Populate Child Parent IDs** - Match child rows to parents and populate Parent Row ID
5. **Upload Child Tables** - Upload child tables with proper parent references
6. **Master Orchestration** - Run entire workflow automatically

## Development Status

Currently implementing Phase 1: Enhanced migration preparation script.

See main project CLAUDE.md for detailed documentation on the overall data model analysis workflow.
