"""MCP Server for property email analyzer.

Exposes property analysis tools to Claude via MCP protocol.
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path to import scripts
sys.path.insert(0, str(Path(__file__).parent.parent))

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from scripts.analyzer import analyze_property
from scripts.config import Config
from scripts.email_reader import fetch_property_emails
from scripts.output import list_properties as list_props, get_property_path
from scripts.pipeline import run_pipeline
from scripts.scraper import scrape_and_save
from scripts.seen import SeenProperties

# Initialize server
app = Server("property-analyzer")


@app.list_tools()
async def list_tools():
    """List available MCP tools."""
    return [
        Tool(
            name="fetch_property_emails",
            description="Fetch property URLs from Gmail alerts. Returns list of new property listing URLs.",
            inputSchema={
                "type": "object",
                "properties": {
                    "days": {
                        "type": "integer",
                        "description": "Number of days to look back",
                        "default": 7,
                    },
                    "skip_seen": {
                        "type": "boolean",
                        "description": "Skip already processed properties",
                        "default": True,
                    },
                },
            },
        ),
        Tool(
            name="scrape_property",
            description="Scrape a property page and download images. Returns property details.",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "Property URL (realestate.com.au or domain.com.au)",
                    },
                },
                "required": ["url"],
            },
        ),
        Tool(
            name="analyze_property",
            description="Analyze a scraped property against preferences. Returns score and report path.",
            inputSchema={
                "type": "object",
                "properties": {
                    "property_path": {
                        "type": "string",
                        "description": "Path to property directory (e.g., output/hurstville/12345678)",
                    },
                },
                "required": ["property_path"],
            },
        ),
        Tool(
            name="run_pipeline",
            description="Run the full pipeline: fetch emails → scrape → analyze. Returns ranked results.",
            inputSchema={
                "type": "object",
                "properties": {
                    "days": {
                        "type": "integer",
                        "description": "Number of days to look back",
                        "default": 7,
                    },
                    "min_score": {
                        "type": "integer",
                        "description": "Minimum score to include in results",
                        "default": 0,
                    },
                },
            },
        ),
        Tool(
            name="list_properties",
            description="List all saved properties with optional filters.",
            inputSchema={
                "type": "object",
                "properties": {
                    "min_score": {
                        "type": "integer",
                        "description": "Minimum score filter",
                        "default": 0,
                    },
                    "suburb": {
                        "type": "string",
                        "description": "Filter by suburb name",
                    },
                },
            },
        ),
        Tool(
            name="get_property_report",
            description="Get the analysis report for a property.",
            inputSchema={
                "type": "object",
                "properties": {
                    "property_id": {
                        "type": "string",
                        "description": "Property ID",
                    },
                },
                "required": ["property_id"],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict):
    """Handle tool calls."""
    config = Config()

    if name == "fetch_property_emails":
        days = arguments.get("days", 7)
        skip_seen = arguments.get("skip_seen", True)
        seen = SeenProperties() if skip_seen else None

        urls = fetch_property_emails(config=config, days=days, seen=seen)

        if urls:
            result = f"Found {len(urls)} property URLs:\n"
            for i, url in enumerate(urls, 1):
                result += f"{i}. {url}\n"
        else:
            result = "No new property URLs found."

        return [TextContent(type="text", text=result)]

    elif name == "scrape_property":
        url = arguments.get("url")
        if not url:
            return [TextContent(type="text", text="Error: URL is required")]

        try:
            prop = scrape_and_save(url, config=config)
            result = f"""Property scraped successfully:
- ID: {prop.id}
- Source: {prop.source}
- Address: {prop.address.full}
- Suburb: {prop.address.suburb}
- Price: {prop.price.display}
- Bedrooms: {prop.attributes.bedrooms}
- Bathrooms: {prop.attributes.bathrooms}
- Images: {len(prop.images)}
- Saved to: output/{prop.address.suburb or 'unknown'}/{prop.id}/"""
            return [TextContent(type="text", text=result)]
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {e}")]

    elif name == "analyze_property":
        property_path = arguments.get("property_path")
        if not property_path:
            return [TextContent(type="text", text="Error: property_path is required")]

        try:
            score, report_path = analyze_property(property_path, config=config)
            result = f"""Property analyzed:
- Score: {score}/100
- Report: {report_path}"""
            return [TextContent(type="text", text=result)]
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {e}")]

    elif name == "run_pipeline":
        days = arguments.get("days", 7)
        min_score = arguments.get("min_score", 0)

        try:
            results = run_pipeline(config=config, days=days, min_score=min_score)

            if results:
                output = f"Pipeline complete. Top {len(results)} properties:\n\n"
                for i, r in enumerate(results[:10], 1):
                    output += f"{i}. [{r['score']}/100] {r['address']}\n"
                    output += f"   URL: {r['url']}\n"
                    output += f"   Report: {r['report_path']}\n\n"
            else:
                output = "Pipeline complete. No properties matched the criteria."

            return [TextContent(type="text", text=output)]
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {e}")]

    elif name == "list_properties":
        min_score = arguments.get("min_score", 0)
        suburb = arguments.get("suburb")

        properties = list_props(min_score=min_score)

        if suburb:
            properties = [p for p in properties if suburb.lower() in p["suburb"].lower()]

        if properties:
            result = f"Found {len(properties)} properties:\n\n"
            for p in properties[:20]:
                result += f"- [{p['score']}/100] {p['address']}\n"
                result += f"  Suburb: {p['suburb']}, ID: {p['id']}\n"
        else:
            result = "No properties found matching criteria."

        return [TextContent(type="text", text=result)]

    elif name == "get_property_report":
        property_id = arguments.get("property_id")
        if not property_id:
            return [TextContent(type="text", text="Error: property_id is required")]

        property_path = get_property_path(property_id)
        if not property_path:
            return [TextContent(type="text", text=f"Property {property_id} not found")]

        report_path = property_path / "report.md"
        if not report_path.exists():
            return [TextContent(type="text", text=f"Report not found for property {property_id}")]

        with open(report_path, "r", encoding="utf-8") as f:
            report = f.read()

        return [TextContent(type="text", text=report)]

    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    """Run the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
