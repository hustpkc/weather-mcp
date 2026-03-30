# Weather Query MCP Tool

一个用于查询天气信息的 Model Context Protocol (MCP) 工具，支持获取当前天气和未来天气预报。

## 功能特性

- 获取指定城市的当前天气信息
- 获取指定城市的天气预报（1-7天）
- 支持摄氏度/华氏度切换
- 支持多个天气数据源（OpenWeatherMap、WeatherAPI）

## 安装

### 1. 克隆仓库

```bash
git clone https://github.com/qoder/weather-mcp.git
cd weather-mcp
```

### 2. 安装依赖

```bash
pip install -r scripts/requirements.txt
```

### 3. 配置 API 密钥

设置环境变量：

```bash
export WEATHER_API_KEY="your_api_key_here"
```

可选配置：

```bash
export WEATHER_API_PROVIDER="openweathermap"  # 或 "weatherapi"
export DEFAULT_UNIT="celsius"  # 或 "fahrenheit"
```

## 使用方法

### 启动服务器

```bash
python3 scripts/weather_server.py
```

### MCP 工具调用

#### 获取当前天气

```json
{
  "tool": "get_current_weather",
  "arguments": {
    "city": "北京",
    "unit": "celsius"
  }
}
```

#### 获取天气预报

```json
{
  "tool": "get_weather_forecast",
  "arguments": {
    "city": "上海",
    "days": 5,
    "unit": "celsius"
  }
}
```

## 响应格式

### 当前天气响应

```json
{
  "success": true,
  "data": {
    "city": "北京",
    "country": "CN",
    "temperature": 25,
    "feels_like": 27,
    "unit": "celsius",
    "condition": "晴朗",
    "description": "clear sky",
    "humidity": 45,
    "wind_speed": 10,
    "pressure": 1013,
    "visibility": 10,
    "updated_at": "2026-03-30T10:00:00Z"
  }
}
```

### 天气预报响应

```json
{
  "success": true,
  "data": {
    "city": "上海",
    "country": "CN",
    "unit": "celsius",
    "forecast": [
      {
        "date": "2026-03-30",
        "temp_min": 18,
        "temp_max": 26,
        "temp_avg": 22,
        "condition": "多云",
        "description": "partly cloudy"
      }
    ]
  }
}
```

## 获取 API 密钥

### OpenWeatherMap

1. 访问 [OpenWeatherMap](https://openweathermap.org/)
2. 注册账号
3. 在 API Keys 页面生成新的 API 密钥
4. 免费套餐支持每分钟 60 次调用

### WeatherAPI

1. 访问 [WeatherAPI](https://www.weatherapi.com/)
2. 注册账号
3. 在控制面板获取 API 密钥
4. 免费套餐支持每月 100 万次调用

## 许可证

MIT License
