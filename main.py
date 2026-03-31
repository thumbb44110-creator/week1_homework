#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Week 1: AQI 監測與空間分析主程式
Week 1: AQI Monitoring & Spatial Analysis Main Program

功能：
- 串接環境部 AQI API 獲取即時資料
- 建立互動式地圖顯示 AQI 分布
- 計算各測站到台北車站的距離
- 生成統計圖表與報告

作者: [您的姓名]
建立時間: 2026-03-31
"""

import os
import sys
import pandas as pd
from datetime import datetime
import traceback

# 添加 src 目錄到 Python 路徑
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from api_client import AQIClient
from spatial_analysis import SpatialAnalyzer
from visualization import AQIVisualizer

class AQIMonitor:
    """AQI 監測主類別"""
    
    def __init__(self):
        """初始化 AQI 監測器"""
        self.api_client = AQIClient()
        self.spatial_analyzer = SpatialAnalyzer()
        self.visualizer = AQIVisualizer()
        
        # 輸出目錄
        self.output_dir = "outputs"
        os.makedirs(self.output_dir, exist_ok=True)
        
        print("AQI 監測系統初始化完成")
        print("=" * 50)
    
    def run_complete_analysis(self):
        """執行完整分析流程"""
        try:
            print("開始執行完整 AQI 分析...")
            
            # 步驟 1: 獲取 AQI 資料
            print("\n步驟 1: 獲取即時 AQI 資料")
            df_raw = self.api_client.fetch_aqi_data()
            
            # 步驟 2: 清理資料
            print("\n步驟 2: 清理與驗證資料")
            df_clean = self.api_client.clean_aqi_data(df_raw)
            df_valid = self.spatial_analyzer.validate_coordinates(df_clean)
            
            # 步驟 3: 空間分析
            print("\n步驟 3: 空間距離計算")
            df_with_distance = self.spatial_analyzer.calculate_distances_to_taipei(df_valid)
            df_classified = self.spatial_analyzer.classify_by_distance(df_with_distance)
            
            # 步驟 4: 視覺化
            print("\n步驟 4: 建立視覺化圖表")
            self.create_visualizations(df_classified)
            
            # 步驟 5: 生成報告
            print("\n步驟 5: 生成分析報告")
            self.generate_report(df_classified)
            
            # 步驟 6: 匯出結果
            print("\n步驟 6: 匯出分析結果")
            self.export_results(df_classified)
            
            print("\n完整分析執行成功！")
            self.print_summary(df_classified)
            
            return df_classified
            
        except Exception as e:
            print(f"\n分析執行失敗: {e}")
            print("錯誤詳情:")
            traceback.print_exc()
            return None
    
    def create_visualizations(self, df: pd.DataFrame):
        """建立視覺化圖表"""
        try:
            # 建立 AQI 互動式地圖
            map_path = os.path.join(self.output_dir, "aqi_interactive_map.html")
            self.visualizer.create_aqi_map(df, map_path)
            
            # 建立 AQI 熱力圖
            heatmap_path = os.path.join(self.output_dir, "aqi_heatmap.html")
            self.visualizer.create_heatmap(df, heatmap_path)
            
            # 建立統計圖表
            charts_dir = os.path.join(self.output_dir, "charts")
            self.visualizer.create_statistics_charts(df, charts_dir)
            
            print("視覺化圖表建立完成")
            
        except Exception as e:
            print(f"視覺化建立失敗: {e}")
    
    def generate_report(self, df: pd.DataFrame):
        """生成分析報告"""
        try:
            report_path = os.path.join(self.output_dir, "aqi_analysis_report.md")
            
            # 獲取統計資訊
            aqi_stats = self.api_client.get_aqi_statistics(df)
            distance_stats = self.spatial_analyzer.get_distance_statistics(df)
            
            # 生成報告內容
            report_content = f"""# AQI 監測與空間分析報告

## 📊 分析概要

**分析時間**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**資料來源**: 環境部 AQI API
**有效測站數**: {len(df)}

## 🌍 AQI 統計分析

### 基本統計
- **平均 AQI**: {aqi_stats.get('平均 AQI', 'N/A'):.2f}
- **最高 AQI**: {aqi_stats.get('最高 AQI', 'N/A'):.2f}
- **最低 AQI**: {aqi_stats.get('最低 AQI', 'N/A'):.2f}
- **AQI 標準差**: {aqi_stats.get('AQI 標準差', 'N/A'):.2f}

### AQI 分級分布
- **良好 (0-50)**: {aqi_stats.get('良好 (0-50)', 0)} 個測站
- **普通 (51-100)**: {aqi_stats.get('普通 (51-100)', 0)} 個測站
- **不健康 (101+)**: {aqi_stats.get('不健康 (101+)', 0)} 個測站

## 📏 距離統計分析

### 基本統計
- **平均距離**: {distance_stats.get('平均距離', 'N/A'):.2f} 公里
- **最遠距離**: {distance_stats.get('最遠距離', 'N/A'):.2f} 公里
- **最近距離**: {distance_stats.get('最近距離', 'N/A'):.2f} 公里
- **距離中位數**: {distance_stats.get('距離中位數', 'N/A'):.2f} 公里

### 極值測站
- **最近測站**: {distance_stats.get('最近測站', 'N/A')}
- **最遠測站**: {distance_stats.get('最遠測站', 'N/A')}

## 🗺️ 視覺化輸出

### 互動式地圖
- **AQI 分布地圖**: `aqi_interactive_map.html`
- **AQI 熱力圖**: `aqi_heatmap.html`

### 統計圖表
- **AQI 分級分布圖**: `charts/aqi_distribution.png`
- **縣市 AQI 比較圖**: `charts/county_aqi_comparison.png`
- **距離分析圖**: `charts/distance_analysis.png`

## 📋 資料檔案

### 原始資料
- **完整測站資料**: `aqi_data.csv`
- **距離計算結果**: `station_distances.csv`

## 🔍 分析結論

1. **空氣品質概況**: 根據 AQI 分級分布，評估整體空氣品質狀況
2. **空間分布特徵**: 分析不同地區的 AQI 差異
3. **距離關係**: 探討測站距離與 AQI 的關聯性

---
*報告由 AQI 監測系統自動生成*
"""
            
            # 寫入檔案
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(report_content)
            
            print(f"分析報告已生成: {report_path}")
            
        except Exception as e:
            print(f"報告生成失敗: {e}")
    
    def export_results(self, df: pd.DataFrame):
        """匯出分析結果"""
        try:
            # 匯出完整 AQI 資料
            aqi_data_path = os.path.join(self.output_dir, "aqi_data.csv")
            df.to_csv(aqi_data_path, index=False, encoding='utf-8-sig')
            
            # 匯出距離計算結果
            distance_path = os.path.join(self.output_dir, "station_distances.csv")
            self.spatial_analyzer.export_distance_results(df, distance_path)
            
            print("資料匯出完成")
            
        except Exception as e:
            print(f"資料匯出失敗: {e}")
    
    def print_summary(self, df: pd.DataFrame):
        """印出分析摘要"""
        print("\n" + "=" * 60)
        print("AQI 監測分析摘要")
        print("=" * 60)
        
        # 基本統計
        aqi_stats = self.api_client.get_aqi_statistics(df)
        distance_stats = self.spatial_analyzer.get_distance_statistics(df)
        
        print(f"有效測站數: {len(df)}")
        print(f"平均 AQI: {aqi_stats.get('平均 AQI', 0):.1f}")
        print(f"平均距離: {distance_stats.get('平均距離', 0):.1f} 公里")
        
        # AQI 分級
        good = aqi_stats.get('良好 (0-50)', 0)
        moderate = aqi_stats.get('普通 (51-100)', 0)
        unhealthy = aqi_stats.get('不健康 (101+)', 0)
        
        print(f"良好測站: {good} 個 ({good/len(df)*100:.1f}%)")
        print(f"普通測站: {moderate} 個 ({moderate/len(df)*100:.1f}%)")
        print(f"不健康測站: {unhealthy} 個 ({unhealthy/len(df)*100:.1f}%)")
        
        print("=" * 60)
        print("輸出檔案位置:")
        print(f"   互動式地圖: outputs/aqi_interactive_map.html")
        print(f"   分析報告: outputs/aqi_analysis_report.md")
        print(f"   測站資料: outputs/aqi_data.csv")
        print(f"   距離資料: outputs/station_distances.csv")
        print("=" * 60)


def main():
    """主程式入口"""
    print("Week 1: AQI 監測與空間分析系統")
    print("=" * 60)
    
    try:
        # 建立 AQI 監測器
        monitor = AQIMonitor()
        
        # 執行完整分析
        result_df = monitor.run_complete_analysis()
        
        if result_df is not None:
            print("\n程式執行成功！")
            print("請查看 outputs 目錄中的分析結果。")
        else:
            print("\n程式執行失敗！")
            return 1
        
    except KeyboardInterrupt:
        print("\n\n使用者中斷程式執行")
        return 1
    
    except Exception as e:
        print(f"\n程式執行發生未預期錯誤: {e}")
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
