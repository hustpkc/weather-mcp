---
name: weather-mcp
description: Query weather information for cities worldwide. Use when the user asks about weather, temperature, forecasts, or climate conditions for any location.
---

# Weather Query MCP Tool

## Overview

This skill provides weather information retrieval capabilities through a Model Context Protocol (MCP) tool. It supports querying current weather conditions and forecasts for cities worldwide.

## Supported Operations

### 1. Get Current Weather

Retrieve current weather conditions for a specified city.

**Parameters:**
- `city` (required): City name (e.g., "Beijing", "Shanghai", "New York")
- `unit` (optional): Temperature unit - "celsius" or "fahrenheit" (default: "celsius")

**Example Usage:**
```json
{
  "city": "Beijing",
  "unit": "celsius"
}
```

**Returns:**
- City name
- Current temperature
- Weather condition (sunny, cloudy, rainy, etc.)
- Humidity percentage
- Wind speed
- Last updated timestamp

### 2. Get Weather Forecast

Retrieve weather forecast for the next few days.

**Parameters:**
- `city` (required): City name
- `days` (optional): Number of days for forecast (1-7, default: 3)
- `unit` (optional): Temperature unit (default: "celsius")

**Example Usage:**
```json
{
  "city": "Shanghai",
  "days": 5,
  "unit": "celsius"
}
```

## Implementation

The MCP tool is implemented as a Python-based server that:
1. Accepts weather queries via MCP protocol
2. Fetches data from a weather API (OpenWeatherMap, WeatherAPI, etc.)
3. Returns structured weather information

## Configuration

Required environment variables:
- `WEATHER_API_KEY`: API key for the weather service

Optional environment variables:
- `WEATHER_API_PROVIDER`: API provider ("openweathermap" or "weatherapi", default: "openweathermap")
- `DEFAULT_UNIT`: Default temperature unit ("celsius" or "fahrenheit")

## Error Handling

The tool handles common error scenarios:
- Invalid city names
- API authentication failures
- Network connectivity issues
- Rate limiting

## Response Format

All responses follow a standard JSON structure:
```json
{
  "success": true,
  "data": {
    "city": "Beijing",
    "temperature": 25,
    "unit": "celsius",
    "condition": "sunny",
    "humidity": 45,
    "windSpeed": 10,
    "updatedAt": "2026-03-30T10:00:00Z"
  }
}
```
