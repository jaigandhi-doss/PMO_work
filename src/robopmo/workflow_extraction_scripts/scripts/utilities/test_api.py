#!/usr/bin/env python3

import sys
sys.path.insert(0, 'src')

from doss_workflows import WorkflowAPI, DossAPIConfig

# Test the workflow detail query
query = """
        query getWorkflow($workflowId: ID!) {
            workflow(workflowId: $workflowId) {
                id
                name
                description
                status
                isUserVisible
                createdAt
                updatedAt
                actions {
                    id
                    name
                    slug
                    description
                    status
                    order
                    alertSlack
                    showNotification
                    validationMessages {
                        field
                        message
                    }
                }
            }
        }
        """

# Count lines
lines = query.split('\n')
for i, line in enumerate(lines, 1):
    if i == 23:
        print(f"Line 23, col 19: {line}")
        if len(line) >= 19:
            print(f"Character at position 19: '{line[18]}'")
        print(f"Full line: '{line}'")

print("\nQuery looks fine. The issue might be in the actual sent query.")

# Check what's being sent
config = DossAPIConfig(auth_token="test", api_url="test")
api = WorkflowAPI(config)