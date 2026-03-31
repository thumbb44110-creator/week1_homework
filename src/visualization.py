#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
視覺化模組
Visualization Module

功能：
- Folium 互動式地圖建立
- AQI 分級顏色顯示
- 資訊視窗設定
- 地圖儲存與輸出
"""

import pandas as pd
import folium
from folium import plugins
import branca.colormap as cm
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Optional
import os

class AQIVisualizer:
    """AQI 視覺化器類別"""
    
    def __init__(self):
        """初始化視覺化器"""
        # AQI 分級標準
        self.aqi_categories = {
            '良好': {'min': 0, 'max': 50, 'color': '#00e400', 'description': '空氣品質良好'},
            '普通': {'min': 51, 'max': 100, 'color': '#ffff00', 'description': '空氣品質普通'},
            '不健康': {'min': 101, 'max': 500, 'color': '#ff0000', 'description': '空氣品質不健康'}
        }
        
        # 台灣中心座標
        self.taiwan_center = [23.8, 121.0]
        
        # 台北車站座標
        self.taipei_station = [25.0478, 121.5170]
    
    def get_aqi_color(self, aqi_value: float) -> str:
        """
        根據 AQI 數值獲取對應顏色
        
        Args:
            aqi_value: AQI 數值
            
        Returns:
            str: 顏色代碼
        """
        if pd.isna(aqi_value):
            return '#808080'  # 灰色表示無資料
        
        for category, info in self.aqi_categories.items():
            if info['min'] <= aqi_value <= info['max']:
                return info['color']
        
        return '#ff0000'  # 預設紅色
    
    def get_aqi_category(self, aqi_value: float) -> str:
        """
        根據 AQI 數值獲取分類
        
        Args:
            aqi_value: AQI 數值
            
        Returns:
            str: AQI 分類
        """
        if pd.isna(aqi_value):
            return '無資料'
        
        for category, info in self.aqi_categories.items():
            if info['min'] <= aqi_value <= info['max']:
                return category
        
        return '不健康'
    
    def create_popup_content(self, row: pd.Series) -> str:
        """
        建立彈出視窗內容
        
        Args:
            row: 測站資料列
            
        Returns:
            str: HTML 格式的彈出視窗內容
        """
        # 基本資訊
        content = f"""
        <div style='font-family: Arial, sans-serif; width: 200px;'>
            <h4 style='margin: 0; color: #333;'>{row.get('sitename', '未知測站')}</h4>
            <p style='margin: 5px 0; color: #666;'>{row.get('county', '未知縣市')}</p>
        """
        
        # AQI 資訊
        if 'aqi' in row and not pd.isna(row['aqi']):
            aqi = row['aqi']
            color = self.get_aqi_color(aqi)
            category = self.get_aqi_category(aqi)
            
            content += f"""
            <div style='background-color: {color}; color: white; padding: 5px; 
                        border-radius: 3px; text-align: center; margin: 5px 0;'>
                <strong>AQI: {int(aqi)}</strong><br>
                <small>{category}</small>
            </div>
            """
        
        # 距離資訊
        if 'distance_to_taipei' in row and not pd.isna(row['distance_to_taipei']):
            distance = row['distance_to_taipei']
            content += f"""
            <p style='margin: 5px 0;'>
                <strong>距離台北車站:</strong><br>
                {distance:.2f} 公里
            </p>
            """
        
        # 座標資訊
        if 'lat' in row and 'lon' in row:
            content += f"""
            <p style='margin: 5px 0; font-size: 12px; color: #888;'>
                座標: ({row['lat']:.4f}, {row['lon']:.4f})
            </p>
            """
        
        content += "</div>"
        return content
    
    def create_aqi_map(self, df: pd.DataFrame, save_path: Optional[str] = None) -> folium.Map:
        """
        建立 AQI 互動式地圖
        
        Args:
            df: 包含 AQI 資料的 DataFrame
            save_path: 地圖儲存路徑（可選）
            
        Returns:
            folium.Map: 互動式地圖物件
        """
        print("正在建立 AQI 互動式地圖...")
        
        # 檢查必要欄位
        required_columns = ['sitename', 'lat', 'lon']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            raise ValueError(f"DataFrame 缺少必要欄位: {missing_columns}")
        
        # 建立地圖
        m = folium.Map(
            location=self.taiwan_center,
            zoom_start=7,
            tiles='OpenStreetMap'
        )
        
        # 添加圖例
        self._add_legend(m)
        
        # 添加台北車站標記
        folium.Marker(
            location=self.taipei_station,
            popup='台北車站<br>距離計算基準點',
            icon=folium.Icon(color='blue', icon='star', prefix='fa'),
            tooltip='台北車站'
        ).add_to(m)
        
        # 添加測站標記
        for idx, row in df.iterrows():
            try:
                # 檢查座標有效性
                if pd.isna(row['lat']) or pd.isna(row['lon']):
                    continue
                
                lat = float(row['lat'])
                lon = float(row['lon'])
                
                # 獲取 AQI 顏色
                if 'aqi' in row and not pd.isna(row['aqi']):
                    color = self.get_aqi_color(row['aqi'])
                    icon_color = self._get_folium_icon_color(row['aqi'])
                else:
                    color = '#808080'
                    icon_color = 'gray'
                
                # 建立彈出視窗內容
                popup_content = self.create_popup_content(row)
                
                # 添加標記
                folium.CircleMarker(
                    location=[lat, lon],
                    radius=8,
                    popup=folium.Popup(popup_content, max_width=300),
                    tooltip=f"{row.get('sitename', '未知測站')}",
                    color='black',
                    weight=1,
                    fillColor=color,
                    fillOpacity=0.8,
                ).add_to(m)
                
            except (ValueError, TypeError) as e:
                print(f"跳過無效座標 (第 {idx} 行): {e}")
                continue
        
        # 添加全螢幕按鈕
        plugins.Fullscreen().add_to(m)
        
        # 儲存地圖
        if save_path:
            try:
                m.save(save_path)
                print(f"AQI 地圖已儲存至: {save_path}")
            except Exception as e:
                print(f"儲存地圖失敗: {e}")
        
        print(f"地圖建立完成，包含 {len(df)} 個測站")
        return m
    
    def _add_legend(self, m: folium.Map):
        """添加圖例到地圖"""
        legend_html = '''
        <div style="position: fixed; 
                    top: 10px; right: 10px; width: 150px; height: 120px; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:14px; padding: 10px">
        <h4 style="margin: 0 0 5px 0;">AQI 圖例</h4>
        <div style="display: flex; align-items: center; margin: 3px 0;">
            <div style="width: 20px; height: 15px; background-color: #00e400; margin-right: 5px;"></div>
            <span>良好 (0-50)</span>
        </div>
        <div style="display: flex; align-items: center; margin: 3px 0;">
            <div style="width: 20px; height: 15px; background-color: #ffff00; margin-right: 5px;"></div>
            <span>普通 (51-100)</span>
        </div>
        <div style="display: flex; align-items: center; margin: 3px 0;">
            <div style="width: 20px; height: 15px; background-color: #ff0000; margin-right: 5px;"></div>
            <span>不健康 (101+)</span>
        </div>
        <div style="display: flex; align-items: center; margin: 3px 0;">
            <div style="width: 20px; height: 15px; background-color: #808080; margin-right: 5px;"></div>
            <span>無資料</span>
        </div>
        </div>
        '''
        
        m.get_root().html.add_child(folium.Element(legend_html))
    
    def _get_folium_icon_color(self, aqi_value: float) -> str:
        """獲取 Folium 圖標顏色"""
        if pd.isna(aqi_value):
            return 'gray'
        
        if aqi_value <= 50:
            return 'green'
        elif aqi_value <= 100:
            return 'orange'
        else:
            return 'red'
    
    def create_heatmap(self, df: pd.DataFrame, save_path: Optional[str] = None) -> folium.Map:
        """
        建立 AQI 熱力圖
        
        Args:
            df: 包含 AQI 資料的 DataFrame
            save_path: 熱力圖儲存路徑（可選）
            
        Returns:
            folium.Map: 熱力圖地圖物件
        """
        print("正在建立 AQI 熱力圖...")
        
        # 建立地圖
        m = folium.Map(
            location=self.taiwan_center,
            zoom_start=7,
            tiles='OpenStreetMap'
        )
        
        # 準備熱力圖數據
        heat_data = []
        for idx, row in df.iterrows():
            if 'aqi' in row and not pd.isna(row['aqi']):
                if not pd.isna(row['lat']) and not pd.isna(row['lon']):
                    # 使用 AQI 值作為權重
                    weight = min(row['aqi'] / 100, 1.0)  # 正規化到 0-1
                    heat_data.append([row['lat'], row['lon'], weight])
        
        # 添加熱力圖
        if heat_data:
            plugins.HeatMap(
                heat_data,
                min_opacity=0.4,
                radius=15,
                blur=10,
                gradient={0.4: 'blue', 0.6: 'yellow', 0.8: 'orange', 1.0: 'red'}
            ).add_to(m)
        
        # 儲存熱力圖
        if save_path:
            try:
                m.save(save_path)
                print(f"AQI 熱力圖已儲存至: {save_path}")
            except Exception as e:
                print(f"儲存熱力圖失敗: {e}")
        
        print(f"熱力圖建立完成，使用 {len(heat_data)} 個測站資料")
        return m
    
    def create_statistics_charts(self, df: pd.DataFrame, save_dir: str):
        """
        建立統計圖表
        
        Args:
            df: 包含 AQI 資料的 DataFrame
            save_dir: 圖表儲存目錄
        """
        print("正在建立統計圖表...")
        
        # 確保儲存目錄存在
        os.makedirs(save_dir, exist_ok=True)
        
        # 設定中文字體
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft JhengHei', 'Arial Unicode MS']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 1. AQI 分級分布圖
        if 'aqi' in df.columns:
            self._create_aqi_distribution_chart(df, save_dir)
        
        # 2. 縣市 AQI 比較圖
        if 'county' in df.columns and 'aqi' in df.columns:
            self._create_county_aqi_chart(df, save_dir)
        
        # 3. 距離分布圖
        if 'distance_to_taipei' in df.columns:
            self._create_distance_chart(df, save_dir)
        
        print(f"統計圖表已儲存至: {save_dir}")
    
    def _create_aqi_distribution_chart(self, df: pd.DataFrame, save_dir: str):
        """建立 AQI 分級分布圖"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # AQI 分類
        aqi_categories = df['aqi'].apply(self.get_aqi_category)
        category_counts = aqi_categories.value_counts()
        
        # 繪製長條圖
        colors = [self.aqi_categories.get(cat, {}).get('color', '#808080') 
                 for cat in category_counts.index]
        
        bars = ax.bar(category_counts.index, category_counts.values, color=colors)
        
        # 添加數值標籤
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom')
        
        ax.set_title('AQI 分級分布', fontsize=16, fontweight='bold')
        ax.set_xlabel('AQI 分類', fontsize=12)
        ax.set_ylabel('測站數量', fontsize=12)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f"{save_dir}/aqi_distribution.png", dpi=300, bbox_inches='tight')
        plt.close()
    
    def _create_county_aqi_chart(self, df: pd.DataFrame, save_dir: str):
        """建立縣市 AQI 比較圖"""
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # 計算各縣市平均 AQI
        county_aqi = df.groupby('county')['aqi'].mean().sort_values(ascending=False)
        
        # 繪製水平長條圖
        bars = ax.barh(county_aqi.index, county_aqi.values, 
                      color=[self.get_aqi_color(aqi) for aqi in county_aqi.values])
        
        # 添加數值標籤
        for i, (county, aqi) in enumerate(county_aqi.items()):
            ax.text(aqi + 1, i, f'{aqi:.1f}', va='center')
        
        ax.set_title('各縣市平均 AQI', fontsize=16, fontweight='bold')
        ax.set_xlabel('平均 AQI', fontsize=12)
        ax.set_ylabel('縣市', fontsize=12)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f"{save_dir}/county_aqi_comparison.png", dpi=300, bbox_inches='tight')
        plt.close()
    
    def _create_distance_chart(self, df: pd.DataFrame, save_dir: str):
        """建立距離分布圖"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # 距離分布直方圖
        ax1.hist(df['distance_to_taipei'], bins=20, alpha=0.7, color='skyblue', edgecolor='black')
        ax1.set_title('測站距離台北車站分布', fontsize=14, fontweight='bold')
        ax1.set_xlabel('距離 (公里)', fontsize=12)
        ax1.set_ylabel('測站數量', fontsize=12)
        ax1.grid(True, alpha=0.3)
        
        # 距離 vs AQI 散佈圖
        if 'aqi' in df.columns:
            scatter = ax2.scatter(df['distance_to_taipei'], df['aqi'], 
                                c=df['aqi'].apply(self.get_aqi_color), 
                                alpha=0.7, s=50)
            ax2.set_title('距離 vs AQI 關係', fontsize=14, fontweight='bold')
            ax2.set_xlabel('距離台北車站 (公里)', fontsize=12)
            ax2.set_ylabel('AQI', fontsize=12)
            ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f"{save_dir}/distance_analysis.png", dpi=300, bbox_inches='tight')
        plt.close()


def main():
    """測試視覺化功能"""
    try:
        # 建立視覺化器
        visualizer = AQIVisualizer()
        
        # 建立測試資料
        test_data = {
            'sitename': ['台北站', '新竹站', '高雄站', '台東站'],
            'county': ['台北市', '新竹市', '高雄市', '台東縣'],
            'aqi': [45, 67, 89, 34],
            'lat': [25.0478, 24.8138, 22.6273, 22.7560],
            'lon': [121.5170, 120.9675, 120.3014, 121.1443],
            'distance_to_taipei': [0.0, 68.5, 345.2, 234.8]
        }
        
        df_test = pd.DataFrame(test_data)
        
        print("=== 測試資料 ===")
        print(df_test)
        
        # 建立地圖
        aqi_map = visualizer.create_aqi_map(df_test, "test_aqi_map.html")
        
        # 建立熱力圖
        heatmap = visualizer.create_heatmap(df_test, "test_heatmap.html")
        
        # 建立統計圖表
        os.makedirs("test_charts", exist_ok=True)
        visualizer.create_statistics_charts(df_test, "test_charts")
        
        print("視覺化測試完成！")
        
    except Exception as e:
        print(f"執行失敗: {e}")


if __name__ == "__main__":
    main()
