# Enhanced DOS Workflow Extraction - Recommendations

## Current Capabilities

The existing workflow extraction system successfully captures:
- Basic workflow and action metadata
- Step configurations including `selectionsData`
- Trigger metadata for auto and frequency triggers
- Data flow through `$$DOSS_ACTIONS_STEP_INPUT` references
- Table and field relationships

## Key Issues Identified

### 1. Table Query Step Details
**Current State:** We get the basic configuration in `selectionsData`:
- `tableId` - which table is queried
- `filters` - filter conditions with column IDs and operators
- `rowIds` - specific rows if targeted
- `maxRows` - result limits

**Missing Information:**
- Column names (only have IDs)
- Table names (need separate lookup)
- Filter value types and validation
- Join configurations for related data
- Sort/order specifications beyond basic filters

### 2. Trigger Configurations
**Current State:** Triggers show minimal configuration:
```json
{
  "id": "718216c9-347f-434c-96e0-e21c209aa1d1",
  "type": "AUTO",
  "configuration": {}  // Often empty!
}
```

**Missing Information:**
- Trigger conditions (what causes the trigger to fire)
- Table/column watches for TABLE_ROW_UPDATE triggers
- Form configurations for FORM_SUBMIT triggers
- Frequency details beyond basic cron expressions
- Manual trigger button placements and visibility rules

## Recommended API Enhancements

### 1. Enhanced Step Query
```graphql
query getEnhancedActionStep($actionStepId: ID!) {
  actionStep(actionStepId: $actionStepId) {
    id
    name
    type
    order

    # Core configuration
    selectionsData
    slugifiedSelectionsData

    # Additional configuration fields to try
    configuration
    configurationJson
    rawConfiguration
    metadata

    # For TABLE_QUERY steps - get table context
    ... on TableQueryStep {
      targetTable {
        id
        name
        columns {
          id
          name
          type
          isRequired
        }
      }

      filters {
        column {
          id
          name
          type
        }
        operator
        value
        valueType
      }

      orderBy {
        column {
          id
          name
        }
        direction
      }

      joins {
        table {
          id
          name
        }
        joinType
        joinColumn {
          id
          name
        }
      }
    }

    # Input/Output schemas
    inputSchema
    outputSchema

    # Step dependencies
    dependsOn {
      id
      name
      type
    }

    # Validation and errors
    validationMessages {
      id
      type
      message
      severity
    }
  }
}
```

### 2. Enhanced Trigger Query
```graphql
query getEnhancedActionTriggers($actionId: ID!) {
  action(actionId: $actionId) {
    id
    name

    autoTrigger {
      id
      type
      status

      # Core configuration
      triggerMetadata
      filterExpression
      configuration

      # Type-specific fields
      ... on TableRowUpdateTrigger {
        table {
          id
          name
        }
        watchedColumns {
          id
          name
          type
        }
        conditions {
          column {
            id
            name
          }
          operator
          value
          previousValue
        }
      }

      ... on FormSubmitTrigger {
        form {
          id
          name
          pages {
            id
            name
            categories {
              id
              name
              fields {
                id
                name
                type
                isRequired
              }
            }
          }
        }
      }

      ... on FrequencyTrigger {
        schedule {
          repeatNumber
          repeatUnit
          daysOfWeek
          timeOfDay
          timezone
        }
        lastRun
        nextRun
      }
    }

    manualTriggers {
      id
      name
      description

      buttons {
        id
        name
        color
        icon

        placement {
          tableId
          workspaceId
          position
          visibility {
            condition
            expression
          }
        }
      }
    }
  }
}
```

### 3. Introspection Queries
```graphql
# Discover available fields on ActionStep
query IntrospectActionStep {
  __type(name: "ActionStep") {
    fields {
      name
      type {
        name
        kind
        ofType {
          name
          kind
        }
      }
      description
    }
  }
}

# Discover available step types
query GetStepTypes {
  __type(name: "ActionStepType") {
    enumValues {
      name
      description
    }
  }
}
```

## Implementation Strategy

### Phase 1: Immediate Actions (Without API Access)

1. **Enrich Existing Data**
   - Parse `slugifiedSelectionsData` for more readable IDs
   - Extract all `$$DOSS_ACTIONS_STEP_INPUT` references to map data flow
   - Build dependency graphs between steps
   - Create lookup dictionaries for common patterns

2. **Analyze Patterns**
   - Document common filter configurations
   - Map trigger type to typical metadata structure
   - Identify step type patterns and their typical configurations

3. **Create Utilities**
   ```python
   class WorkflowEnricher:
       def __init__(self, workflows_json, tables_json):
           self.workflows = workflows_json
           self.tables = self._build_table_lookup(tables_json)

       def enrich_step(self, step):
           """Add table and column names to step configuration."""
           if step['type'] == 'TABLE_QUERY':
               table_id = step['configuration'].get('tableId')
               if table_id in self.tables:
                   step['table_name'] = self.tables[table_id]['name']
                   step['enriched_filters'] = self._enrich_filters(
                       step['configuration'].get('filters', []),
                       table_id
                   )
           return step
   ```

### Phase 2: With API Access

1. **Test Enhanced Queries**
   - Start with introspection to discover available fields
   - Test each configuration field (`configuration`, `configurationJson`, etc.)
   - Use `downloadActionJson` for complete configurations

2. **Build Configuration Parser**
   ```python
   class ConfigurationParser:
       def parse_table_query(self, selections_data):
           """Extract all configuration from TABLE_QUERY step."""
           return {
               'table_id': selections_data.get('tableId'),
               'filters': self._parse_filters(selections_data.get('filters')),
               'max_rows': selections_data.get('maxRows'),
               'row_ids': selections_data.get('rowIds'),
               'boolean_operator': selections_data.get('filterBooleanOperator')
           }

       def parse_trigger(self, trigger_metadata, trigger_type):
           """Extract trigger configuration by type."""
           parsers = {
               'FORM_SUBMIT': self._parse_form_trigger,
               'TABLE_ROW_UPDATE': self._parse_table_trigger,
               'FREQUENCY': self._parse_frequency_trigger
           }
           return parsers.get(trigger_type, lambda x: x)(trigger_metadata)
   ```

3. **Create Enhanced Extractor**
   ```python
   class EnhancedWorkflowExtractor:
       def extract_workflow_complete(self, workflow_id):
           """Extract workflow with all enrichments."""
           # 1. Get basic workflow structure
           workflow = self.api.get_workflow_detail(workflow_id)

           # 2. Download complete JSON
           full_config = self.api.download_workflow_json(workflow_id)

           # 3. Enrich each action
           for action in workflow['actions']:
               # Get complete action config
               action['full_config'] = self.api.download_action_json(action['id'])

               # Enrich triggers
               action['triggers'] = self._enrich_triggers(action)

               # Enrich steps
               for step in action['steps']:
                   step['enriched'] = self._enrich_step(step)

           return workflow
   ```

## Authentication Token Management

### Issue
Firebase tokens expire after 1 hour. Current token shows "invalid" error.

### Solution
1. **Automated Token Refresh**
   ```python
   import time
   import jwt

   class TokenManager:
       def __init__(self):
           self.token = None
           self.expiry = None

       def get_valid_token(self):
           if self._is_token_expired():
               self.refresh_token()
           return self.token

       def _is_token_expired(self):
           if not self.token or not self.expiry:
               return True
           return time.time() > self.expiry - 300  # Refresh 5 min early
   ```

2. **Token Extraction Guide**
   - Document exact steps to get token from browser
   - Create browser extension to auto-extract token
   - Consider using headless browser for automation

## Output Enhancements

### 1. Enhanced CSV Format
Add columns for:
- Filter details (column name, operator, value)
- Trigger conditions (what causes trigger to fire)
- Step dependencies (which steps depend on others)
- Data flow paths (source → destination mapping)

### 2. Interactive Visualization
- Show data flow between steps with actual field mappings
- Highlight trigger conditions and their effects
- Display table relationships used in queries

### 3. Workflow Documentation
Generate markdown with:
- Complete step-by-step logic flow
- All filter conditions in human-readable format
- Trigger conditions and when they fire
- Data transformations at each step

## Testing Requirements

### When Token is Available
1. Run introspection queries to discover all fields
2. Test each configuration field type
3. Download complete JSONs for sample workflows
4. Compare enhanced data with existing extracts
5. Validate enrichment accuracy

### Test Queries Priority
1. `downloadActionJson` - Get complete action config
2. `downloadWorkflowJson` - Get complete workflow config
3. Introspection on `ActionStep` type
4. Introspection on `ActionAutoTrigger` type
5. Try `actionStepSchema` query
6. Test `configuration` vs `configurationJson` fields

## Success Metrics

- **Completeness**: Capture 100% of configuration data
- **Clarity**: All IDs resolved to human-readable names
- **Usability**: Output directly usable for workflow recreation
- **Performance**: Efficient API usage with caching

## Next Steps

1. **Immediate** (No API needed):
   - Implement enrichment utilities for existing data
   - Create data flow visualization from current extracts
   - Document patterns found in existing configurations

2. **With Fresh Token**:
   - Run enhanced exploration script
   - Test all recommended queries
   - Build complete configuration parser
   - Generate enriched extraction outputs

3. **Long-term**:
   - Automate token management
   - Build UI for workflow visualization
   - Create workflow comparison tools
   - Enable workflow backup/restore functionality