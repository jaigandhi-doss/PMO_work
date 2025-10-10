# Action Step Extraction Enhancement - Findings and Recommendations

## Executive Summary

After analyzing the current extraction system and testing various API queries, I've identified several opportunities to enhance the extraction of action step details and triggers. The system currently misses critical information available through the API, particularly around trigger configurations and nested step structures.

## Key Findings

### 1. Current Extraction Gaps

#### Missing Trigger Details
- **Auto Triggers**: The current system doesn't extract `triggerMetadata` which contains crucial information like form IDs, table change configurations, and filter expressions
- **Manual Triggers**: Button configurations and workspace associations are not captured
- **Frequency Triggers**: Schedule configurations (repeat intervals, days of week, start times) are missing
- **API Triggers**: Request schemas are not extracted

#### Limited Step Information
- **Selections Data**: The complex `selectionsData` and `slugifiedSelectionsData` objects containing step configurations are not fully parsed
- **Nested Structures**: Branch conditions and action step groups (nested steps) are not properly handled
- **Integration Metadata**: External integration configurations are overlooked
- **Output Schemas**: Step output schemas that define data flow are not captured

### 2. Available API Capabilities

The API provides two main approaches for getting detailed action information:

#### Option 1: Enhanced Detail Query
```graphql
query getActionDetail($actionId: ID!) {
  action(actionId: $actionId) {
    # Full action details including:
    - All trigger configurations with metadata
    - Complete step details with selectionsData
    - Nested action step groups
    - Integration configurations
    - Datastore variables
  }
}
```

#### Option 2: Download JSON Query (Not Working as Expected)
The `downloadActionJson` query appears to return a dictionary rather than a JSON string, causing parsing issues. This needs further investigation or may require API updates.

### 3. Data Structure Insights

From analyzing the action JSON file (27e3c68d-e436-41db-b470-7507f1fef72c):

- **Trigger Metadata** contains type-specific configurations:
  - FORM_SUBMIT: formId references
  - TABLE_CHANGE: table and column references
  - WORKFLOW_COMPLETE: workflow references

- **Step SelectionsData** varies by step type:
  - TABLE_QUERY: filters, rowIds, maxRows, tableId
  - INSERT_TABLE_ROW: rows data with field mappings
  - BRANCH: branch conditions and action step group IDs
  - SEND_EMAIL: to, subject, message, isHtml flags

- **Nested Steps**: Branches contain action step groups with their own steps, creating a hierarchical structure

## Recommendations

### 1. Immediate Enhancements

#### Update workflow_api.py
Add methods to properly extract detailed action information:

```python
def get_action_with_full_details(self, action_id: str) -> Dict[str, Any]:
    """Get action with complete trigger and step details."""
    # Use the enhanced detail query shown above

def get_action_step_detail(self, step_id: str) -> Dict[str, Any]:
    """Get detailed information for a specific step."""
    # Query individual step details when needed
```

#### Enhance workflow_parser.py
Expand parsing capabilities to handle:
- Trigger metadata extraction
- Nested step group parsing
- SelectionsData interpretation by step type
- Integration configuration extraction

#### Update workflow_discovery.py
Modify the discovery process to:
- Use enhanced detail queries for all actions
- Process nested step structures recursively
- Extract all trigger configurations

### 2. Implementation Approach

Following the successful pattern from table extraction:

1. **Batch Download Phase**
   - Extract all workflows and get action IDs
   - Download enhanced details for each action
   - Save raw JSON files for offline processing

2. **Parsing Phase**
   - Parse saved JSON files to extract structured data
   - Handle nested structures recursively
   - Build relationships between components

3. **Enrichment Phase**
   - Map IDs to human-readable names
   - Cross-reference with data model
   - Add context from related entities

### 3. Specific Code Updates

#### For Trigger Extraction
```python
def parse_triggers(self, action_json: Dict) -> Dict:
    triggers = {
        "auto": self._parse_auto_trigger(action_json.get("autoTrigger")),
        "manual": [self._parse_manual_trigger(t) for t in action_json.get("manualTriggers", [])],
        "frequency": [self._parse_frequency_trigger(t) for t in action_json.get("frequencyTriggers", [])],
        "api": self._parse_api_trigger(action_json.get("apiTrigger"))
    }
    return triggers

def _parse_auto_trigger(self, trigger: Optional[Dict]) -> Optional[Dict]:
    if not trigger:
        return None
    return {
        "type": trigger.get("type"),
        "status": trigger.get("status"),
        "metadata": trigger.get("triggerMetadata"),
        "filter": trigger.get("filterExpression"),
        "validation": trigger.get("validationMessages", [])
    }
```

#### For Step Details
```python
def parse_step_details(self, step: Dict) -> Dict:
    return {
        "id": step.get("id"),
        "name": step.get("name"),
        "type": step.get("type"),
        "order": step.get("order"),
        "selections": self._parse_selections_by_type(
            step.get("type"),
            step.get("selectionsData", {})
        ),
        "slugified": step.get("slugifiedSelectionsData"),
        "nested_steps": self._extract_nested_steps(step),
        "integration": step.get("integration"),
        "output_schema": step.get("outputSchema")
    }
```

### 4. Output Format Enhancements

Update the CSV and JSON outputs to include:

**New CSV Columns:**
- Trigger Type
- Trigger Metadata (JSON string)
- Step Selections Data (JSON string)
- Step Integration Type
- Nested Step Count

**Enhanced JSON Structure:**
```json
{
  "action": {
    "id": "...",
    "triggers": {
      "auto": { /* full config */ },
      "manual": [ /* button configs */ ],
      "frequency": [ /* schedules */ ],
      "api": { /* schema */ }
    },
    "steps": [
      {
        "id": "...",
        "type": "...",
        "config": { /* selectionsData */ },
        "nested_steps": [ /* if branch */ ]
      }
    ]
  }
}
```

### 5. Testing Strategy

1. Run the `extract_all_action_jsons.py` script to download all action details
2. Parse the downloaded files to verify all data is captured
3. Compare with the existing extraction to ensure no regression
4. Validate trigger configurations are properly extracted
5. Test nested step group parsing

## Sample Implementation

I've created two scripts as proof of concept:

1. **explore_action_steps.py** - Tests various API queries to understand available data
2. **extract_all_action_jsons.py** - Downloads all action details for an organization

These scripts successfully:
- Connect to the API and authenticate
- Retrieve all workflows and actions
- Download enhanced action details including triggers and steps
- Save data for offline analysis

## Next Steps

1. **Integrate findings into main extraction module**
   - Update src/workflow_api.py with new queries
   - Enhance src/workflow_parser.py with trigger parsing
   - Modify src/workflow_discovery.py to use enhanced details

2. **Test with production data**
   - Run against full organization
   - Validate all triggers are captured
   - Ensure nested structures are handled

3. **Update output generation**
   - Add new fields to CSV output
   - Enhance JSON structure
   - Update markdown reports

## Conclusion

The DOSS API provides rich action and step details that aren't currently being extracted. By implementing the recommended enhancements, the extraction system will capture:

- Complete trigger configurations for all trigger types
- Full step configuration data including selections and schemas
- Nested step structures from branches
- Integration metadata
- Datastore variables

This will provide a much more complete picture of workflow automation logic and enable better analysis and migration capabilities.