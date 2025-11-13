# DOS API Exploration Findings & Recommendations

## Authentication Issue

The Firebase token is being rejected by the API despite appearing valid. This is a common issue with Firebase Auth tokens that can occur when:

1. **Token was issued for a different project/environment** - The token might be from production while trying to access admin API or vice versa
2. **Server-side token verification is stricter** - Firebase can invalidate tokens server-side even if JWT expiry is valid
3. **Token needs specific claims or scopes** - The API might require additional permissions

### How to Get a Valid Token

1. **Log into the correct environment**: https://admin.doss.com (for api-admin.doss.com)
2. **Open Developer Tools** (F12) → Network tab
3. **Perform any action** that triggers a GraphQL request
4. **Find a GraphQL request** to `api-admin.doss.com/graphql`
5. **Copy the Authorization header** value (including "Bearer ")
6. **Token should work immediately** after copying

## Analysis of Existing Data

Based on the workflow extraction outputs we have, here are the key findings:

### Current Data Captured

From `workflows.json`:
- **176 total action steps** across 65 actions
- **65 TABLE_QUERY steps** - The most common step type
- **Configuration data exists** but needs enrichment

### TABLE_QUERY Step Details

Current configuration structure:
```json
{
  "type": "TABLE_QUERY",
  "tableId": "1fc3dfd0-7b3b-44b3-9c4f-2d405b6b0569",
  "filters": [
    {
      "columnId": "046ac858-7a62-4090-a872-cf6ccd10d1e4",
      "condition": "=",
      "value": "$$DOSS_ACTIONS_STEP_INPUT.trigger..."
    }
  ],
  "maxRows": 100,
  "filterBooleanOperator": "AND"
}
```

**What's missing:**
- Table names (only IDs)
- Column names (only IDs)
- Data types for validation
- Join relationships
- Sort order specifications

### Trigger Configurations

Current trigger structure shows minimal data:
```json
{
  "id": "718216c9-347f-434c-96e0-e21c209aa1d1",
  "type": "AUTO",
  "configuration": {}  // Empty!
}
```

**The configuration appears empty because:**
- The actual configuration is likely in `triggerMetadata` field (not being queried)
- Auto triggers need additional queries to get their conditions
- Form triggers need form schema to understand inputs

## Recommendations Without API Access

### 1. Parse Existing slugifiedSelectionsData

The `slugifiedSelectionsData` field contains more readable IDs:
```json
{
  "tableId": "Table:entities",  // More readable than UUID
  "rowIds": ["$$DOSS_ACTIONS_STEP_INPUT.trigger.ActionAutoTrigger:FORM_SUBMIT:..."]
}
```

Create a parser to extract these readable names:
```python
def parse_slugified_data(step):
    slugified = step.get('slugifiedSelectionsData', {})
    if slugified.get('tableId', '').startswith('Table:'):
        table_name = slugified['tableId'].replace('Table:', '')
        step['table_name_inferred'] = table_name
    return step
```

### 2. Build Variable Reference Map

Extract all `$$DOSS_ACTIONS_STEP_INPUT` references to understand data flow:
```python
import re

def extract_variable_references(config):
    pattern = r'\$\$DOSS_ACTIONS_STEP_INPUT\.[^"]+'
    refs = re.findall(pattern, json.dumps(config))

    parsed_refs = []
    for ref in refs:
        parts = ref.split('.')
        if len(parts) >= 3:
            source_type = parts[1]  # 'trigger' or 'previous-step'
            source_id = parts[2] if len(parts) > 2 else None
            parsed_refs.append({
                'full_ref': ref,
                'source_type': source_type,
                'source_id': source_id,
                'path': '.'.join(parts[3:]) if len(parts) > 3 else ''
            })
    return parsed_refs
```

### 3. Create Enrichment Pipeline

```python
class WorkflowEnricher:
    def __init__(self, workflows_data):
        self.workflows = workflows_data
        self.build_lookups()

    def build_lookups(self):
        """Build lookup tables from existing data."""
        self.step_lookup = {}
        self.trigger_lookup = {}

        for workflow in self.workflows:
            for action in workflow.get('actions', []):
                for trigger in action.get('triggers', []):
                    self.trigger_lookup[trigger['id']] = trigger
                for step in action.get('steps', []):
                    self.step_lookup[step['id']] = step

    def enrich_step(self, step):
        """Add inferred information to step."""
        # Parse slugified data for names
        if 'slugifiedSelectionsData' in step:
            step = self.parse_slugified_data(step)

        # Extract variable references
        step['data_dependencies'] = self.extract_variable_references(
            step.get('configuration', {})
        )

        # Map dependencies to source steps
        for dep in step['data_dependencies']:
            if dep['source_type'] == 'previous-step':
                source_step = self.step_lookup.get(dep['source_id'])
                if source_step:
                    dep['source_name'] = source_step.get('name')
                    dep['source_type_detail'] = source_step.get('type')

        return step
```

### 4. Generate Enhanced Reports

Create detailed documentation showing:
- Data flow diagrams
- Filter conditions in readable format
- Step dependencies
- Trigger patterns

## When API Access is Available

### Priority Queries to Run

1. **Download complete configurations**:
```graphql
query downloadActionJson($actionId: ID!) {
  downloadActionJson(actionId: $actionId)
}
```

2. **Get table schemas for context**:
```graphql
query getTable($tableId: ID!) {
  table(tableId: $tableId) {
    id
    name
    columns {
      id
      name
      type
    }
  }
}
```

3. **Get trigger metadata**:
```graphql
query getActionWithTriggerMetadata($actionId: ID!) {
  action(actionId: $actionId) {
    autoTrigger {
      id
      type
      triggerMetadata  # This contains the actual configuration
      filterExpression # Additional conditions
    }
  }
}
```

### Enhanced Exploration Script Updates

Update `explore_detailed_queries.py` to:
1. First test token validity with simple query
2. If valid, proceed with exploration
3. Cache successful responses
4. Build incremental understanding

## Immediate Next Steps

1. **Without API**:
   - Implement the enrichment pipeline using existing data
   - Create visualization of workflow dependencies
   - Document patterns found in configurations

2. **Token Troubleshooting**:
   - Verify you're logged into https://admin.doss.com (not app.doss.com)
   - Look for GraphQL requests specifically to api-admin.doss.com
   - Copy the entire Authorization header value
   - Test immediately after copying (tokens expire in 1 hour)

3. **Alternative Approaches**:
   - Use browser automation to maintain fresh token
   - Create proxy to intercept and reuse browser tokens
   - Work with DOSS team to get API key authentication

## Conclusion

While API access would provide the most complete data, significant value can be extracted from the existing workflow exports through:
- Parsing slugified data for readable names
- Mapping variable references to understand data flow
- Building dependency graphs between steps
- Inferring patterns from existing configurations

The key to getting more detailed information lies in:
1. The `downloadActionJson` and `downloadWorkflowJson` queries
2. The `triggerMetadata` field for trigger configurations
3. Table schema queries to map IDs to names

Once a valid token is obtained, the exploration script is ready to extract this enhanced information.