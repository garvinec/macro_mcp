import logging
from typing import Any, Dict, Optional
import httpx
from mcp.server.fastmcp import FastMCP


mcp = FastMCP("macro")

# Constants
NUTRITIONIX_API_BASE = "https://trackapi.nutritionix.com"
APP_ID = "your-app-id"
APP_KEY = "your-app-key"


async def search_product_options(product_query: str) -> Optional[Dict[str, Any]]:
    """
    Search for product options using the instant endpoint and return available branded items.

    Args:
        product_query: The product name or identifier to search for

    Returns:
        Dictionary containing search results with multiple options, or None if not found
    """
    async with httpx.AsyncClient() as client:
        try:
            # Use instant-endpoint to get branded items
            instant_response = await client.get(
                f"{NUTRITIONIX_API_BASE}/v2/search/instant",
                params={"query": product_query},
                headers={
                    "x-app-id": APP_ID,
                    "x-app-key": APP_KEY,
                    "Content-Type": "application/json"
                }
            )

            if instant_response.status_code != 200:
                logging.info(
                    f"Instant endpoint error: {instant_response.status_code}")
                return None

            instant_data = instant_response.json()

            # Extract branded items from the response
            branded_items = []
            if "branded" in instant_data and instant_data["branded"]:
                for item in instant_data["branded"]:
                    if "nix_item_id" in item and "food_name" in item:
                        branded_items.append({
                            "food_name": item["food_name"],
                            "brand_name": item.get("brand_name", ""),
                            "nix_item_id": item["nix_item_id"],
                            # Keep for reference
                            "nix_brand_id": item.get("nix_brand_id", "")
                        })

            if not branded_items:
                logging.info(
                    "No branded items found in instant endpoint response")
                return None

            return {
                "query": product_query,
                "options": branded_items,
                "total_count": len(branded_items)
            }

        except httpx.RequestError as e:
            logging.info(f"Request error: {e}")
            return None
        except Exception as e:
            logging.info(f"Unexpected error: {e}")
            return None


async def get_product_nutrition_info(nix_item_id: str) -> Optional[Dict[str, Any]]:
    """
    Fetch nutrition information for a specific product using its nix_item_id.

    Args:
        nix_item_id: The specific nix_item_id of the product

    Returns:
        Dictionary containing nutrition information, or None if not found
    """
    async with httpx.AsyncClient() as client:
        try:
            # Use search-item-endpoint to get nutrition information
            search_response = await client.get(
                f"{NUTRITIONIX_API_BASE}/v2/search/item",
                params={"nix_item_id": nix_item_id},
                headers={
                    "x-app-id": APP_ID,
                    "x-app-key": APP_KEY,
                    "Content-Type": "application/json"
                }
            )

            if search_response.status_code != 200:
                logging.info(
                    f"Search item endpoint error: {search_response.status_code}")
                return None

            nutrition_data = search_response.json()

            # Extract relevant nutrition information
            if "foods" in nutrition_data and nutrition_data["foods"]:
                food_item = nutrition_data["foods"][0]

                return {
                    "product_name": food_item.get("food_name", ""),
                    "brand_name": food_item.get("brand_name", ""),
                    "serving_unit": food_item.get("serving_unit", ""),
                    "serving_weight_grams": food_item.get("serving_weight_grams", 0),
                    "calories": food_item.get("nf_calories", 0),
                    "protein": food_item.get("nf_protein", 0),
                    "fat": food_item.get("nf_total_fat", 0),
                    "carbohydrates": food_item.get("nf_total_carbohydrate", 0),
                    "fiber": food_item.get("nf_dietary_fiber", 0),
                    "sugars": food_item.get("nf_sugars", 0),
                    "sodium": food_item.get("nf_sodium", 0),
                    "cholesterol": food_item.get("nf_cholesterol", 0),
                    "saturated_fat": food_item.get("nf_saturated_fat", 0),
                    "nix_item_id": nix_item_id
                }

            return None

        except httpx.RequestError as e:
            logging.info(f"Request error: {e}")
            return None
        except Exception as e:
            logging.info(f"Unexpected error: {e}")
            return None


@mcp.tool()
async def search_food_options(product_name: str) -> str:
    """
    Search for food product options and return a list of available branded items.
    Use this when you need to clarify which specific product the user wants.

    Args:
        product_name: The name of the product to search for

    Returns:
        JSON string containing available food options with their names and IDs
    """
    result = await search_product_options(product_name)

    if result is None:
        return "No food products found for the specified search term."

    import json
    return json.dumps(result, indent=2)


@mcp.tool()
async def get_nutrition_by_id(nix_item_id: str) -> str:
    """
    Get nutrition information for a specific food product using its nix_item_id.
    Use this after the user has selected a specific product from search results.

    Args:
        nix_item_id: The nix_item_id of the specific product

    Returns:
        JSON string containing detailed nutrition information
    """
    result = await get_product_nutrition_info(nix_item_id)

    if result is None:
        return "No nutrition information found for the specified product ID."

    import json
    return json.dumps(result, indent=2)


@mcp.tool()
async def get_nutrition_info(product_name: str) -> str:
    """
    Get nutrition information for a food product. If multiple options are found,
    this will return the first available option. For better user experience,
    consider using search_food_options first to let the user choose.

    Args:
        product_name: The name of the product to search for

    Returns:
        JSON string containing nutrition information
    """
    # First search for options
    options_result = await search_product_options(product_name)

    if options_result is None:
        return "No food products found for the specified search term."

    # If only one option, use it directly
    if options_result["total_count"] == 1:
        nix_item_id = options_result["options"][0]["nix_item_id"]
        return await get_nutrition_by_id(nix_item_id)

    # If multiple options, return the list for user to choose
    import json
    return f"Multiple products found. Please use search_food_options to see all options, then use get_nutrition_by_id with the specific nix_item_id.\n\nAvailable options:\n{json.dumps(options_result, indent=2)}"

if __name__ == "__main__":
    # Initialize and run the server
    mcp.run(transport='stdio')
