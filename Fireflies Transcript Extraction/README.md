# Fireflies Transcript Extraction Tools

A collection of Python scripts to fetch meeting lists and extract full transcripts from Fireflies.ai using their GraphQL API.

## Table of Contents

- [Overview](#overview)
- [Setup](#setup)
- [Scripts](#scripts)
- [Workflows](#workflows)
- [File Structure](#file-structure)
- [Troubleshooting](#troubleshooting)

## Overview

These tools allow you to:
1. **List all meetings** from your Fireflies.ai account with details (title, date, attendees)
2. **Extract full transcripts** for specific meetings and save them as markdown files
3. **Incrementally update** your meeting list to fetch only new meetings

## Setup

### 1. Install Dependencies

```bash
pip install requests python-dateutil
```

### 2. Get Your Fireflies.ai API Key

1. Go to https://app.fireflies.ai/
2. Navigate to **Settings** → **Integrations** → **API Key**
3. Copy your API key (it will look like: `eyJhbGciOi...`)

### 3. Set Environment Variable

**For current terminal session:**
```bash
export FIREFLIES_TOKEN="your_api_key_here"
```

**For persistent setup (add to ~/.bashrc or ~/.zshrc):**
```bash
echo 'export FIREFLIES_TOKEN="your_api_key_here"' >> ~/.bashrc  # or ~/.zshrc
source ~/.bashrc  # or source ~/.zshrc
```

### 4. Verify Setup

```bash
python test_fireflies_api.py <any_meeting_id>
```

## Scripts

### 1. `list_fireflies_meetings.py`

Fetches a list of meetings from your Fireflies.ai account and exports to CSV.

**Basic Usage:**
```bash
# Fetch all meetings
python list_fireflies_meetings.py

# Fetch only 10 most recent meetings
python list_fireflies_meetings.py --limit 10

# Fetch only meeting IDs (for use with extractor)
python list_fireflies_meetings.py --ids-only

# Update existing CSV with only new meetings
python list_fireflies_meetings.py --latest

# Custom output filename
python list_fireflies_meetings.py --output my_meetings.csv
```

**Flags:**
- `--limit N` - Fetch only N most recent meetings
- `--output FILE` - Specify output filename (default: `meetings.csv`)
- `--ids-only` - Export only meeting IDs (default output: `meeting_ids.csv`)
- `--latest` - Fetch only meetings newer than the latest in existing CSV and append them

**Output:**

Creates a CSV file with columns:
- **Meeting ID** - Unique identifier for the meeting
- **Title** - Meeting title
- **Date** - Meeting date/time
- **Attendee Emails** - All participant emails (semicolon-separated)

Example `meetings.csv`:
```csv
Meeting ID,Title,Date,Attendee Emails
01K8PGT9AP4JFH59R0K6SXAD65,Team Standup,2024-01-15 10:00:00,alice@company.com; bob@company.com
01K8PHT9BP5KGI60R1L7TYBD76,Product Review,2024-01-16 14:30:00,carol@company.com; dave@company.com
```

### 2. `fireflies_meeting_extractor.py`

Extracts full transcripts for meetings and saves them as markdown files.

**Basic Usage:**
```bash
# Extract a single meeting by ID
python fireflies_meeting_extractor.py 01K8PGT9AP4JFH59R0K6SXAD65

# Extract all meetings from a CSV file
python fireflies_meeting_extractor.py --csv meetings.csv

# Extract from ID-only CSV
python fireflies_meeting_extractor.py --csv meeting_ids.csv
```

**Output:**

Creates a directory named `{csv_filename}_transcripts/` containing markdown files for each meeting.

For example, using `meetings.csv` creates:
```
meetings_transcripts/
├── Team Standup.md
├── Product Review.md
└── Client Call.md
```

Each markdown file contains:
- Meeting title
- Date
- List of speakers
- Full transcript with timestamps and speaker attribution

Example transcript format:
```markdown
# Team Standup

_Date: 2024-01-15 10:00:00_

## Speakers
- Alice Smith (id: 12345)
- Bob Johnson (id: 67890)

## Transcript

[0.0s] **Alice Smith**: Good morning everyone, let's get started.
[3.2s] **Bob Johnson**: Morning! I have updates on the project.
[7.5s] **Alice Smith**: Great, go ahead.
```

### 3. `test_fireflies_api.py`

Debug tool to test API connectivity and query different fields.

**Usage:**
```bash
python test_fireflies_api.py <meeting_id>
```

Runs progressive tests to identify which API fields are causing issues.

## Workflows

### First Time: Fetch All Meetings and Transcripts

```bash
# Step 1: Get all your meetings
python list_fireflies_meetings.py --ids-only

# Step 2: Extract all transcripts
python fireflies_meeting_extractor.py --csv meeting_ids.csv
```

**Result:**
- `meeting_ids.csv` - List of all meeting IDs
- `meeting_ids_transcripts/` - Directory with all transcripts

### Regular Updates: Fetch Only New Meetings

```bash
# Step 1: Update your CSV with new meetings only
python list_fireflies_meetings.py --ids-only --latest

# Step 2: Extract new transcripts (will only process new IDs)
python fireflies_meeting_extractor.py --csv meeting_ids.csv
```

The `--latest` flag:
1. Reads your existing CSV
2. Finds the most recent meeting date
3. Fetches only meetings after that date
4. Appends them to the CSV (avoids duplicates)

### Get Meeting Details (with attendees)

```bash
# Full details including attendee emails
python list_fireflies_meetings.py

# Update with only new meetings
python list_fireflies_meetings.py --latest
```

**Result:**
- `meetings.csv` - Includes titles, dates, and attendee emails

## File Structure

```
Fireflies Transcript Extraction/
├── README.md                          # This file
├── list_fireflies_meetings.py         # Fetch meeting lists
├── fireflies_meeting_extractor.py     # Extract transcripts
├── test_fireflies_api.py              # Debug tool
├── meetings.csv                       # Output: Full meeting details
├── meeting_ids.csv                    # Output: Just meeting IDs
├── meetings_transcripts/              # Output: Transcripts from meetings.csv
│   ├── Team Standup.md
│   └── Product Review.md
└── meeting_ids_transcripts/           # Output: Transcripts from meeting_ids.csv
    ├── Team Standup.md
    └── Product Review.md
```

## Troubleshooting

### "auth_failed" Error

**Problem:** Your API token is invalid, expired, or not set.

**Solution:**
1. Generate a new API key from https://app.fireflies.ai/
2. Update your environment variable:
   ```bash
   export FIREFLIES_TOKEN="your_new_token_here"
   ```

### "500 Server Error"

**Problem:** API authentication failed or invalid query.

**Solution:**
1. Verify your token is set: `echo $FIREFLIES_TOKEN`
2. Test with the debug script: `python test_fireflies_api.py <meeting_id>`
3. Check if you have access to the meeting ID

### No Transcripts Found

**Problem:** Query returned 0 results.

**Solution:**
1. Verify you have meetings in your Fireflies account
2. Check if using `--latest` when no CSV exists (remove the flag for first run)
3. Ensure your API key has permission to access transcripts

### "Meeting ID not found"

**Problem:** The meeting ID doesn't exist or you don't have access.

**Solution:**
1. Verify the meeting ID is correct
2. Check you're logged into the right Fireflies account
3. Ensure the meeting hasn't been deleted

### CSV Already Has All Meetings

**Problem:** Using `--latest` but all meetings are already in the CSV.

**Solution:** This is expected! The script will report "No new meetings to add."

## API Rate Limits

Fireflies.ai API has the following limits:
- Maximum 50 transcripts per query (handled automatically with pagination)
- If you encounter rate limiting, add delays between requests or contact Fireflies support

## Tips

1. **Use `--ids-only` for regular extraction** - Smaller CSV files, faster processing
2. **Use `--latest` for incremental updates** - Only fetch new meetings
3. **Keep both CSVs** - `meetings.csv` for reference (with attendees), `meeting_ids.csv` for extraction
4. **Backup your transcripts** - The markdown files contain all meeting data

## Support

For issues with:
- **These scripts**: Check the error message and troubleshooting section
- **Fireflies API**: Contact Fireflies support at https://fireflies.ai/
- **API Documentation**: https://docs.fireflies.ai/

## License

These scripts are provided as-is for personal use with Fireflies.ai accounts.
