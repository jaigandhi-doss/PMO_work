#!/usr/bin/env python3
import os
import sys
import csv
import requests
from datetime import datetime
from dateutil import parser as dateparser

API_URL = "https://api.fireflies.ai/graphql"
TOKEN_ENV = "FIREFLIES_TOKEN"

def fetch_transcripts(token, limit=50, skip=0, from_date=None):
    """Fetch transcripts with pagination and optional date filtering."""
    query = """
    query Transcripts($limit: Int, $skip: Int, $fromDate: String) {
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
    """
    variables = {"limit": limit, "skip": skip}
    if from_date:
        variables["fromDate"] = from_date

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    resp = requests.post(API_URL, json={"query": query, "variables": variables}, headers=headers)
    resp.raise_for_status()
    data = resp.json()

    if "errors" in data:
        raise RuntimeError(f"Error fetching transcripts: {data['errors']}")

    return data["data"]["transcripts"]

def get_latest_date_from_csv(csv_file):
    """Read the CSV and find the most recent meeting date."""
    if not os.path.exists(csv_file):
        return None

    latest_date = None
    try:
        with open(csv_file, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                date_str = row.get('Date', '').strip()
                if not date_str:
                    continue

                try:
                    # Parse the date string flexibly
                    parsed_date = dateparser.parse(date_str)
                    if parsed_date:
                        if latest_date is None or parsed_date > latest_date:
                            latest_date = parsed_date
                except Exception as e:
                    print(f"Warning: Could not parse date '{date_str}': {e}", file=sys.stderr)
                    continue
    except Exception as e:
        print(f"Error reading CSV file: {e}", file=sys.stderr)
        return None

    return latest_date

def fetch_all_transcripts(token, max_meetings=None, from_date=None):
    """Fetch all transcripts using pagination."""
    all_transcripts = []
    skip = 0
    limit = 50  # Max allowed by API

    if from_date:
        print(f"Fetching transcripts since {from_date}...", file=sys.stderr)
    else:
        print("Fetching transcripts...", file=sys.stderr)

    while True:
        transcripts = fetch_transcripts(token, limit=limit, skip=skip, from_date=from_date)

        if not transcripts:
            break

        all_transcripts.extend(transcripts)
        print(f"Fetched {len(all_transcripts)} transcripts so far...", file=sys.stderr)

        if max_meetings and len(all_transcripts) >= max_meetings:
            all_transcripts = all_transcripts[:max_meetings]
            break

        if len(transcripts) < limit:
            # No more results
            break

        skip += limit

    print(f"Total transcripts fetched: {len(all_transcripts)}", file=sys.stderr)
    return all_transcripts

def get_existing_meeting_ids(csv_file):
    """Get set of existing meeting IDs from CSV to avoid duplicates."""
    existing_ids = set()
    if not os.path.exists(csv_file):
        return existing_ids

    try:
        with open(csv_file, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                meeting_id = row.get('Meeting ID', '').strip()
                if meeting_id:
                    existing_ids.add(meeting_id)
    except Exception as e:
        print(f"Warning: Could not read existing IDs: {e}", file=sys.stderr)

    return existing_ids

def export_to_csv(transcripts, output_file, append=False):
    """Export transcripts to CSV."""
    mode = 'a' if append else 'w'
    write_header = not append or not os.path.exists(output_file)

    # Filter out duplicates if appending
    if append:
        existing_ids = get_existing_meeting_ids(output_file)
        transcripts = [t for t in transcripts if t.get('id', '') not in existing_ids]
        if not transcripts:
            print("No new meetings to add.", file=sys.stderr)
            return

    with open(output_file, mode, newline='', encoding='utf-8') as f:
        writer = csv.writer(f)

        # Write header only if needed
        if write_header:
            writer.writerow(['Meeting ID', 'Title', 'Date', 'Attendee Emails'])

        # Write data
        for t in transcripts:
            meeting_id = t.get('id', '')
            title = t.get('title', '')
            date = t.get('dateString') or t.get('date', '')

            # Get all attendee emails
            attendee_emails = []

            # Method 1: From meeting_attendees
            if t.get('meeting_attendees'):
                for attendee in t['meeting_attendees']:
                    email = attendee.get('email')
                    if email:
                        attendee_emails.append(email)

            # Method 2: From participants (fallback)
            if not attendee_emails and t.get('participants'):
                attendee_emails = t['participants']

            # Join emails with semicolon
            emails_str = '; '.join(attendee_emails) if attendee_emails else ''

            writer.writerow([meeting_id, title, date, emails_str])

    if append:
        print(f"Appended {len(transcripts)} new meetings to: {output_file}", file=sys.stderr)
    else:
        print(f"Exported to: {output_file}", file=sys.stderr)

def export_ids_only(transcripts, output_file, append=False):
    """Export only meeting IDs (one per line) for use with the extractor script."""
    mode = 'a' if append else 'w'

    # Filter out duplicates if appending
    if append and os.path.exists(output_file):
        existing_ids = set()
        with open(output_file, 'r', newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                if row and row[0].strip():
                    existing_ids.add(row[0].strip())

        transcripts = [t for t in transcripts if t.get('id', '') not in existing_ids]
        if not transcripts:
            print("No new meetings to add.", file=sys.stderr)
            return

    with open(output_file, mode, newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        for t in transcripts:
            writer.writerow([t.get('id', '')])

    if append:
        print(f"Appended {len(transcripts)} new meeting IDs to: {output_file}", file=sys.stderr)
    else:
        print(f"Exported meeting IDs to: {output_file}", file=sys.stderr)

def main():
    token = os.getenv(TOKEN_ENV)
    if not token:
        print(f"Error: environment variable {TOKEN_ENV} not set.", file=sys.stderr)
        sys.exit(1)

    # Parse arguments
    args = sys.argv[1:]
    max_meetings = None
    output_file = "meetings.csv"
    ids_only = False
    latest = False

    i = 0
    while i < len(args):
        if args[i] == "--limit" and i + 1 < len(args):
            max_meetings = int(args[i + 1])
            i += 2
        elif args[i] == "--output" and i + 1 < len(args):
            output_file = args[i + 1]
            i += 2
        elif args[i] == "--ids-only":
            ids_only = True
            if output_file == "meetings.csv":  # Only change default
                output_file = "meeting_ids.csv"
            i += 1
        elif args[i] == "--latest":
            latest = True
            i += 1
        else:
            print(f"Unknown argument: {args[i]}", file=sys.stderr)
            print("Usage: python list_fireflies_meetings.py [--limit N] [--output file.csv] [--ids-only] [--latest]", file=sys.stderr)
            print("  --limit N       Fetch only N most recent meetings", file=sys.stderr)
            print("  --output FILE   Output file name (default: meetings.csv)", file=sys.stderr)
            print("  --ids-only      Export only meeting IDs for use with extractor script", file=sys.stderr)
            print("  --latest        Fetch only meetings newer than the latest in existing CSV", file=sys.stderr)
            sys.exit(1)

    # Handle --latest flag
    from_date = None
    append = False
    if latest:
        latest_date = get_latest_date_from_csv(output_file)
        if latest_date:
            # Convert to ISO 8601 format
            from_date = latest_date.strftime("%Y-%m-%dT%H:%M:%S.000Z")
            append = True
            print(f"Latest meeting in CSV: {latest_date}", file=sys.stderr)
        else:
            print("No existing CSV found or no valid dates. Fetching all meetings.", file=sys.stderr)

    # Fetch transcripts
    transcripts = fetch_all_transcripts(token, max_meetings, from_date)

    if not transcripts:
        print("No transcripts found.", file=sys.stderr)
        sys.exit(0)

    # Export to CSV
    if ids_only:
        export_ids_only(transcripts, output_file, append=append)
    else:
        export_to_csv(transcripts, output_file, append=append)

    print(f"\nSuccess! You can now use '{output_file}' with the transcript extractor:", file=sys.stderr)
    if ids_only:
        print(f"  python fireflies_meeting_extractor.py --csv {output_file}", file=sys.stderr)

if __name__ == "__main__":
    main()
