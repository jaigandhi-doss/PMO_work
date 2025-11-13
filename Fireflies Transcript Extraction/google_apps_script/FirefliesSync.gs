/**
 * Fireflies Transcript Sync - Google Apps Script
 *
 * Automatically syncs Fireflies meetings to Google Sheets and Drive
 * - Updates Meeting Log with meeting metadata (ID, timestamp, title, attendees)
 * - Saves full transcripts to "All Transcripts" folder
 * - Classifies and organizes transcripts by customer/group
 * - Re-classifies ALL meetings on every run (no API calls, just file copies)
 *
 * This means you can update classification keywords anytime and the next
 * sync will automatically organize all transcripts accordingly.
 *
 * Note: Summary column in Meeting Log will be empty due to Fireflies API limitations.
 * Classification uses meeting title and attendees for keyword matching.
 *
 * Setup Instructions: See SETUP.md
 */

// ============================================================================
// CONFIGURATION
// ============================================================================

const CONFIG = {
  FIREFLIES_API_URL: 'https://api.fireflies.ai/graphql',

  // Sheet names (in current spreadsheet)
  MEETING_LOG_SHEET: 'Meeting Log',

  // Folder structure (relative to script location)
  ROOT_FOLDER_NAME: 'Fireflies Transcripts',
  ALL_TRANSCRIPTS_FOLDER: 'All Transcripts',
  GROUPED_TRANSCRIPTS_FOLDER: 'Transcripts by Customer / Grouping',

  // Classification table location
  CLASSIFICATION_SHEET_NAME: 'Classification Keywords Helper Table',

  // API pagination
  BATCH_SIZE: 50,

  // Initial sync mode: Set to true to disable fromDate filtering
  // Use this when doing initial sync of large meeting history
  // Set to false once initial sync is complete for incremental updates
  INITIAL_SYNC_MODE: true,

  // Columns in Meeting Log
  COLUMNS: {
    MEETING_ID: 1,
    TIMESTAMP: 2,
    TITLE: 3,
    ATTENDEES: 4,
    SUMMARY: 5
  }
};

// ============================================================================
// MAIN ENTRY POINT
// ============================================================================

/**
 * Main sync function - call this manually or via trigger
 *
 * What it does:
 * 1. Fetches new meetings from Fireflies API (first run: all, subsequent: since last sync)
 * 2. Adds new meetings to Meeting Log sheet
 * 3. Saves full transcripts to "All Transcripts" folder
 * 4. Re-classifies ALL meetings based on current keywords (no API calls)
 *
 * The re-classification step means you can update keywords anytime and the
 * next sync will automatically organize all your transcripts accordingly.
 */
function syncFirefliesMeetings() {
  try {
    Logger.log('Starting Fireflies sync...');

    // Get the API token
    const token = getFirefliesToken();
    if (!token) {
      throw new Error('Fireflies API token not set. Please set it in Script Properties.');
    }

    // Get or create folder structure
    const folders = getFolderStructure();

    // Get the Meeting Log sheet
    const sheet = getOrCreateMeetingLogSheet();

    // Determine if we should use date filtering
    let fromDate = null;

    if (CONFIG.INITIAL_SYNC_MODE) {
      // Initial sync mode: Fetch ALL meetings, skip duplicates
      Logger.log('Initial sync mode: Fetching all meetings (will skip duplicates)');
      fromDate = null;
    } else {
      // Incremental sync mode: Only fetch new meetings since last sync
      const latestDate = getLatestMeetingDate(sheet);
      fromDate = latestDate ? formatDateForAPI(latestDate) : null;

      if (fromDate) {
        Logger.log(`Incremental sync: Fetching meetings since ${latestDate}`);
      } else {
        Logger.log('First run - fetching all meetings');
      }
    }

    // Fetch meetings from Fireflies
    const meetings = fetchAllMeetings(token, fromDate);
    Logger.log(`Fetched ${meetings.length} meetings from Fireflies`);

    if (meetings.length === 0) {
      Logger.log('No new meetings found');
      return;
    }

    // Get all existing meeting IDs ONCE (batch operation)
    const existingMeetingIds = getExistingMeetingIds(sheet);
    Logger.log(`Found ${existingMeetingIds.size} existing meetings in log`);

    // Filter out meetings we already have
    const newMeetings = meetings.filter(m => !existingMeetingIds.has(m.id));
    Logger.log(`After filtering: ${newMeetings.length} new meetings to process (skipped ${meetings.length - newMeetings.length} duplicates)`);

    if (newMeetings.length === 0) {
      Logger.log('All fetched meetings already exist in log. Initial sync complete!');
      // Still run re-classification
      Logger.log('Re-classifying all existing meetings...');
      reclassifyAllExistingMeetings();

      if (CONFIG.INITIAL_SYNC_MODE) {
        Logger.log('═══════════════════════════════════════════════════════════');
        Logger.log('✓ Initial sync appears complete (no new meetings to process)');
        Logger.log('NEXT STEP: Set INITIAL_SYNC_MODE to false in CONFIG');
        Logger.log('This enables incremental syncs for better performance');
        Logger.log('═══════════════════════════════════════════════════════════');
      }
      return;
    }

    // Process each NEW meeting
    let processedCount = 0;
    let errorCount = 0;
    const totalMeetings = newMeetings.length;

    Logger.log(`Processing ${totalMeetings} NEW meetings (fetching transcripts and classifying)...`);

    for (const meeting of newMeetings) {
      try {

        // Add to Meeting Log
        addMeetingToLog(sheet, meeting);

        // Fetch and save full transcript
        const transcript = fetchTranscript(token, meeting.id);
        saveTranscriptToAllFolder(folders.allTranscripts, transcript);

        // Classify and save to appropriate group folders
        classifyAndSaveTranscript(folders, transcript, meeting);

        processedCount++;

        // Log progress every 50 meetings
        if (processedCount % 50 === 0) {
          Logger.log(`Progress: ${processedCount}/${totalMeetings} meetings processed (${Math.round(processedCount/totalMeetings*100)}%)`);
        }

        // Avoid hitting rate limits
        if (processedCount % 10 === 0) {
          Utilities.sleep(1000); // 1 second pause every 10 meetings
        }

      } catch (error) {
        Logger.log(`⚠️ Error processing meeting ${meeting.id}: ${error.message}`);
        errorCount++;

        // Don't let one error stop the whole sync
        if (errorCount > 10) {
          Logger.log(`Too many errors (${errorCount}), stopping to prevent issues`);
          break;
        }
      }
    }

    Logger.log(`Sync complete: ${processedCount}/${totalMeetings} processed, ${errorCount} errors`);

    // Re-classify ALL existing meetings (including newly added ones)
    // This ensures classification is always up-to-date with current keywords
    Logger.log('Re-classifying all existing meetings...');
    reclassifyAllExistingMeetings();

    // Remind user to switch to incremental mode once initial sync is complete
    if (CONFIG.INITIAL_SYNC_MODE && processedCount === 0) {
      Logger.log('═══════════════════════════════════════════════════════════');
      Logger.log('✓ Initial sync appears complete (no new meetings processed)');
      Logger.log('NEXT STEP: Set INITIAL_SYNC_MODE to false in CONFIG');
      Logger.log('This enables incremental syncs for better performance');
      Logger.log('═══════════════════════════════════════════════════════════');
    }

  } catch (error) {
    Logger.log(`Fatal error in syncFirefliesMeetings: ${error.message}`);
    throw error;
  }
}

// ============================================================================
// FIREFLIES API FUNCTIONS
// ============================================================================

/**
 * Fetch all meetings with pagination
 */
function fetchAllMeetings(token, fromDate = null) {
  const allMeetings = [];
  let skip = 0;
  let hasMore = true;
  let batchNumber = 1;

  while (hasMore) {
    Logger.log(`Fetching batch ${batchNumber} (meetings ${skip + 1}-${skip + CONFIG.BATCH_SIZE})...`);
    const meetings = fetchMeetingsBatch(token, CONFIG.BATCH_SIZE, skip, fromDate);

    if (meetings.length === 0) {
      hasMore = false;
    } else {
      allMeetings.push(...meetings);
      Logger.log(`✓ Batch ${batchNumber} complete. Total fetched: ${allMeetings.length} meetings`);

      if (meetings.length < CONFIG.BATCH_SIZE) {
        hasMore = false;
      } else {
        skip += CONFIG.BATCH_SIZE;
        batchNumber++;

        // Small delay between batches to be nice to the API
        Utilities.sleep(500);
      }
    }
  }

  Logger.log(`Fetch complete: ${allMeetings.length} total meetings retrieved`);
  return allMeetings;
}

/**
 * Fetch a single batch of meetings
 */
function fetchMeetingsBatch(token, limit, skip, fromDate) {
  const query = `
    query Transcripts($limit: Int, $skip: Int, $fromDate: DateTime) {
      transcripts(limit: $limit, skip: $skip, fromDate: $fromDate) {
        id
        title
        date
        dateString
        participants
        meeting_attendees {
          email
          displayName
          name
        }
      }
    }
  `;

  const variables = { limit, skip };
  if (fromDate) {
    variables.fromDate = fromDate;
  }

  const response = callFirefliesAPI(token, query, variables);
  return response.data.transcripts || [];
}

/**
 * Fetch full transcript for a meeting
 */
function fetchTranscript(token, meetingId) {
  const query = `
    query Transcript($id: String!) {
      transcript(id: $id) {
        id
        title
        dateString
        speakers {
          id
          name
        }
        sentences {
          index
          speaker_name
          start_time
          end_time
          text
        }
      }
    }
  `;

  const variables = { id: meetingId };
  const response = callFirefliesAPI(token, query, variables);
  return response.data.transcript;
}

/**
 * Make a GraphQL request to Fireflies API with retry logic
 */
function callFirefliesAPI(token, query, variables, retryCount = 0) {
  const maxRetries = 3;
  const options = {
    method: 'post',
    contentType: 'application/json',
    headers: {
      'Authorization': `Bearer ${token}`
    },
    payload: JSON.stringify({ query, variables }),
    muteHttpExceptions: true
  };

  try {
    const response = UrlFetchApp.fetch(CONFIG.FIREFLIES_API_URL, options);
    const responseCode = response.getResponseCode();
    const responseText = response.getContentText();

    // Handle transient server errors (5xx) with retry
    if (responseCode >= 500 && responseCode < 600 && retryCount < maxRetries) {
      const waitTime = Math.pow(2, retryCount) * 1000; // Exponential backoff: 1s, 2s, 4s
      Logger.log(`Server error ${responseCode}, retrying in ${waitTime/1000}s (attempt ${retryCount + 1}/${maxRetries})...`);
      Utilities.sleep(waitTime);
      return callFirefliesAPI(token, query, variables, retryCount + 1);
    }

    if (responseCode !== 200) {
      throw new Error(`API request failed with status ${responseCode}: ${responseText}`);
    }

    const data = JSON.parse(responseText);

    if (data.errors) {
      throw new Error(`GraphQL errors: ${JSON.stringify(data.errors)}`);
    }

    return data;

  } catch (error) {
    // Handle network errors with retry
    if (retryCount < maxRetries && error.message.includes('Exception')) {
      const waitTime = Math.pow(2, retryCount) * 1000;
      Logger.log(`Network error, retrying in ${waitTime/1000}s (attempt ${retryCount + 1}/${maxRetries}): ${error.message}`);
      Utilities.sleep(waitTime);
      return callFirefliesAPI(token, query, variables, retryCount + 1);
    }
    throw error;
  }
}

// ============================================================================
// GOOGLE SHEETS FUNCTIONS
// ============================================================================

/**
 * Get or create the Meeting Log sheet
 */
function getOrCreateMeetingLogSheet() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName(CONFIG.MEETING_LOG_SHEET);

  if (!sheet) {
    sheet = ss.insertSheet(CONFIG.MEETING_LOG_SHEET);

    // Add headers
    sheet.getRange(1, 1, 1, 5).setValues([[
      'Meeting ID',
      'Timestamp',
      'Title',
      'Attendees',
      'Summary'
    ]]);

    // Format header row
    sheet.getRange(1, 1, 1, 5)
      .setFontWeight('bold')
      .setBackground('#4285f4')
      .setFontColor('#ffffff');

    // Freeze header row
    sheet.setFrozenRows(1);

    // Set column widths
    sheet.setColumnWidth(1, 250); // Meeting ID
    sheet.setColumnWidth(2, 180); // Timestamp
    sheet.setColumnWidth(3, 300); // Title
    sheet.setColumnWidth(4, 400); // Attendees
    sheet.setColumnWidth(5, 500); // Summary
  }

  return sheet;
}

/**
 * Get the most recent meeting date from the log
 * Scans all timestamps to find the maximum (newest) date
 */
function getLatestMeetingDate(sheet) {
  const lastRow = sheet.getLastRow();

  if (lastRow <= 1) {
    return null; // Only header row exists
  }

  // Get all timestamp values (skip header row)
  const timestamps = sheet.getRange(2, CONFIG.COLUMNS.TIMESTAMP, lastRow - 1, 1).getValues();

  let maxDate = null;

  for (let i = 0; i < timestamps.length; i++) {
    const dateValue = timestamps[i][0];

    if (dateValue && dateValue instanceof Date) {
      if (maxDate === null || dateValue > maxDate) {
        maxDate = dateValue;
      }
    } else if (dateValue) {
      // Try to parse if it's not already a Date object
      const parsed = new Date(dateValue);
      if (!isNaN(parsed.getTime())) {
        if (maxDate === null || parsed > maxDate) {
          maxDate = parsed;
        }
      }
    }
  }

  return maxDate;
}

/**
 * Get all existing meeting IDs from the log as a Set (for fast lookup)
 * This is much faster than calling meetingExistsInLog() repeatedly
 */
function getExistingMeetingIds(sheet) {
  const lastRow = sheet.getLastRow();

  if (lastRow <= 1) {
    return new Set(); // Empty set if no data
  }

  // Read all meeting IDs at once
  const meetingIds = sheet.getRange(2, CONFIG.COLUMNS.MEETING_ID, lastRow - 1, 1).getValues();

  // Convert to Set for O(1) lookup
  const idSet = new Set();
  for (let i = 0; i < meetingIds.length; i++) {
    if (meetingIds[i][0]) {
      idSet.add(meetingIds[i][0]);
    }
  }

  return idSet;
}

/**
 * Check if meeting already exists in log
 * NOTE: For batch operations, use getExistingMeetingIds() instead
 */
function meetingExistsInLog(sheet, meetingId) {
  const lastRow = sheet.getLastRow();

  if (lastRow <= 1) {
    return false;
  }

  const meetingIds = sheet.getRange(2, CONFIG.COLUMNS.MEETING_ID, lastRow - 1, 1).getValues();

  for (let i = 0; i < meetingIds.length; i++) {
    if (meetingIds[i][0] === meetingId) {
      return true;
    }
  }

  return false;
}

/**
 * Add a meeting to the log
 */
function addMeetingToLog(sheet, meeting) {
  // Check if meeting already exists
  if (meetingExistsInLog(sheet, meeting.id)) {
    Logger.log(`Meeting ${meeting.id} already in log, skipping`);
    return;
  }

  // Extract attendee emails
  const attendees = extractAttendeeList(meeting);

  // Get summary (or empty string if not available)
  // Note: Fireflies API doesn't provide summary in the transcripts list query
  // The Summary column will be empty - classification uses title/attendees instead
  const summary = meeting.summary || '';

  // Parse and format the date
  const timestamp = new Date(meeting.date || meeting.dateString);

  // Append the row
  sheet.appendRow([
    meeting.id,
    timestamp,
    meeting.title,
    attendees,
    summary
  ]);

  Logger.log(`Added meeting to log: ${meeting.title}`);
}

/**
 * Extract comma-separated list of attendee emails
 */
function extractAttendeeList(meeting) {
  const emails = [];

  if (meeting.meeting_attendees) {
    for (const attendee of meeting.meeting_attendees) {
      if (attendee.email) {
        emails.push(attendee.email);
      }
    }
  }

  // Fallback to participants array if available
  if (emails.length === 0 && meeting.participants) {
    emails.push(...meeting.participants);
  }

  return emails.join(', ');
}

// ============================================================================
// CLASSIFICATION FUNCTIONS
// ============================================================================

/**
 * Re-classify only the most recent N meetings
 * Faster than re-classifying all meetings
 * Useful after updating keywords or for quick organization checks
 */
function reclassifyRecentMeetings(count) {
  try {
    const folders = getFolderStructure();
    const classifications = getClassificationKeywords();

    if (classifications.length === 0) {
      Logger.log('No classifications defined, skipping re-classification');
      return;
    }

    // Get all meetings from the Meeting Log sheet
    const sheet = getOrCreateMeetingLogSheet();
    const lastRow = sheet.getLastRow();

    if (lastRow <= 1) {
      Logger.log('No meetings in log to re-classify');
      return;
    }

    // Calculate the range to process (last N rows)
    const totalMeetings = lastRow - 1; // Subtract header
    const meetingsToProcess = Math.min(count, totalMeetings);
    const startRow = lastRow - meetingsToProcess + 1;

    Logger.log(`Re-classifying last ${meetingsToProcess} meetings (rows ${startRow} to ${lastRow})...`);

    // Read only the last N meeting rows
    const data = sheet.getRange(startRow, 1, meetingsToProcess, 5).getValues();

    let classifiedCount = 0;
    let skippedCount = 0;

    for (const row of data) {
      const meetingData = {
        id: row[0],
        timestamp: row[1],
        title: row[2],
        attendees: row[3],
        summary: row[4]
      };

      // Skip if title is empty (shouldn't happen but be safe)
      if (!meetingData.title) {
        continue;
      }

      // Check each classification
      for (const classification of classifications) {
        if (matchesClassification(meetingData, classification.keywords)) {
          // Get or create the group folder
          const groupFolder = getOrCreateGroupFolder(folders.groupedTranscripts, classification.customerGroup);

          // Copy transcript file from All Transcripts to this group folder
          const copied = copyTranscriptFile(folders.allTranscripts, groupFolder, meetingData.title);

          if (copied) {
            classifiedCount++;
          } else {
            skippedCount++;
          }
        }
      }
    }

    Logger.log(`Re-classification of last ${meetingsToProcess} meetings complete: ${classifiedCount} transcripts classified/copied, ${skippedCount} already existed`);

  } catch (error) {
    Logger.log(`Error during re-classification: ${error.message}`);
    throw error;
  }
}

/**
 * Re-classify all existing meetings in the Meeting Log
 * Copies transcripts from "All Transcripts" to matching customer folders
 * Does NOT hit Fireflies API - only reads from sheet and copies files
 */
function reclassifyAllExistingMeetings() {
  try {
    const folders = getFolderStructure();
    const classifications = getClassificationKeywords();

    if (classifications.length === 0) {
      Logger.log('No classifications defined, skipping re-classification');
      return;
    }

    // Get all meetings from the Meeting Log sheet
    const sheet = getOrCreateMeetingLogSheet();
    const lastRow = sheet.getLastRow();

    if (lastRow <= 1) {
      Logger.log('No meetings in log to re-classify');
      return;
    }

    // Read all meeting data (skip header row)
    const data = sheet.getRange(2, 1, lastRow - 1, 5).getValues();
    Logger.log(`Re-classifying ${data.length} meetings...`);

    let classifiedCount = 0;
    let skippedCount = 0;

    for (const row of data) {
      const meetingData = {
        id: row[0],
        timestamp: row[1],
        title: row[2],
        attendees: row[3],
        summary: row[4]
      };

      // Skip if title is empty (shouldn't happen but be safe)
      if (!meetingData.title) {
        continue;
      }

      // Check each classification
      for (const classification of classifications) {
        if (matchesClassification(meetingData, classification.keywords)) {
          // Get or create the group folder
          const groupFolder = getOrCreateGroupFolder(folders.groupedTranscripts, classification.customerGroup);

          // Copy transcript file from All Transcripts to this group folder
          const copied = copyTranscriptFile(folders.allTranscripts, groupFolder, meetingData.title);

          if (copied) {
            classifiedCount++;
          } else {
            skippedCount++;
          }
        }
      }
    }

    Logger.log(`Re-classification complete: ${classifiedCount} transcripts classified/copied, ${skippedCount} already existed`);

  } catch (error) {
    Logger.log(`Error during re-classification: ${error.message}`);
    // Don't throw - let the main sync continue
  }
}

/**
 * Copy a transcript file from one folder to another
 * Returns true if copied, false if already exists or source not found
 */
function copyTranscriptFile(sourceFolder, targetFolder, meetingTitle) {
  const fileName = sanitizeFileName(meetingTitle) + '.md';

  // Check if file already exists in target
  const existingFiles = targetFolder.getFilesByName(fileName);
  if (existingFiles.hasNext()) {
    // Already exists, no need to copy
    return false;
  }

  // Find the source file
  const sourceFiles = sourceFolder.getFilesByName(fileName);
  if (!sourceFiles.hasNext()) {
    Logger.log(`Warning: Source transcript not found: ${fileName}`);
    return false;
  }

  // Make a copy in the target folder
  const sourceFile = sourceFiles.next();
  sourceFile.makeCopy(fileName, targetFolder);

  Logger.log(`Copied transcript to ${targetFolder.getName()}: ${fileName}`);
  return true;
}

/**
 * Get classification keywords from the helper table
 */
function getClassificationKeywords() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const rootFolder = DriveApp.getFileById(ss.getId()).getParents().next();

  // Find the Classification Keywords Helper Table
  const files = rootFolder.getFilesByName(CONFIG.CLASSIFICATION_SHEET_NAME);

  if (!files.hasNext()) {
    Logger.log('Classification Keywords Helper Table not found, skipping classification');
    return [];
  }

  const classificationSheet = SpreadsheetApp.openById(files.next().getId());
  const sheet = classificationSheet.getSheets()[0]; // First tab

  const lastRow = sheet.getLastRow();

  if (lastRow <= 1) {
    return []; // Only header or empty
  }

  // Get data starting from row 2
  const data = sheet.getRange(2, 1, lastRow - 1, 2).getValues();

  const classifications = [];

  for (const row of data) {
    const customerGroup = row[0] ? row[0].toString().trim() : '';
    const keywordsStr = row[1] ? row[1].toString().trim() : '';

    if (!customerGroup || !keywordsStr) {
      continue;
    }

    // Split keywords by comma and trim whitespace
    const keywords = keywordsStr.split(',').map(k => k.trim().toLowerCase()).filter(k => k);

    if (keywords.length > 0) {
      classifications.push({
        customerGroup,
        keywords
      });
    }
  }

  return classifications;
}

/**
 * Check if meeting matches classification keywords
 */
function matchesClassification(meeting, keywords) {
  // Combine all searchable text
  // Note: Summary is typically empty (Fireflies API limitation)
  // Classification primarily uses title and attendees
  const searchText = [
    meeting.title || '',
    meeting.attendees || '',
    meeting.summary || ''
  ].join(' ').toLowerCase();

  // Check if any keyword matches
  for (const keyword of keywords) {
    if (searchText.includes(keyword)) {
      return true;
    }
  }

  return false;
}

/**
 * Classify meeting and save transcripts to appropriate folders
 */
function classifyAndSaveTranscript(folders, transcript, meeting) {
  const classifications = getClassificationKeywords();

  if (classifications.length === 0) {
    return; // No classifications defined
  }

  // Build meeting object for classification
  const meetingData = {
    title: transcript.title,
    attendees: extractAttendeeList(meeting),
    summary: meeting.summary || ''
  };

  // Check each classification
  for (const classification of classifications) {
    if (matchesClassification(meetingData, classification.keywords)) {
      Logger.log(`Meeting matches classification: ${classification.customerGroup}`);

      // Get or create the group folder
      const groupFolder = getOrCreateGroupFolder(folders.groupedTranscripts, classification.customerGroup);

      // Save transcript to this group folder
      saveTranscriptToFolder(groupFolder, transcript);
    }
  }
}

// ============================================================================
// GOOGLE DRIVE FUNCTIONS
// ============================================================================

/**
 * Get or create the folder structure
 */
function getFolderStructure() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const currentFile = DriveApp.getFileById(ss.getId());

  // Get the parent folder (should be "Fireflies Transcripts")
  const parentFolders = currentFile.getParents();

  if (!parentFolders.hasNext()) {
    throw new Error('Meeting Log spreadsheet must be inside the "Fireflies Transcripts" folder');
  }

  const rootFolder = parentFolders.next();

  // Create or get subfolders
  const allTranscripts = getOrCreateFolder(rootFolder, CONFIG.ALL_TRANSCRIPTS_FOLDER);
  const groupedTranscripts = getOrCreateFolder(rootFolder, CONFIG.GROUPED_TRANSCRIPTS_FOLDER);

  return {
    root: rootFolder,
    allTranscripts,
    groupedTranscripts
  };
}

/**
 * Get or create a folder
 */
function getOrCreateFolder(parentFolder, folderName) {
  const folders = parentFolder.getFoldersByName(folderName);

  if (folders.hasNext()) {
    return folders.next();
  }

  return parentFolder.createFolder(folderName);
}

/**
 * Get or create a customer/group folder
 */
function getOrCreateGroupFolder(parentFolder, groupName) {
  const folderName = `${groupName} Transcripts`;
  return getOrCreateFolder(parentFolder, folderName);
}

/**
 * Save transcript to "All Transcripts" folder
 */
function saveTranscriptToAllFolder(folder, transcript) {
  saveTranscriptToFolder(folder, transcript);
}

/**
 * Save transcript markdown to a folder
 */
function saveTranscriptToFolder(folder, transcript) {
  const fileName = sanitizeFileName(transcript.title) + '.md';

  // Check if file already exists
  const existingFiles = folder.getFilesByName(fileName);
  if (existingFiles.hasNext()) {
    Logger.log(`Transcript already exists: ${fileName}`);
    return;
  }

  const content = formatTranscriptMarkdown(transcript);

  folder.createFile(fileName, content, MimeType.PLAIN_TEXT);
  Logger.log(`Saved transcript: ${fileName}`);
}

/**
 * Format transcript as markdown
 */
function formatTranscriptMarkdown(transcript) {
  let md = `# ${transcript.title}\n\n`;
  md += `_Date: ${transcript.dateString}_\n\n`;

  // Add summary if available
  if (transcript.summary) {
    md += `## Summary\n\n${transcript.summary}\n\n`;
  }

  // Add speakers
  if (transcript.speakers && transcript.speakers.length > 0) {
    md += `## Speakers\n\n`;
    for (const speaker of transcript.speakers) {
      md += `- ${speaker.name} (id: ${speaker.id})\n`;
    }
    md += `\n`;
  }

  // Add transcript
  if (transcript.sentences && transcript.sentences.length > 0) {
    md += `## Transcript\n\n`;
    for (const sentence of transcript.sentences) {
      const speaker = sentence.speaker_name || 'Unknown';
      const time = sentence.start_time != null ? `[${sentence.start_time.toFixed(1)}s]` : '';
      const text = sentence.text || '';

      md += `${time} **${speaker}**: ${text}\n`;
    }
  }

  return md;
}

/**
 * Sanitize filename for Drive
 */
function sanitizeFileName(filename) {
  return filename.replace(/[\/\\?%*:|"<>]/g, '_');
}

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

/**
 * Format date for Fireflies API (ISO 8601)
 */
function formatDateForAPI(date) {
  return Utilities.formatDate(date, 'UTC', "yyyy-MM-dd'T'HH:mm:ss.SSS'Z'");
}

/**
 * Get Fireflies API token from Script Properties
 */
function getFirefliesToken() {
  return PropertiesService.getScriptProperties().getProperty('FIREFLIES_TOKEN');
}

/**
 * Set Fireflies API token (call this once during setup)
 */
function setFirefliesToken(token) {
  PropertiesService.getScriptProperties().setProperty('FIREFLIES_TOKEN', token);
  Logger.log('Fireflies token saved');
}

// ============================================================================
// CUSTOM MENU (appears in Google Sheets UI)
// ============================================================================

/**
 * Creates custom menu when spreadsheet opens
 * This adds a "Fireflies Sync" menu to the sheet
 */
function onOpen() {
  const ui = SpreadsheetApp.getUi();
  ui.createMenu('🔥 Fireflies Sync')
    .addItem('Re-classify Last 500 Meetings', 'reclassifyLast500')
    .addItem('Re-classify All Meetings', 'reclassifyAllMeetingsUI')
    .addSeparator()
    .addItem('Run Full Sync', 'syncFirefliesMeetings')
    .addSeparator()
    .addItem('Help / Instructions', 'showHelp')
    .addToUi();
}

/**
 * Re-classify only the last 500 meetings (faster)
 * Called from custom menu
 */
function reclassifyLast500() {
  const ui = SpreadsheetApp.getUi();

  try {
    const response = ui.alert(
      '🔄 Re-classify Last 500 Meetings',
      'This will re-organize the most recent 500 meetings based on your current classification keywords.\n\n' +
      'Time: ~10-30 seconds\n\n' +
      'Click OK to continue, or Cancel to abort.',
      ui.ButtonSet.OK_CANCEL
    );

    // Check if user clicked Cancel
    if (response === ui.Button.CANCEL) {
      return;
    }

    Logger.log('Starting re-classification of last 500 meetings...');
    reclassifyRecentMeetings(500);

    ui.alert(
      '✅ Complete!',
      'Successfully re-classified the last 500 meetings.\n\n' +
      'Check your classification folders in Google Drive.',
      ui.ButtonSet.OK
    );

  } catch (error) {
    Logger.log(`Error in reclassifyLast500: ${error.message}`);
    ui.alert(
      '❌ Error',
      `Re-classification failed: ${error.message}\n\n` +
      'Check the execution log for details:\n' +
      'Extensions → Apps Script → Executions',
      ui.ButtonSet.OK
    );
  }
}

/**
 * Re-classify all meetings (slower but complete)
 * Called from custom menu
 */
function reclassifyAllMeetingsUI() {
  const ui = SpreadsheetApp.getUi();

  try {
    const sheet = getOrCreateMeetingLogSheet();
    const lastRow = sheet.getLastRow();
    const meetingCount = lastRow - 1; // Subtract header

    const response = ui.alert(
      '🔄 Re-classify All Meetings',
      `This will re-organize all ${meetingCount} meetings based on your current classification keywords.\n\n` +
      `Time: ~${Math.ceil(meetingCount / 100)} minute(s)\n\n` +
      'Click OK to continue, or Cancel to abort.',
      ui.ButtonSet.OK_CANCEL
    );

    if (response === ui.Button.CANCEL) {
      return;
    }

    Logger.log('Starting re-classification of all meetings...');
    reclassifyAllExistingMeetings();

    ui.alert(
      '✅ Complete!',
      `Successfully re-classified all ${meetingCount} meetings.\n\n` +
      'Check your classification folders in Google Drive.',
      ui.ButtonSet.OK
    );

  } catch (error) {
    Logger.log(`Error in reclassifyAllMeetingsUI: ${error.message}`);
    ui.alert(
      '❌ Error',
      `Re-classification failed: ${error.message}\n\n` +
      'Check the execution log for details:\n' +
      'Extensions → Apps Script → Executions',
      ui.ButtonSet.OK
    );
  }
}

/**
 * Show help dialog
 */
function showHelp() {
  const ui = SpreadsheetApp.getUi();

  const helpText =
    '📖 Fireflies Sync Help\n\n' +

    'MENU OPTIONS:\n\n' +

    '• Re-classify Last 500 Meetings\n' +
    '  Quick re-organization of recent meetings.\n' +
    '  Use after updating classification keywords.\n\n' +

    '• Re-classify All Meetings\n' +
    '  Complete re-organization of all meetings.\n' +
    '  Takes longer but ensures everything is current.\n\n' +

    '• Run Full Sync\n' +
    '  Fetches new meetings from Fireflies and\n' +
    '  re-classifies everything. Same as running\n' +
    '  syncFirefliesMeetings from script editor.\n\n' +

    'CLASSIFICATION:\n' +
    'Update keywords in "Classification Keywords\n' +
    'Helper Table" sheet, then use re-classify options.\n\n' +

    'DOCUMENTATION:\n' +
    'See README.md and SETUP.md in the script editor\n' +
    'for complete documentation.';

  ui.alert(
    '📖 Fireflies Sync Help',
    helpText,
    ui.ButtonSet.OK
  );
}

// ============================================================================
// SETUP FUNCTIONS
// ============================================================================

/**
 * Manually trigger re-classification without fetching new meetings
 * Useful after updating classification keywords
 * NOTE: For UI menu version, use reclassifyAllMeetingsUI() instead
 */
function manualReclassify() {
  try {
    Logger.log('Starting manual re-classification...');
    reclassifyAllExistingMeetings();
    Logger.log('Manual re-classification complete');
  } catch (error) {
    Logger.log(`Error in manual re-classification: ${error.message}`);
    throw error;
  }
}

/**
 * Set up all production triggers
 * - Hourly: Sync new meetings + re-classify last 500
 * - Daily: Re-classify all meetings (complete organization)
 */
function setupProductionTriggers() {
  // Remove all existing triggers first
  const triggers = ScriptApp.getProjectTriggers();
  for (const trigger of triggers) {
    ScriptApp.deleteTrigger(trigger);
  }

  // Create hourly sync trigger (fetches new meetings)
  ScriptApp.newTrigger('syncFirefliesMeetings')
    .timeBased()
    .everyHours(1)
    .create();

  // Create hourly re-classification trigger (last 500 meetings)
  ScriptApp.newTrigger('hourlyReclassifyLast500')
    .timeBased()
    .everyHours(1)
    .create();

  // Create daily re-classification trigger (all meetings, runs at 2 AM)
  ScriptApp.newTrigger('dailyReclassifyAll')
    .timeBased()
    .atHour(2)
    .everyDays(1)
    .create();

  Logger.log('✅ Production triggers created:');
  Logger.log('  - Hourly sync: syncFirefliesMeetings (fetches new meetings)');
  Logger.log('  - Hourly re-classify: hourlyReclassifyLast500 (last 500 meetings)');
  Logger.log('  - Daily re-classify: dailyReclassifyAll (all meetings, runs at 2 AM)');
}

/**
 * Create hourly trigger for automatic syncing (legacy function)
 * Use setupProductionTriggers() instead for complete setup
 */
function setupHourlyTrigger() {
  // Delete existing triggers first
  const triggers = ScriptApp.getProjectTriggers();
  for (const trigger of triggers) {
    if (trigger.getHandlerFunction() === 'syncFirefliesMeetings') {
      ScriptApp.deleteTrigger(trigger);
    }
  }

  // Create new hourly trigger
  ScriptApp.newTrigger('syncFirefliesMeetings')
    .timeBased()
    .everyHours(1)
    .create();

  Logger.log('Hourly trigger created');
}

/**
 * Hourly re-classification function (called by trigger)
 * Re-classifies last 500 meetings every hour
 */
function hourlyReclassifyLast500() {
  try {
    Logger.log('Starting hourly re-classification of last 500 meetings...');
    reclassifyRecentMeetings(500);
    Logger.log('Hourly re-classification complete');
  } catch (error) {
    Logger.log(`Error in hourly re-classification: ${error.message}`);
    // Don't throw - let the trigger continue
  }
}

/**
 * Daily re-classification function (called by trigger)
 * Re-classifies ALL meetings once per day for complete organization
 */
function dailyReclassifyAll() {
  try {
    Logger.log('Starting daily re-classification of ALL meetings...');
    reclassifyAllExistingMeetings();
    Logger.log('Daily re-classification of all meetings complete');
  } catch (error) {
    Logger.log(`Error in daily re-classification: ${error.message}`);
    // Don't throw - let the trigger continue
  }
}

/**
 * DEPRECATED: Use hourlyReclassifyLast500 or dailyReclassifyAll instead
 */
function dailyReclassifyLast500() {
  try {
    Logger.log('Starting daily re-classification of last 500 meetings...');
    reclassifyRecentMeetings(500);
    Logger.log('Daily re-classification complete');
  } catch (error) {
    Logger.log(`Error in daily re-classification: ${error.message}`);
    // Don't throw - let the trigger continue
  }
}

/**
 * Remove all triggers
 */
function removeAllTriggers() {
  const triggers = ScriptApp.getProjectTriggers();
  for (const trigger of triggers) {
    ScriptApp.deleteTrigger(trigger);
  }

  Logger.log('All triggers removed');
}
