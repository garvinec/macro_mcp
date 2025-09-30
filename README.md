# Macro MCP Server Setup Guide

This guide will help you set up and configure the Macro MCP (Model Context Protocol) server for use with Claude Desktop.

## Prerequisites

### 1. Create Nutritionix API Key

Before setting up the Macro MCP server, you'll need to create an API key with [Nutritionix](https://www.nutritionix.com/business/api):

1. Visit the [Nutritionix Business API page](https://www.nutritionix.com/business/api)
2. Sign up for an account or log in if you already have one
3. Create a new API key for your project
4. Keep this API key handy as you'll need it to configure the server

### 2. Install UV Package Manager

Install the `uv` package manager:

**macOS/Linux:**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows (PowerShell):**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

## Project Setup

### 3. Create Project Directory

```bash
# Create a new directory for the project
uv init macro
cd macro
```

### 4. Set Up Virtual Environment

```bash
# Create virtual environment and activate it
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 5. Install Dependencies

```bash
# Install required packages
uv add "mcp[cli]" httpx
```

### 6. Get Server Files

Download the `macro.py` server file from this repository.

## Configuration

### 1. Run the Server

```bash
uv run macro.py
```

### 2. Configure Claude Desktop

Edit the Claude Desktop configuration file:

**macOS/Linux:**

```bash
code ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

**Windows:**

```bash
code $env:AppData\Claude\claude_desktop_config.json
```

### 3. Add MCP Server Configuration

Add the following configuration to your `claude_desktop_config.json`:

**macOS/Linux:**

```json
{
  "mcpServers": {
    "macro": {
      "command": "uv",
      "args": [
        "--directory",
        "/ABSOLUTE/PATH/TO/PARENT/FOLDER/macro",
        "run",
        "macro.py"
      ]
    }
  }
}
```

**Windows:**

```json
{
  "mcpServers": {
    "macro": {
      "command": "uv",
      "args": [
        "--directory",
        "C:\\ABSOLUTE\\PATH\\TO\\PARENT\\FOLDER\\macro",
        "run",
        "macro.py"
      ]
    }
  }
}
```

> **Important:** Replace `/ABSOLUTE/PATH/TO/PARENT/FOLDER/macro` with the actual absolute path to your macro folder.

## Testing

Follow the testing instructions in the [MCP documentation](https://modelcontextprotocol.io/docs/develop/build-server#test-with-commands) to verify your setup is working correctly.

## Sample Usage

Here's an example prompt you can copy and paste to test the Macro MCP server:

```
I am trying to eat 2000 calories a day, 148 gram of protein, 88 gram of fat, and 151 gram of carbs.

Here are the list of foods that I have:
* Organic Broccoli Florets By Kirkland Signature * *
* Sockeye Salmon By Kirkland * *
* Haas Avocado * *
* Thai Hom Mali Jasmine Rice by Kirkland Signature * *
* Reduced Fat Milk by Kirkland Signature * *
* Creatine By Orgain * *
* Organic Chicken Breasts Boneless and Skinless by Kirkland * *
* Banana
* Kirkland Ground Beef

Create a meal plan where I eat 3 meals a day and hit my macro targets. For each meal, give me 2 - 3 meal options. For each option, include the name of the ingredients, the quantity, and the nutrition information of the ingredients. Use the macro mcp to find the nutrition information of the food.
```

> **Side Note:**
> When listing the foods that you have, be as specific as possible. Include the brand name and the specific product name (for example, "Reduced Fat Milk by Kirkland Signature" instead of just "milk"). This helps the macro MCP find the most accurate nutrition information for your foods.

## Troubleshooting

- Ensure all paths in the configuration are absolute paths
- Make sure the virtual environment is activated when running the server
