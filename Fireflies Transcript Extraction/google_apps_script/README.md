# Fireflies Transcript Sync - Google Apps Script

Automatically sync Fireflies.ai meeting transcripts to Google Sheets and Drive with intelligent keyword-based classification.

## Overview

This Google Apps Script provides a zero-infrastructure solution for organizing Fireflies meeting transcripts:

- **📊 Meeting Log** - Google Sheet with meeting metadata (ID, date, title, attendees)
- **📁 Auto-organized transcripts** - Markdown files sorted by customer/group
- **🔄 Automatic syncing** - Hourly fetch + classification
- **🔥 Custom menu** - Re-classify with one click, no script editor needed
- **⚡ Smart performance** - Batch operations, incremental syncs, duplicate detection

## Features

### Custom Menu in Google Sheets
- Access via **🔥 Fireflies Sync** menu in Meeting Log sheet
- Re-classify Last 500 Meetings (quick, 10-30 sec)
- Re-classify All Meetings (complete, shows time estimate)
- Run Full Sync (manual trigger)
- No script editor required

### Automatic Classification
- Define keywords per customer/group
- Meetings auto-sorted into Drive folders
- Non-exclusive (meetings can match multiple groups)
- Updates hourly + daily full sweep

### Incremental Sync
- Fetches only new meetings after initial backfill
- Handles large datasets (1000+ meetings)
- Duplicate detection and skipping
- Automatic retry on transient errors

## Prerequisites

- Google account with Google Drive
- Fireflies.ai account with API access
- Fireflies API key from: https://app.fireflies.ai/ → Settings → Integrations → API Key

## Quick Start

### 1. Create Folder Structure

In Google Drive, create:
```
Fireflies Transcripts/
├── Meeting Log (Google Sheet - leave empty)
└── Classification Keywords Helper Table (Google Sheet - add headers)
```

**Classification Keywords Helper Table** headers:
- Column A: `Customer / Group`
- Column B: `Key Words / Domains`

Example data:
| Customer / Group | Key Words / Domains |
|------------------|---------------------|
| Acme Corp | acme, acmecorp.com, john@acme.com |
| Internal Team | standup, sprint, retrospective |

### 2. Install Script

1. Open **Meeting Log** sheet
2. **Extensions** → **Apps Script**
3. Delete default code
4. Copy entire contents of `FirefliesSync.gs`
5. Paste into editor
6. Rename file from "Code" to "FirefliesSync"
7. Click **Save**

### 3. Set API Token

**Method 1: Script Properties (Recommended)**
1. Click **Project Settings** (gear icon)
2. Scroll to **Script Properties**
3. Click **Add script property**
   - Name: `FIREFLIES_TOKEN`
   - Value: Your API key
4. Click **Save**

**Method 2: Environment Variable**
```javascript
// Not recommended for Google Apps Script
```

### 4. Authorize Script

1. Select any function (e.g., `getFirefliesToken`)
2. Click **Run**
3. Click **Review permissions**
4. Select your Google account
5. Click **Advanced** → **Go to Fireflies Sync (unsafe)**
6. Click **Allow**

### 5. Run Initial Sync

**For small datasets (<1000 meetings):**
```
1. Select: syncFirefliesMeetings
2. Click Run
3. Wait 2-5 minutes
4. Check Meeting Log for data
```

**For large datasets (1000+ meetings):**
```
1. Ensure INITIAL_SYNC_MODE is true (line 43 in script)
2. Select: syncFirefliesMeetings
3. Click Run
4. Script will timeout after ~850 meetings (expected)
5. Click Run again to continue
6. Repeat until all meetings fetched
7. Set INITIAL_SYNC_MODE to false (line 43)
```

### 6. Set Up Automatic Triggers

```
1. Select: setupProductionTriggers
2. Click Run
3. Verify in Triggers section (clock icon):
   - syncFirefliesMeetings (every hour)
   - hourlyReclassifyLast500 (every hour)
   - dailyReclassifyAll (daily at 2 AM)
```

Done! Your system is now fully automated.

## Daily Usage

### Using the Custom Menu (Easiest)

The **🔥 Fireflies Sync** menu appears in your Meeting Log sheet's menu bar.

**After updating keywords:**
```
1. Update Classification Keywords Helper Table
2. Click: 🔥 Fireflies Sync → Re-classify Last 500 Meetings
3. Wait 10-30 seconds
4. Check Drive folders
```

**For complete re-organization:**
```
1. Click: 🔥 Fireflies Sync → Re-classify All Meetings
2. Confirm (shows time estimate)
3. Wait for completion
4. Check Drive folders
```

### Menu Options

| Option | Speed | When to Use |
|--------|-------|-------------|
| Re-classify Last 500 | ~10-30 sec | After updating keywords, quick check |
| Re-classify All | ~1 min/100 meetings | Major keyword changes, complete sweep |
| Run Full Sync | 2-5 min | Manual fetch of new meetings |
| Help / Instructions | Instant | Quick reference |

### Automatic Schedule

Once triggers are set up:

**Every Hour:**
- Fetches new meetings from Fireflies
- Saves transcripts
- Re-classifies last 500 meetings

**Daily at 2 AM:**
- Re-classifies ALL meetings (complete organization)

## Folder Structure

After initial sync:
```
Fireflies Transcripts/
├── Meeting Log (sheet)
├── Classification Keywords Helper Table (sheet)
├── All Transcripts/
│   ├── Team Standup 2024-01-15.md
│   ├── Client Demo 2024-01-16.md
│   └── ...
└── Transcripts by Customer / Grouping/
    ├── Acme Corp Transcripts/
    │   ├── Acme Demo.md
    │   └── Acme Standup.md
    ├── Internal Team Transcripts/
    └── ...
```

## Configuration

### Key Settings (in script)

**Line 43: Initial Sync Mode**
```javascript
INITIAL_SYNC_MODE: true,   // First-time sync (fetches all)
INITIAL_SYNC_MODE: false,  // Production (incremental only)
```

**Line 38: Batch Size**
```javascript
BATCH_SIZE: 50,  // Meetings per API request (max 50)
```

### Trigger Timing

Change daily re-classification time (default 2 AM):

In `setupProductionTriggers()` function, line 1166:
```javascript
.atHour(2)   // 2 AM
.atHour(6)   // 6 AM
.atHour(0)   // Midnight
```

### Classification Keywords

**Best Practices:**
- Use lowercase (matching is case-insensitive)
- Include company name, domain, key people
- Add common misspellings if needed
- Test with "Re-classify Last 500" first

**Good keywords:**
```
acme, acmecorp, acmecorp.com, john@acme.com, jane@acme.com
```

**Tips:**
- Keywords match anywhere in title or attendees
- Multiple keywords = OR logic (any match works)
- Meetings can match multiple classifications

## Troubleshooting

### Problem: Menu doesn't appear

**Solution:**
1. Refresh sheet (Cmd+R / Ctrl+R)
2. If still missing: Extensions → Apps Script → Run any function once
3. Refresh sheet again

### Problem: "Fireflies API token not set"

**Solution:**
1. Project Settings → Script Properties
2. Verify `FIREFLIES_TOKEN` property exists
3. Value should start with `eyJ...`

### Problem: Script timeout during initial sync

**Cause:** Processing too many meetings in one run (normal for 1000+ meetings)

**Solution:**
1. This is expected behavior
2. Just click Run again - script resumes automatically
3. Repeat until log shows "0 new meetings"
4. Then set INITIAL_SYNC_MODE to false

### Problem: No meetings in classification folders

**Possible causes:**
1. **Keywords don't match** - Check keywords actually appear in meeting titles/attendees
2. **Classification table not found** - Verify sheet name is exactly "Classification Keywords Helper Table"
3. **Keywords column empty** - Ensure column B has comma-separated keywords

**Solution:**
Try broad test keywords like "meeting, call" to verify classification works.

### Problem: Slow performance with 1000+ meetings

**Solution (already implemented):**
- Script uses batch operations and Set-based lookup
- Duplicate checking is O(n) not O(n²)
- Should handle 4000+ meetings without issues

### Problem: Hourly trigger not running

**Solution:**
1. Check Triggers page (clock icon in left sidebar)
2. Look for failed executions
3. Common issues:
   - Token expired (refresh from Fireflies)
   - Permissions revoked (re-authorize)
   - Script modified (check for syntax errors)

## Performance

### Timing

| Operation | Small (100) | Medium (1000) | Large (4000+) |
|-----------|-------------|---------------|---------------|
| Initial sync | 5 min | 12 min (2 runs) | 30-40 min (4-5 runs) |
| Hourly sync (new meetings) | 30 sec | 30 sec | 30 sec |
| Re-classify last 500 | 10 sec | 15 sec | 20 sec |
| Re-classify all | 1 min | 10 min | 40 min |

### Quotas (Google Apps Script)

- **Execution time:** 6 minutes per run (sufficient)
- **Daily UrlFetch calls:** 20,000 (far more than needed)
- **Drive storage:** 15 GB free tier (thousands of transcripts)

## Advanced

### Custom Trigger Schedule

Edit `setupProductionTriggers()` function to change frequency:

```javascript
// Every 2 hours instead of 1
.everyHours(2)

// Every 30 minutes
.everyMinutes(30)

// Weekly instead of daily
.everyWeeks(1)
```

### Adjust Re-classification Count

In `setupProductionTriggers()`, line 1158:

```javascript
// Current: last 500 meetings every hour
ScriptApp.newTrigger('hourlyReclassifyLast500')

// Options:
// - Change function to: hourlyReclassifyLast100
// - Or: Remove this trigger entirely
// - Or: Create hourlyReclassifyLast1000
```

### Manual Functions (Script Editor)

| Function | Purpose |
|----------|---------|
| `syncFirefliesMeetings` | Fetch new meetings + re-classify all |
| `manualReclassify` | Re-classify all without fetching |
| `reclassifyRecentMeetings(500)` | Re-classify last N meetings |
| `setupProductionTriggers` | Create all automatic triggers |
| `removeAllTriggers` | Delete all triggers |

## Security

- **API token** stored in Script Properties (encrypted by Google)
- **Never in code** - no risk of accidental commit
- **Only accessible** to script owner
- **Transcripts** stored in your personal Drive
- **No third parties** except Fireflies API

## Maintenance

### Weekly
- Check Executions page for errors
- Verify hourly triggers are running

### Monthly
- Review classification keywords
- Add new customers/groups
- Check Drive storage usage

### As Needed
- Refresh Fireflies API token (when expired)
- Adjust trigger frequency if needed
- Update classification keywords

## Support

### Common Questions

**Q: Can I sync from multiple Fireflies accounts?**
A: No, one script = one API token = one account. Create separate scripts for multiple accounts.

**Q: What happens if I delete a classification row?**
A: Folder remains but no new transcripts added. Manually delete folder if desired.

**Q: Can I change meeting titles in the sheet?**
A: Yes, but doesn't affect transcript files. They're named from original title.

**Q: What if Fireflies adds a new field?**
A: Script may need updates. Check for errors in Executions page.

### Useful Links

- **Fireflies API Docs:** https://docs.fireflies.ai/
- **Google Apps Script Docs:** https://developers.google.com/apps-script
- **Fireflies Support:** https://fireflies.ai/support

### For Issues

1. **Check Executions** (clock icon) for error details
2. **Verify configuration** (token, folder names, sheet names)
3. **Test manually** before blaming triggers
4. **Check Fireflies status** (may be API issues)

## Version

**Current:** v2.0 (November 2024)

**Key features:**
- Custom menu interface
- Batch duplicate detection
- Incremental sync mode
- Multiple automatic triggers
- Performance optimizations

## License

Provided as-is for personal use with Fireflies.ai accounts.

---

**Ready to get started?** Follow the Quick Start section above!

**Already set up?** Use the 🔥 Fireflies Sync menu in your sheet!
