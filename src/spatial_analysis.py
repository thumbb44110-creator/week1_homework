#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
空間分析模組
Spatial Analysis Module

功能：
- Haversine 距離計算
- 空間統計分析
- 座標轉換與驗證
"""

import pandas as pd
import numpy as np
from typing import Tuple, Dict, List
from geopy.distance import geodesic
import math

class SpatialAnalyzer:
    """空間分析器類別"""
    
    def __init__(self):
        """初始化空間分析器"""
        # 台北車站座標 (基準點)
        self.taipei_station = {
            'name': '台北車站',
            'lat': 25.0478,
            'lon': 121.5170
        }
    
    def haversine_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        使用 Haversine 公式計算兩點間的距離
        
        Args:
            lat1, lon1: 第一點的緯度、經度
            lat2, lon2: 第二點的緯度、經度
            
        Returns:
            float: 距離（公里）
        """
        # 將角度轉換為弧度
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        # Haversine 公式
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = (math.sin(dlat/2)**2 + 
             math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2)
        
        c = 2 * math.asin(math.sqrt(a))
        
        # 地球半徑（公里）
        r = 6371.0
        
        distance = r * c
        
        return distance
    
    def calculate_distances_to_taipei(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        計算各測站到台北車站的距離
        
        Args:
            df: 包含 lat, lon 欄位的 DataFrame
            
        Returns:
            pd.DataFrame: 新增 distance_to_taipei 欄位的 DataFrame
        """
        print("正在計算各測站到台北車站的距離...")
        
        df_result = df.copy()
        
        # 檢查必要欄位
        if 'lat' not in df_result.columns or 'lon' not in df_result.columns:
            raise ValueError("DataFrame 必須包含 'lat' 和 'lon' 欄位")
        
        # 計算距離
        distances = []
        for idx, row in df_result.iterrows():
            try:
                lat = float(row['lat'])
                lon = float(row['lon'])
                
                # 使用 Haversine 公式計算
                distance = self.haversine_distance(
                    lat, lon,
                    self.taipei_station['lat'], 
                    self.taipei_station['lon']
                )
                
                distances.append(round(distance, 4))
                
            except (ValueError, TypeError) as e:
                print(f"計算距離時發生錯誤 (第 {idx} 行): {e}")
                distances.append(np.nan)
        
        # 新增距離欄位
        df_result['distance_to_taipei'] = distances
        
        # 移除距離為 NaN 的記錄
        df_result = df_result.dropna(subset=['distance_to_taipei'])
        
        print(f"成功計算 {len(df_result)} 個測站的距離")
        return df_result
    
    def geopy_distance_verification(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        使用 geopy 庫驗證距離計算
        
        Args:
            lat1, lon1: 第一點座標
            lat2, lon2: 第二點座標
            
        Returns:
            float: 距離（公里）
        """
        point1 = (lat1, lon1)
        point2 = (lat2, lon2)
        
        distance = geodesic(point1, point2).kilometers
        return distance
    
    def get_distance_statistics(self, df: pd.DataFrame) -> Dict:
        """
        獲取距離統計資訊
        
        Args:
            df: 包含 distance_to_taipei 欄位的 DataFrame
            
        Returns:
            Dict: 距離統計資訊
        """
        if 'distance_to_taipei' not in df.columns:
            return {}
        
        distances = df['distance_to_taipei']
        
        stats = {
            '總測站數': len(df),
            '平均距離': distances.mean(),
            '最遠距離': distances.max(),
            '最近距離': distances.min(),
            '距離標準差': distances.std(),
            '距離中位數': distances.median()
        }
        
        # 找出最近和最遠的測站
        nearest_idx = distances.idxmin()
        farthest_idx = distances.idxmax()
        
        if 'sitename' in df.columns:
            stats.update({
                '最近測站': df.loc[nearest_idx, 'sitename'],
                '最遠測站': df.loc[farthest_idx, 'sitename']
            })
        
        return stats
    
    def classify_by_distance(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        根據距離分類測站
        
        Args:
            df: 包含 distance_to_taipei 欄位的 DataFrame
            
        Returns:
            pd.DataFrame: 新增 distance_category 欄位的 DataFrame
        """
        df_result = df.copy()
        
        if 'distance_to_taipei' not in df_result.columns:
            raise ValueError("DataFrame 必須包含 'distance_to_taipei' 欄位")
        
        # 距離分類
        def categorize_distance(distance):
            if distance <= 10:
                return '極近 (0-10km)'
            elif distance <= 30:
                return '近距離 (10-30km)'
            elif distance <= 100:
                return '中距離 (30-100km)'
            else:
                return '遠距離 (100km+)'
        
        df_result['distance_category'] = df_result['distance_to_taipei'].apply(categorize_distance)
        
        # 統計各類別數量
        category_counts = df_result['distance_category'].value_counts()
        print("\n=== 距離分類統計 ===")
        for category, count in category_counts.items():
            print(f"{category}: {count} 個測站")
        
        return df_result
    
    def validate_coordinates(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        驗證座標的有效性
        
        Args:
            df: 包含 lat, lon 欄位的 DataFrame
            
        Returns:
            pd.DataFrame: 移除無效座標的 DataFrame
        """
        print("正在驗證座標有效性...")
        
        df_valid = df.copy()
        
        # 檢查緯度範圍 (-90 到 90)
        lat_mask = (df_valid['lat'] >= -90) & (df_valid['lat'] <= 90)
        
        # 檢查經度範圍 (-180 到 180)
        lon_mask = (df_valid['lon'] >= -180) & (df_valid['lon'] <= 180)
        
        # 檢查台灣範圍 (大約)
        taiwan_lat_mask = (df_valid['lat'] >= 20) & (df_valid['lat'] <= 26)
        taiwan_lon_mask = (df_valid['lon'] >= 118) & (df_valid['lon'] <= 122)
        
        # 移除無效座標
        initial_count = len(df_valid)
        df_valid = df_valid[lat_mask & lon_mask & taiwan_lat_mask & taiwan_lon_mask]
        final_count = len(df_valid)
        
        print(f"移除 {initial_count - final_count} 個無效座標，剩餘 {final_count} 個有效測站")
        
        return df_valid
    
    def export_distance_results(self, df: pd.DataFrame, output_path: str) -> bool:
        """
        匯出距離計算結果
        
        Args:
            df: 包含距離資料的 DataFrame
            output_path: 輸出檔案路徑
            
        Returns:
            bool: 匯出是否成功
        """
        try:
            # 選擇要匯出的欄位
            export_columns = ['sitename', 'county', 'aqi', 'lat', 'lon', 'distance_to_taipei']
            
            # 檢查欄位是否存在
            available_columns = [col for col in export_columns if col in df.columns]
            
            if available_columns:
                df_export = df[available_columns]
                
                # 按距離排序
                if 'distance_to_taipei' in df_export.columns:
                    df_export = df_export.sort_values('distance_to_taipei')
                
                # 匯出 CSV
                df_export.to_csv(output_path, index=False, encoding='utf-8-sig')
                print(f"距離計算結果已匯出至: {output_path}")
                return True
            else:
                print("沒有可用的欄位進行匯出")
                return False
                
        except Exception as e:
            print(f"匯出失敗: {e}")
            return False


def main():
    """測試空間分析功能"""
    try:
        # 建立空間分析器
        analyzer = SpatialAnalyzer()
        
        # 建立測試資料
        test_data = {
            'sitename': ['台北站', '新竹站', '高雄站', '台東站'],
            'county': ['台北市', '新竹市', '高雄市', '台東縣'],
            'aqi': [45, 67, 89, 34],
            'lat': [25.0478, 24.8138, 22.6273, 22.7560],
            'lon': [121.5170, 120.9675, 120.3014, 121.1443]
        }
        
        df_test = pd.DataFrame(test_data)
        
        print("=== 測試資料 ===")
        print(df_test)
        
        # 驗證座標
        df_valid = analyzer.validate_coordinates(df_test)
        
        # 計算距離
        df_with_distance = analyzer.calculate_distances_to_taipei(df_valid)
        
        # 獲取統計資訊
        stats = analyzer.get_distance_statistics(df_with_distance)
        print("\n=== 距離統計 ===")
        for key, value in stats.items():
            if isinstance(value, float):
                print(f"{key}: {value:.2f}")
            else:
                print(f"{key}: {value}")
        
        # 距離分類
        df_classified = analyzer.classify_by_distance(df_with_distance)
        
        print("\n=== 最終結果 ===")
        print(df_classified)
        
        return df_classified
        
    except Exception as e:
        print(f"執行失敗: {e}")
        return None


if __name__ == "__main__":
    main()
