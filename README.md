# Week 1: AQI 監測與空間分析

## 專案概述 / Project Overview

本專案透過 Python 串接環境部 API，建立即時空氣品質監測系統，並進行空間分析與視覺化展示。

This project builds a real-time air quality monitoring system by integrating with the MOENV API, performing spatial analysis and visualization.

## 功能特色 / Features

- 🌍 **即時資料擷取**: 串接環境部 AQI API 獲取全台測站資料
- 🗺️ **互動式地圖**: 使用 Folium 建立互動式 AQI 分布地圖
- 📊 **空間分級**: AQI 數值顏色分級顯示 (綠/黃/紅)
- 📏 **距離計算**: 計算各測站到台北車站的距離
- 💾 **資料輸出**: 結果匯出為 CSV 格式

## 專案結構 / Project Structure

```
week1_homework/
├── .env                    # 環境變數 (API 金鑰)
├── .gitignore             # Git 忽略規則
├── requirements.txt       # 套件依賴
├── README.md              # 專案說明
├── main.py                # 主程式
├── data/                  # 資料夾
├── outputs/               # 輸出夾
└── src/                   # 模組夾
    ├── api_client.py      # API 客戶端
    ├── spatial_analysis.py # 空間分析
    └── visualization.py   # 視覺化
```

## 安裝與使用 / Installation & Usage

### 1. 環境設定 / Environment Setup

```bash
# 建立虛擬環境 / Create virtual environment
python -m venv aqi-env

# 啟動虛擬環境 / Activate virtual environment
# Windows:
aqi-env\Scripts\activate
# macOS/Linux:
source aqi-env/bin/activate

# 安裝依賴套件 / Install dependencies
pip install -r requirements.txt
```

### 2. 設定 API 金鑰 / Configure API Key

在 `.env` 檔案中設定您的環境部 API 金鑰：
In the `.env` file, set your MOENV API key:

```
MOENV_API_KEY=your_actual_key_here
```

### 3. 執行程式 / Run the Program

```bash
python main.py
```

## 輸出結果 / Output

- 📄 **互動式地圖**: `outputs/aqi_map.html`
- 📊 **距離分析**: `outputs/station_distances.csv`
- 📋 **測站資料**: `outputs/aqi_data.csv`

## 技術規格 / Technical Specifications

- **API 端點**: 環境部 aqx_p_432
- **坐標系統**: WGS84 (EPSG:4326)
- **距離計算**: Haversine 公式
- **基準點**: 台北車站 (25.0478, 121.5170)

## AQI 分級標準 / AQI Classification

| AQI 範圍 | 顏色 | 等級 |
|----------|------|------|
| 0-50 | 🟢 綠色 | 良好 |
| 51-100 | 🟡 黃色 | 普通 |
| 101+ | 🔴 紅色 | 不良 |

## 開發資訊 / Development Info

- **開發者**: [您的姓名]
- **建立時間**: 2026-03-31
- **Python 版本**: 3.8+
- **授權**: MIT License

## 學習目標 / Learning Objectives

- ✅ API 串接與資料處理
- ✅ 地理空間視覺化
- ✅ 空間距離計算
- ✅ 版本控制與專案管理
