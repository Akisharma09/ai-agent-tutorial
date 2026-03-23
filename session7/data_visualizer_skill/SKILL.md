---
name: Data Visualizer
description: A specialized skill for generating charts, graphs, and visual data representations using matplotlib.
---

# Data Visualizer Skill

This skill allows the agent to create robust visualizations from raw data or database queries.

## When to use this skill
Use this skill when the user asks to "plot", "graph", "visualize", or "draw" data. If the user wants a pie chart, bar chart, or line graph, this skill contains the exact methodology.

## Usage Instructions

1. **Understand the Data**: Identify the X and Y axes from the data provided by the user or an MCP database tool.
2. **Determine Chart Type**:
   - Time-series data -> Line chart
   - Categorical comparison -> Bar chart
   - Percentages/Proportions -> Pie chart
3. **Execute the Helper Script**:
   You have access to a helper script in `./scripts/plot_data.py`. To generate the chart, run this script using your bash tool.

   **Command Execution Example**:
   ```bash
   python ./scripts/plot_data.py --type "bar" --title "Revenue by Tier" --x "Free,Pro,Enterprise" --y "100,500,1200"
   ```

## Best Practices
- Always ensure the lengths of the X and Y data lists match exactly before calling the script.
- If the plot script returns an error, read the stderr output, correct the data formatting, and try again.
- After successfully generating the plot (which saves as `output_plot.png`), explicitly inform the user that the plot was saved to disk.
