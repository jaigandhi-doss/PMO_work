#!/usr/bin/env python3
"""
Validate People CSV data for Kahawa 1893 migration
"""

import csv
import re
import json
from datetime import datetime
from collections import defaultdict
from pathlib import Path

# Email validation regex
EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')

# Phone validation - various formats acceptable
PHONE_REGEX = re.compile(r'^[\d\s\-\(\)\+x\.]+$|^N/A$|^No phone calls - email only$')

def validate_email(email):
    """Validate email format"""
    if not email or email.strip() == '':
        return False, "Empty email"

    email = email.strip()
    if EMAIL_REGEX.match(email):
        return True, "Valid"
    else:
        return False, "Invalid format"

def validate_phone(phone):
    """Validate phone number format"""
    if not phone or phone.strip() == '':
        return False, "Empty phone"

    phone = phone.strip()
    if PHONE_REGEX.match(phone):
        return True, "Valid"
    else:
        return False, "Invalid format"

def load_locations(locations_csv_path):
    """Load valid location names from the locations CSV"""
    locations = set()

    with open(locations_csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get('Name'):
                locations.add(row['Name'].strip())

    return locations

def validate_people_csv(people_csv_path, locations_csv_path):
    """Main validation function"""

    print("=" * 80)
    print("KAHAWA 1893 - PEOPLE CSV VALIDATION")
    print("=" * 80)
    print()

    # Load valid locations
    print("Loading valid locations from completed locations subproject...")
    valid_locations = load_locations(locations_csv_path)
    print(f"✓ Loaded {len(valid_locations)} valid locations")
    print()

    # Read people CSV
    people = []
    with open(people_csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            people.append(row)

    total_records = len(people)
    print(f"Total people/contact records: {total_records}")
    print()

    # Validation tracking
    email_issues = []
    phone_issues = []
    location_issues = []
    missing_field_issues = []
    duplicates = defaultdict(list)

    # Check for duplicates by email
    email_map = defaultdict(list)
    for idx, person in enumerate(people):
        email = person.get('Email', '').strip()
        if email:
            email_map[email].append(idx + 2)  # +2 for header and 1-based indexing

    # Process each person
    for idx, person in enumerate(people):
        row_num = idx + 2  # +2 for header and 1-based indexing

        # Validate email
        email = person.get('Email', '').strip()
        email_valid, email_msg = validate_email(email)
        if not email_valid:
            email_issues.append({
                'row': row_num,
                'name': person.get('Name', 'Unknown'),
                'email': email,
                'issue': email_msg
            })

        # Validate phone
        phone = person.get('Phone Number', '').strip()
        phone_valid, phone_msg = validate_phone(phone)
        if not phone_valid:
            phone_issues.append({
                'row': row_num,
                'name': person.get('Name', 'Unknown'),
                'phone': phone,
                'issue': phone_msg
            })

        # Validate location lookups
        linked_locations = person.get('Linked Locations', '').strip()
        if linked_locations and linked_locations != 'None' and linked_locations != '':
            # Split by comma for multiple locations
            locations_list = [loc.strip() for loc in linked_locations.split(',')]
            invalid_locs = []
            for loc in locations_list:
                if loc and loc != 'None' and loc not in valid_locations:
                    invalid_locs.append(loc)

            if invalid_locs:
                location_issues.append({
                    'row': row_num,
                    'name': person.get('Name', 'Unknown'),
                    'invalid_locations': invalid_locs,
                    'all_linked': linked_locations
                })

        # Check for missing required fields
        missing_fields = []
        required_fields = ['Name', 'Title', 'Contact Type', 'Email', 'Phone Number', 'Address']
        for field in required_fields:
            value = person.get(field, '').strip()
            if not value or value == '':
                missing_fields.append(field)

        if missing_fields:
            missing_field_issues.append({
                'row': row_num,
                'name': person.get('Name', 'Unknown'),
                'missing_fields': missing_fields
            })

    # Find duplicates
    for email, rows in email_map.items():
        if len(rows) > 1:
            duplicates[email] = rows

    # Report results
    print("=" * 80)
    print("VALIDATION RESULTS")
    print("=" * 80)
    print()

    # Email validation results
    print(f"1. EMAIL VALIDATION:")
    print(f"   Total records: {total_records}")
    print(f"   Valid emails: {total_records - len(email_issues)}")
    print(f"   Invalid emails: {len(email_issues)}")
    if email_issues:
        print(f"   ⚠ Issues found:")
        for issue in email_issues[:10]:  # Show first 10
            print(f"      - Row {issue['row']}: {issue['name']} - {issue['email']} ({issue['issue']})")
        if len(email_issues) > 10:
            print(f"      ... and {len(email_issues) - 10} more")
    else:
        print(f"   ✓ All emails valid")
    print()

    # Phone validation results
    print(f"2. PHONE NUMBER VALIDATION:")
    print(f"   Total records: {total_records}")
    print(f"   Valid phones: {total_records - len(phone_issues)}")
    print(f"   Invalid phones: {len(phone_issues)}")
    if phone_issues:
        print(f"   ⚠ Issues found:")
        for issue in phone_issues[:10]:  # Show first 10
            print(f"      - Row {issue['row']}: {issue['name']} - '{issue['phone']}' ({issue['issue']})")
        if len(phone_issues) > 10:
            print(f"      ... and {len(phone_issues) - 10} more")
    else:
        print(f"   ✓ All phone numbers valid")
    print()

    # Location lookup validation
    print(f"3. LOCATION LOOKUP VALIDATION:")
    print(f"   Total records: {total_records}")
    print(f"   Records with location issues: {len(location_issues)}")
    if location_issues:
        print(f"   ⚠ Issues found:")
        for issue in location_issues[:10]:  # Show first 10
            print(f"      - Row {issue['row']}: {issue['name']}")
            print(f"        Invalid locations: {', '.join(issue['invalid_locations'])}")
        if len(location_issues) > 10:
            print(f"      ... and {len(location_issues) - 10} more")
    else:
        print(f"   ✓ All location lookups valid")
    print()

    # Missing fields validation
    print(f"4. REQUIRED FIELDS VALIDATION:")
    print(f"   Total records: {total_records}")
    print(f"   Records with missing fields: {len(missing_field_issues)}")
    if missing_field_issues:
        print(f"   ⚠ Issues found:")
        for issue in missing_field_issues[:10]:  # Show first 10
            print(f"      - Row {issue['row']}: {issue['name']}")
            print(f"        Missing: {', '.join(issue['missing_fields'])}")
        if len(missing_field_issues) > 10:
            print(f"      ... and {len(missing_field_issues) - 10} more")
    else:
        print(f"   ✓ All required fields populated")
    print()

    # Duplicate detection
    print(f"5. DUPLICATE DETECTION:")
    print(f"   Total records: {total_records}")
    print(f"   Duplicate emails: {len(duplicates)}")
    if duplicates:
        print(f"   ⚠ Issues found:")
        for email, rows in list(duplicates.items())[:10]:  # Show first 10
            print(f"      - {email}: Found in rows {rows}")
        if len(duplicates) > 10:
            print(f"      ... and {len(duplicates) - 10} more")
    else:
        print(f"   ✓ No duplicate contacts found")
    print()

    # Overall assessment
    print("=" * 80)
    print("OVERALL ASSESSMENT")
    print("=" * 80)
    print()

    total_issues = len(email_issues) + len(phone_issues) + len(location_issues) + len(missing_field_issues) + len(duplicates)

    if total_issues == 0:
        print("✓ VALIDATION PASSED: No issues found")
        status = "complete"
        severity = "NONE"
    else:
        # Determine severity
        critical_issues = len(email_issues) + len(missing_field_issues)
        if critical_issues > total_records * 0.1:  # More than 10%
            severity = "HIGH"
            status = "blocked"
        elif total_issues > total_records * 0.05:  # More than 5%
            severity = "MEDIUM"
            status = "complete"  # Can proceed with warnings
        else:
            severity = "LOW"
            status = "complete"

        print(f"⚠ VALIDATION COMPLETED WITH ISSUES")
        print(f"   Severity: {severity}")
        print(f"   Total issues: {total_issues}")
        print(f"   Recommended status: {status.upper()}")

    print()

    # Return validation results
    return {
        'status': status,
        'severity': severity,
        'total_records': total_records,
        'total_issues': total_issues,
        'email_issues': len(email_issues),
        'phone_issues': len(phone_issues),
        'location_issues': len(location_issues),
        'missing_field_issues': len(missing_field_issues),
        'duplicate_issues': len(duplicates),
        'email_issues_detail': email_issues,
        'phone_issues_detail': phone_issues,
        'location_issues_detail': location_issues,
        'missing_field_issues_detail': missing_field_issues,
        'duplicate_issues_detail': dict(duplicates)
    }

def update_state_json(state_json_path, validation_results):
    """Update the state.json file with validation results"""

    with open(state_json_path, 'r') as f:
        state = json.load(f)

    # Update status
    state['status'] = validation_results['status']
    state['updated_at'] = datetime.utcnow().isoformat() + 'Z'

    # Add validation notes
    timestamp = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')
    notes = [
        f"VALIDATION COMPLETED: {timestamp}",
        f"✓ {validation_results['total_records']} people/contact records processed"
    ]

    # Add validation results
    if validation_results['email_issues'] == 0:
        notes.append(f"✓ All emails valid and properly formatted")
    else:
        notes.append(f"⚠ {validation_results['email_issues']} email validation issues")

    if validation_results['phone_issues'] == 0:
        notes.append(f"✓ All phone numbers valid and properly formatted")
    else:
        notes.append(f"⚠ {validation_results['phone_issues']} phone number validation issues")

    if validation_results['location_issues'] == 0:
        notes.append(f"✓ All location lookups reference valid locations")
    else:
        notes.append(f"⚠ {validation_results['location_issues']} location lookup issues")

    if validation_results['missing_field_issues'] == 0:
        notes.append(f"✓ All required fields populated")
    else:
        notes.append(f"⚠ {validation_results['missing_field_issues']} records with missing required fields")

    if validation_results['duplicate_issues'] == 0:
        notes.append(f"✓ No duplicate contacts found")
    else:
        notes.append(f"⚠ {validation_results['duplicate_issues']} duplicate email addresses")

    # Add severity assessment
    if validation_results['total_issues'] > 0:
        notes.append(f"⚠ DATA QUALITY: {validation_results['total_issues']} total issues ({validation_results['severity']} severity)")

        # Add specific issue details
        if validation_results['email_issues'] > 0:
            notes.append(f"  - Email issues: Invalid or malformed email addresses")
        if validation_results['phone_issues'] > 0:
            notes.append(f"  - Phone issues: Invalid or malformed phone numbers")
        if validation_results['location_issues'] > 0:
            notes.append(f"  - Location issues: References to non-existent locations")
        if validation_results['missing_field_issues'] > 0:
            notes.append(f"  - Missing fields: Required contact information not provided")
        if validation_results['duplicate_issues'] > 0:
            notes.append(f"  - Duplicates: Same email used for multiple contacts")

    # Add status message
    if validation_results['status'] == 'complete':
        notes.append("✓ READY FOR MIGRATION: Data is suitable for migration with noted issues")
    else:
        notes.append("⚠ BLOCKED: Critical issues must be resolved before migration")

    # Add recommendation
    if validation_results['total_issues'] > 0:
        notes.append("RECOMMENDATION: Review and fix data quality issues before migration")

    # Append new notes
    state['notes'].extend(notes)

    # Add validation metadata
    state['validation'] = {
        'validated_at': datetime.utcnow().isoformat() + 'Z',
        'total_records': validation_results['total_records'],
        'data_quality': {
            'issues_found': validation_results['total_issues'],
            'severity': validation_results['severity'],
            'email_issues': validation_results['email_issues'],
            'phone_issues': validation_results['phone_issues'],
            'location_issues': validation_results['location_issues'],
            'missing_field_issues': validation_results['missing_field_issues'],
            'duplicate_issues': validation_results['duplicate_issues']
        }
    }

    # Write back
    with open(state_json_path, 'w') as f:
        json.dump(state, f, indent=2)

    print(f"✓ Updated state.json with validation results")
    print(f"  Status: {validation_results['status']}")
    print()

def main():
    # Paths
    base_path = Path("/Users/matteo-doss/Documents/ROBOPMO/Extracted_Orgs/Kahawa_1893_Complete_Data_Model_20251005_210828/migration/automation/subprojects")
    people_csv = base_path / "people" / "source" / "People.csv"
    locations_csv = base_path / "locations" / "source" / "Locations.csv"
    state_json = base_path / "people" / "state.json"

    # Validate
    results = validate_people_csv(people_csv, locations_csv)

    # Update state.json
    update_state_json(state_json, results)

    print("=" * 80)
    print("VALIDATION COMPLETE")
    print("=" * 80)

if __name__ == '__main__':
    main()
