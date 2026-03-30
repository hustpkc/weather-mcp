#!/usr/bin/env python3
"""
Weather Query MCP Server

A Model Context Protocol server that provides weather information retrieval.
Supports current weather and forecast queries for cities worldwide.
"""

import os
import sys
import json
import asyncio
import aiohttp
from datetime import datetime
from typing import Optional
from urllib.parse import quote

# MCP protocol imports
from mcp.server import Server
from mcp.types import Tool, TextContent

# Configuration
API_KEY = os.environ.get("WEATHER_API_KEY", "")
API_PROVIDER = os.environ.get("WEATHER_API_PROVIDER", "openweathermap")
DEFAULT_UNIT = os.environ.get("DEFAULT_UNIT", "celsius")

# API endpoints
OPENWEATHERMAP_BASE = "https://api.openweathermap.org/data/2.5"
WEATHERAPI_BASE = "http://api.weatherapi.com/v1"


class WeatherService:
    """Service for fetching weather data from various APIs."""

    def __init__(self, api_key: str, provider: str = "openweathermap"):
        self.api_key = api_key
        self.provider = provider

    async def get_current_weather(self, city: str, unit: str = "celsius") -> dict:
        """Fetch current weather for a city."""
        if self.provider == "openweathermap":
            return await self._get_openweathermap_current(city, unit)
        elif self.provider == "weatherapi":
            return await self._get_weatherapi_current(city, unit)
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    async def get_forecast(self, city: str, days: int = 3, unit: str = "celsius") -> dict:
        """Fetch weather forecast for a city."""
        if self.provider == "openweathermap":
            return await self._get_openweathermap_forecast(city, days, unit)
        elif self.provider == "weatherapi":
            return await self._get_weatherapi_forecast(city, days, unit)
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    async def _get_openweathermap_current(self, city: str, unit: str) -> dict:
        """Fetch current weather from OpenWeatherMap."""
        units = "metric" if unit == "celsius" else "imperial"
        url = f"{OPENWEATHERMAP_BASE}/weather"
        params = {
            "q": city,
            "appid": self.api_key,
            "units": units
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 404:
                    raise ValueError(f"City not found: {city}")
                elif response.status != 200:
                    raise RuntimeError(f"API error: {response.status}")

                data = await response.json()

                return {
                    "city": data["name"],
                    "country": data["sys"]["country"],
                    "temperature": data["main"]["temp"],
                    "feels_like": data["main"]["feels_like"],
                    "unit": unit,
                    "condition": data["weather"][0]["main"],
                    "description": data["weather"][0]["description"],
                    "humidity": data["main"]["humidity"],
                    "wind_speed": data["wind"]["speed"],
                    "pressure": data["main"]["pressure"],
                    "visibility": data.get("visibility", 0) / 1000,  # Convert to km
                    "updated_at": datetime.utcnow().isoformat() + "Z"
                }

    async def _get_openweathermap_forecast(self, city: str, days: int, unit: str) -> dict:
        """Fetch forecast from OpenWeatherMap."""
        units = "metric" if unit == "celsius" else "imperial"
        url = f"{OPENWEATHERMAP_BASE}/forecast"
        params = {
            "q": city,
            "appid": self.api_key,
            "units": units,
            "cnt": min(days * 8, 40)  # 3-hour intervals, max 5 days
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 404:
                    raise ValueError(f"City not found: {city}")
                elif response.status != 200:
                    raise RuntimeError(f"API error: {response.status}")

                data = await response.json()

                # Group by day
                daily_forecasts = []
                current_date = None
                day_data = []

                for item in data["list"]:
                    date = item["dt_txt"].split()[0]
                    if date != current_date:
                        if day_data:
                            daily_forecasts.append(self._aggregate_day_data(day_data, current_date))
                        current_date = date
                        day_data = []
                    day_data.append(item)

                if day_data and len(daily_forecasts) < days:
                    daily_forecasts.append(self._aggregate_day_data(day_data, current_date))

                return {
                    "city": data["city"]["name"],
                    "country": data["city"]["country"],
                    "unit": unit,
                    "forecast": daily_forecasts[:days]
                }

    def _aggregate_day_data(self, items: list, date: str) -> dict:
        """Aggregate 3-hour interval data into daily summary."""
        temps = [item["main"]["temp"] for item in items]
        conditions = [item["weather"][0]["main"] for item in items]
        most_common_condition = max(set(conditions), key=conditions.count)

        return {
            "date": date,
            "temp_min": min(temps),
            "temp_max": max(temps),
            "temp_avg": sum(temps) / len(temps),
            "condition": most_common_condition,
            "description": items[0]["weather"][0]["description"]
        }

    async def _get_weatherapi_current(self, city: str, unit: str) -> dict:
        """Fetch current weather from WeatherAPI."""
        url = f"{WEATHERAPI_BASE}/current.json"
        params = {
            "key": self.api_key,
            "q": city,
            "aqi": "no"
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 400:
                    data = await response.json()
                    raise ValueError(f"City not found: {city}")
                elif response.status != 200:
                    raise RuntimeError(f"API error: {response.status}")

                data = await response.json()
                current = data["current"]

                temp = current["temp_c"] if unit == "celsius" else current["temp_f"]
                feels_like = current["feelslike_c"] if unit == "celsius" else current["feelslike_f"]

                return {
                    "city": data["location"]["name"],
                    "country": data["location"]["country"],
                    "temperature": temp,
                    "feels_like": feels_like,
                    "unit": unit,
                    "condition": current["condition"]["text"],
                    "description": current["condition"]["text"],
                    "humidity": current["humidity"],
                    "wind_speed": current["wind_kph"] if unit == "celsius" else current["wind_mph"],
                    "pressure": current["pressure_mb"],
                    "visibility": current["vis_km"] if unit == "celsius" else current["vis_miles"],
                    "updated_at": datetime.utcnow().isoformat() + "Z"
                }

    async def _get_weatherapi_forecast(self, city: str, days: int, unit: str) -> dict:
        """Fetch forecast from WeatherAPI."""
        url = f"{WEATHERAPI_BASE}/forecast.json"
        params = {
            "key": self.api_key,
            "q": city,
            "days": days,
            "aqi": "no"
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 400:
                    data = await response.json()
                    raise ValueError(f"City not found: {city}")
                elif response.status != 200:
                    raise RuntimeError(f"API error: {response.status}")

                data = await response.json()
                forecast_days = data["forecast"]["forecastday"]

                daily_forecasts = []
                for day in forecast_days:
                    day_data = day["day"]
                    temp_min = day_data["mintemp_c"] if unit == "celsius" else day_data["mintemp_f"]
                    temp_max = day_data["maxtemp_c"] if unit == "celsius" else day_data["maxtemp_f"]
                    temp_avg = day_data["avgtemp_c"] if unit == "celsius" else day_data["avgtemp_f"]

                    daily_forecasts.append({
                        "date": day["date"],
                        "temp_min": temp_min,
                        "temp_max": temp_max,
                        "temp_avg": temp_avg,
                        "condition": day_data["condition"]["text"],
                        "description": day_data["condition"]["text"]
                    })

                return {
                    "city": data["location"]["name"],
                    "country": data["location"]["country"],
                    "unit": unit,
                    "forecast": daily_forecasts
                }


# Create MCP server
app = Server("weather-mcp")
weather_service: Optional[WeatherService] = None


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available weather tools."""
    return [
        Tool(
            name="get_current_weather",
            description="Get current weather conditions for a city",
            inputSchema={
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name (e.g., 'Beijing', 'Shanghai', 'New York')"
                    },
                    "unit": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "Temperature unit",
                        "default": "celsius"
                    }
                },
                "required": ["city"]
            }
        ),
        Tool(
            name="get_weather_forecast",
            description="Get weather forecast for a city",
            inputSchema={
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name"
                    },
                    "days": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 7,
                        "description": "Number of days for forecast",
                        "default": 3
                    },
                    "unit": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "Temperature unit",
                        "default": "celsius"
                    }
                },
                "required": ["city"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls."""
    global weather_service

    if not weather_service:
        if not API_KEY:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "success": False,
                    "error": "Weather API key not configured. Set WEATHER_API_KEY environment variable."
                }, ensure_ascii=False)
            )]
        weather_service = WeatherService(API_KEY, API_PROVIDER)

    try:
        if name == "get_current_weather":
            city = arguments["city"]
            unit = arguments.get("unit", DEFAULT_UNIT)
            result = await weather_service.get_current_weather(city, unit)
            return [TextContent(
                type="text",
                text=json.dumps({"success": True, "data": result}, ensure_ascii=False, indent=2)
            )]

        elif name == "get_weather_forecast":
            city = arguments["city"]
            days = arguments.get("days", 3)
            unit = arguments.get("unit", DEFAULT_UNIT)
            result = await weather_service.get_forecast(city, days, unit)
            return [TextContent(
                type="text",
                text=json.dumps({"success": True, "data": result}, ensure_ascii=False, indent=2)
            )]

        else:
            return [TextContent(
                type="text",
                text=json.dumps({"success": False, "error": f"Unknown tool: {name}"}, ensure_ascii=False)
            )]

    except ValueError as e:
        return [TextContent(
            type="text",
            text=json.dumps({"success": False, "error": str(e)}, ensure_ascii=False)
        )]
    except Exception as e:
        return [TextContent(
            type="text",
            text=json.dumps({"success": False, "error": f"Internal error: {str(e)}"}, ensure_ascii=False)
        )]


async def main():
    """Main entry point."""
    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
