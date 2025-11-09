#!/usr/bin/env python3
import os
import sys
import csv
import requests
import pathlib

API_URL = "https://api.fireflies.ai/graphql"
TOKEN_ENV = "FIREFLIES_TOKEN"

def get_transcript(meeting_id, token):
    query = """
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
    """
    variables = { "id": meeting_id }
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    resp = requests.post(API_URL, json={"query": query, "variables": variables}, headers=headers)
    resp.raise_for_status()
    data = resp.json()
    if "errors" in data:
        raise RuntimeError(f"Error fetching transcript {meeting_id}: {data['errors']}")
    return data["data"]["transcript"]

def write_markdown(transcript, out_path):
    # transcript is the JSON result of get_transcript
    title = transcript.get("title") or transcript.get("id")
    filename = f"{title.replace('/', '_')}.md"
    filepath = out_path / filename
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f"# {title}\n\n")
        f.write(f"_Date: {transcript.get('dateString')}_\n\n")
        # write speaker list
        speakers = transcript.get("speakers", [])
        if speakers:
            f.write("## Speakers\n")
            for s in speakers:
                f.write(f"- {s.get('name')} (id: {s.get('id')})\n")
            f.write("\n")
        # write the sentences
        f.write("## Transcript\n\n")
        for sent in transcript.get("sentences", []):
            sp = sent.get("speaker_name") or "Unknown"
            st = sent.get("start_time")
            et = sent.get("end_time")
            text = sent.get("text") or ""
            # convert start_time (which may be in seconds float) to mm:ss if you like
            ts = ""
            if st is not None:
                ts = f"[{st:.1f}s]"
            f.write(f"{ts} **{sp}**: {text}\n")
    print(f"Wrote: {filepath}")

def process_ids(ids, token, out_dir):
    out_path = pathlib.Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    for mid in ids:
        try:
            print(f"Fetching transcript for meeting id: {mid}")
            tr = get_transcript(mid, token)
            write_markdown(tr, out_path)
        except Exception as e:
            print(f"Error for {mid}: {e}", file=sys.stderr)

def main():
    token = os.getenv(TOKEN_ENV)
    if not token:
        print(f"Error: environment variable {TOKEN_ENV} not set.", file=sys.stderr)
        sys.exit(1)

    args = sys.argv[1:]
    if not args:
        print("Usage:\n  script.py <meeting_id>\n  script.py --csv meetings.csv", file=sys.stderr)
        sys.exit(1)

    if args[0] == "--csv":
        if len(args) < 2:
            print("Usage: script.py --csv <file.csv>", file=sys.stderr)
            sys.exit(1)
        csvfile = args[1]
        if not os.path.isfile(csvfile):
            print(f"CSV file not found: {csvfile}", file=sys.stderr)
            sys.exit(1)

        # Generate output directory name from CSV filename
        csv_basename = pathlib.Path(csvfile).stem  # Get filename without extension
        out_dir = f"{csv_basename}_transcripts"

        ids = []
        with open(csvfile, newline='', encoding="utf-8") as f:
            reader = csv.reader(f)
            for row in reader:
                if row and row[0].strip():
                    ids.append(row[0].strip())
        process_ids(ids, token, out_dir=out_dir)
    else:
        meeting_id = args[0]
        process_ids([meeting_id], token, out_dir="transcripts_md")

if __name__ == "__main__":
    main()