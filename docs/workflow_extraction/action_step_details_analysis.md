# DOS GraphQL API Analysis: Action Steps and Triggers

## Executive Summary

Based on analysis of the existing GraphQL responses and API exploration, we've identified key areas where more detailed information can be extracted from the DOS system, particularly regarding action step configurations and trigger metadata.

## Current State

### Action Step Information Available

From the sample responses, we can see that action steps contain the following configuration fields:

1. **selectionsData** - The primary configuration object containing type-specific settings
2. **slugifiedSelectionsData** - A version with slugified IDs for better readability
3. **outputSchema** - Schema definition for the step's output (often null in samples)
4. **status** and **statusV2** - Activity status
5. **validationMessages** - Any validation errors or warnings

### TABLE_QUERY Step Configuration

For TABLE_QUERY steps specifically, the `selectionsData` object contains:

```json
{
  "type": "TABLE_QUERY",
  "tableId": "f529b449-0048-43b7-93aa-a4b295b5674e",  // Target table ID
  "rowIds": ["..."],  // Specific row IDs to query (optional)
  "filters": [        // Filter conditions (optional)
    {
      "columnId": "86e1175f-7fe2-41b2-8241-6c34bde088fc",
      "condition": "CONTAINS",
      "value": "$$DOSS_ACTIONS_STEP_INPUT..."
    }
  ],
  "maxRows": 100,     // Row limit
  "filterBooleanOperator": "AND"  // How to combine filters
}
```

### Trigger Configurations

From the samples, we can see triggers contain:

1. **Auto Triggers**
   - `type`: FORM_SUBMIT, TABLE_ROW_UPDATE, etc.
   - `triggerMetadata`: Contains type-specific configuration (e.g., formId for FORM_SUBMIT)
   - `filterExpression`: Additional filtering conditions
   - `status`: ACTIVE/INACTIVE

2. **Manual Triggers**
   - Currently showing as empty arrays in samples
   - Likely contain button configurations and workspace associations

3. **Frequency Triggers**
   - Schedule-based triggers with repeat intervals

## Recommendations for Enhanced Data Extraction

### 1. Additional Queries to Explore

Based on the GraphQL schema patterns, try these additional queries:

```graphql
# Get complete action step schema
query getActionStepWithSchema($actionStepId: ID!) {
  actionStep(actionStepId: $actionStepId) {
    id
    name
    type
    selectionsData
    slugifiedSelectionsData

    # Try these additional fields
    configuration
    configurationJson
    rawConfiguration
    metadata

    # Input/Output schemas
    inputSchema
    outputSchema

    # Related table information for TABLE_QUERY steps
    table {
      id
      name
      columns {
        id
        name
        type
      }
    }
  }
}
```

### 2. Deep Dive into Table Query Steps

For TABLE_QUERY steps, explore these specific areas:

```graphql
# Query to get table schema for context
query getTableSchema($tableId: ID!) {
  table(tableId: $tableId) {
    id
    name
    columns {
      id
      name
      type
      isRequired
      isUnique
    }
  }
}

# Download complete table configuration
query downloadTableJson($tableId: ID!) {
  downloadTableJson(tableId: $tableId)
}
```

### 3. Trigger Configuration Details

To get more trigger information:

```graphql
query getActionTriggerDetails($actionId: ID!) {
  action(actionId: $actionId) {
    id

    autoTrigger {
      id
      type
      status
      triggerMetadata
      filterExpression

      # Try these additional fields
      configuration
      tableId
      columnId
      triggerCondition
      triggerValue

      # For TABLE_ROW_UPDATE triggers
      watchedColumns {
        id
        name
      }

      # For FORM_SUBMIT triggers
      form {
        id
        name
        pages {
          id
          categories {
            id
            fields {
              id
              name
              type
            }
          }
        }
      }
    }

    manualTriggers {
      id
      name
      description
      tableId

      # Button configurations
      buttons {
        id
        name
        tableId
        workspaceId
        position
        color
        icon
        visibility
      }

      # Workspace associations
      workspaces {
        id
        table {
          id
          name
        }
      }
    }
  }
}
```

### 4. Use Introspection to Discover Fields

Run GraphQL introspection to discover all available fields:

```graphql
query IntrospectActionStep {
  __type(name: "ActionStep") {
    fields {
      name
      type {
        name
        kind
      }
      description
    }
  }
}

query IntrospectTrigger {
  __type(name: "ActionAutoTrigger") {
    fields {
      name
      type {
        name
        kind
      }
      description
    }
  }
}
```

### 5. Download Functions

Explore these download functions for complete configurations:

```graphql
# Complete action configuration
query downloadActionJson($actionId: ID!) {
  downloadActionJson(actionId: $actionId)
}

# Complete workflow configuration
query downloadWorkflowJson($workflowId: ID!) {
  downloadWorkflowJson(workflowId: $workflowId)
}

# Try for action steps (hypothetical)
query downloadActionStepJson($actionStepId: ID!) {
  downloadActionStepJson(actionStepId: $actionStepId)
}
```

## Key Findings

### Why Trigger Configurations Appear Empty

The trigger configurations aren't actually empty - they're stored in different fields:

1. **triggerMetadata** - Contains the core configuration (formId, tableId, etc.)
2. **filterExpression** - Contains conditional logic
3. **configuration** - May contain additional settings (needs exploration)

### Table Query Step Details

The table query configuration is well-structured in `selectionsData`:
- Table reference is clear
- Filter conditions are explicit
- Row limits and boolean operators are defined
- Dynamic values use the `$$DOSS_ACTIONS_STEP_INPUT` variable system

### Data Flow Tracking

The system uses a sophisticated variable reference system:
- `$$DOSS_ACTIONS_STEP_INPUT.trigger.[triggerId]...` - References trigger data
- `$$DOSS_ACTIONS_STEP_INPUT.previous-step.[stepId]...` - References previous step outputs
- This allows tracking data flow through the workflow

## Next Steps

1. **Request Fresh Auth Token** - The current token has expired
2. **Run Enhanced Queries** - Use the queries above to get more detailed information
3. **Map Configuration Schemas** - Document the complete structure of each step type
4. **Build Configuration Parser** - Create utilities to parse and interpret the configuration data
5. **Create Visualization Tools** - Build tools to visualize workflow data flow

## Implementation Recommendations

### Enhanced Extraction Script Structure

```python
class EnhancedWorkflowExtractor:
    def __init__(self, api_client):
        self.api = api_client
        self.table_cache = {}  # Cache table schemas

    def extract_action_step_details(self, step_id):
        """Extract comprehensive step configuration."""
        # 1. Get basic step info
        step = self.get_action_step(step_id)

        # 2. For TABLE_QUERY steps, get table schema
        if step['type'] == 'TABLE_QUERY':
            table_id = step['selectionsData'].get('tableId')
            if table_id:
                step['tableSchema'] = self.get_table_schema(table_id)

        # 3. Try to get additional configuration
        step['fullConfig'] = self.try_download_step_json(step_id)

        return step

    def extract_trigger_details(self, action_id):
        """Extract comprehensive trigger configuration."""
        # 1. Get action with all trigger types
        action = self.get_action_with_triggers(action_id)

        # 2. For auto triggers, get related object schemas
        if action.get('autoTrigger'):
            trigger = action['autoTrigger']
            if trigger['type'] == 'FORM_SUBMIT':
                form_id = trigger['triggerMetadata'].get('formId')
                if form_id:
                    trigger['formSchema'] = self.get_form_schema(form_id)

        return action
```

### Data Enrichment Pipeline

1. **Extract Raw Configuration** - Get all available fields from GraphQL
2. **Resolve References** - Map IDs to names using table/column lookups
3. **Parse Variable References** - Extract and categorize all `$$DOSS_ACTIONS_STEP_INPUT` references
4. **Build Dependency Graph** - Show how data flows between steps
5. **Generate Documentation** - Create human-readable workflow documentation

## Conclusion

The DOS GraphQL API provides rich configuration data for action steps and triggers, but it requires:
1. Multiple queries to get complete information
2. Understanding of the data model (tables, columns, forms)
3. Parsing of the variable reference system
4. Enrichment with contextual information

With the enhanced queries and extraction methods outlined above, we can build a comprehensive understanding of workflow configurations and create detailed documentation of how workflows operate within the DOS system.