#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
環境部 AQI API 客戶端
MOENV AQI API Client

功能：
- 串接環境部 AQI API
- 獲取全台即時空氣品質資料
- 錯誤處理與重試機制
"""

import requests
import pandas as pd
import time
import os
from dotenv import load_dotenv
from typing import Dict, List, Optional

class AQIClient:
    """環境部 AQI API 客戶端類別"""
    
    def __init__(self):
        """初始化 API 客戶端"""
        # 載入環境變數
        load_dotenv()
        
        # API 設定
        self.api_key = os.getenv('MOENV_API_KEY')
        self.base_url = "https://data.moenv.gov.tw/api/v2"
        self.endpoint = "aqx_p_432"
        
        # 請求標頭
        self.headers = {
            'User-Agent': 'AQI-Monitor/1.0',
            'Accept': 'application/json'
        }
        
        # SSL 驗證設定（解決憑證問題）
        self.verify_ssl = False
        
        # 驗證 API 金鑰
        if not self.api_key or self.api_key == 'your_actual_key_here':
            raise ValueError("請在 .env 檔案中設定正確的 MOENV_API_KEY")
    
    def fetch_aqi_data(self, max_retries: int = 3) -> pd.DataFrame:
        """
        獲取即時 AQI 資料
        
        Args:
            max_retries: 最大重試次數
            
        Returns:
            pd.DataFrame: AQI 資料 DataFrame
            
        Raises:
            Exception: API 呼叫失敗
        """
        url = f"{self.base_url}/{self.endpoint}"
        params = {
            'api_key': self.api_key,
            'format': 'json'
        }
        
        for attempt in range(max_retries):
            try:
                print(f"正在獲取 AQI 資料... (嘗試 {attempt + 1}/{max_retries})")
                
                # 發送 API 請求
                response = requests.get(url, params=params, headers=self.headers, 
                                      timeout=30, verify=self.verify_ssl)
                
                # 檢查回應狀態
                response.raise_for_status()
                
                # 解析 JSON 資料
                data = response.json()
                
                # 調試：印出實際的回應結構
                print(f"API 回應類型: {type(data)}")
                if isinstance(data, list):
                    print(f"API 直接返回列表，包含 {len(data)} 筆資料")
                    if len(data) > 0:
                        print(f"第一筆資料欄位: {list(data[0].keys())}")
                elif isinstance(data, dict):
                    print(f"API 回應結構: {list(data.keys())}")
                    if len(data) > 0:
                        first_key = list(data.keys())[0]
                        print(f"第一個鍵值內容類型: {type(data[first_key])}")
                        if isinstance(data[first_key], list):
                            print(f"第一個鍵值包含 {len(data[first_key])} 筆資料")
                            if len(data[first_key]) > 0:
                                print(f"第一筆資料欄位: {list(data[first_key][0].keys())}")
                
                # 驗證資料格式 - 嘗試多種可能的結構
                records = None
                if isinstance(data, list):
                    # API 直接返回列表
                    records = data
                elif 'records' in data:
                    records = data['records']
                elif 'data' in data:
                    records = data['data']
                else:
                    # 如果是字典，嘗試第一個鍵值
                    first_key = list(data.keys())[0]
                    if isinstance(data[first_key], list):
                        records = data[first_key]
                
                if records is None:
                    if isinstance(data, list):
                        records = data
                    else:
                        raise ValueError(f"API 回應格式錯誤：無法找到資料欄位。回應類型: {type(data)}")
                
                # 轉換為 DataFrame
                df = pd.DataFrame(records)
                
                print(f"成功獲取 {len(df)} 筆測站資料")
                return df
                
            except requests.exceptions.RequestException as e:
                print(f"API 請求失敗: {e}")
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # 指數退避
                    print(f"等待 {wait_time} 秒後重試...")
                    time.sleep(wait_time)
                else:
                    raise Exception(f"API 呼叫失敗，已重試 {max_retries} 次")
            
            except ValueError as e:
                print(f"資料解析錯誤: {e}")
                raise
            
            except Exception as e:
                print(f"未知錯誤: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2)
                else:
                    raise
    
    def clean_aqi_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        清理 AQI 資料
        
        Args:
            df: 原始 AQI DataFrame
            
        Returns:
            pd.DataFrame: 清理後的 DataFrame
        """
        print("正在清理 AQI 資料...")
        
        # 選擇需要的欄位
        required_columns = [
            'sitename',     # 站名
            'county',       # 縣市
            'aqi',          # AQI 數值
            'latitude',     # 緯度 (API 返回的欄位名)
            'longitude',    # 經度 (API 返回的欄位名)
            'status'        # 資料狀態
        ]
        
        # 檢查必要欄位是否存在
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            print(f"警告：缺少欄位 {missing_columns}")
            # 使用可用欄位
            available_columns = [col for col in required_columns if col in df.columns]
            df = df[available_columns]
        else:
            df = df[required_columns]
        
        # 清理資料
        df_clean = df.copy()
        
        # 轉換數值欄位
        if 'aqi' in df_clean.columns:
            df_clean['aqi'] = pd.to_numeric(df_clean['aqi'], errors='coerce')
        
        # 轉換座標欄位
        if 'latitude' in df_clean.columns:
            df_clean['lat'] = pd.to_numeric(df_clean['latitude'], errors='coerce')
        
        if 'longitude' in df_clean.columns:
            df_clean['lon'] = pd.to_numeric(df_clean['longitude'], errors='coerce')
        
        # 移除暫時欄位
        if 'latitude' in df_clean.columns:
            df_clean = df_clean.drop('latitude', axis=1)
        if 'longitude' in df_clean.columns:
            df_clean = df_clean.drop('longitude', axis=1)
        
        # 移除無效資料
        # 1. 移除 AQI 為空值的記錄
        if 'aqi' in df_clean.columns:
            df_clean = df_clean.dropna(subset=['aqi'])
        
        # 2. 移除座標為空值的記錄
        if 'lat' in df_clean.columns and 'lon' in df_clean.columns:
            df_clean = df_clean.dropna(subset=['lat', 'lon'])
        
        # 檢查資料狀態值
        if 'status' in df_clean.columns:
            unique_status = df_clean['status'].unique()
            print(f"資料狀態值: {unique_status}")
            # 暫時不過濾狀態，先看資料內容
            # df_clean = df_clean[df_clean['status'] == '正常']
        
        print(f"清理後剩餘 {len(df_clean)} 筆有效測站資料")
        return df_clean
    
    def get_aqi_statistics(self, df: pd.DataFrame) -> Dict:
        """
        獲取 AQI 資料統計
        
        Args:
            df: AQI DataFrame
            
        Returns:
            Dict: 統計資訊
        """
        if 'aqi' not in df.columns:
            return {}
        
        stats = {
            '總測站數': len(df),
            '平均 AQI': df['aqi'].mean(),
            '最高 AQI': df['aqi'].max(),
            '最低 AQI': df['aqi'].min(),
            'AQI 標準差': df['aqi'].std(),
        }
        
        # AQI 分級統計
        if 'aqi' in df.columns:
            good = len(df[df['aqi'] <= 50])
            moderate = len(df[(df['aqi'] > 50) & (df['aqi'] <= 100)])
            unhealthy = len(df[df['aqi'] > 100])
            
            stats.update({
                '良好 (0-50)': good,
                '普通 (51-100)': moderate,
                '不健康 (101+)': unhealthy
            })
        
        return stats


def main():
    """測試 API 客戶端功能"""
    try:
        # 建立 API 客戶端
        client = AQIClient()
        
        # 獲取 AQI 資料
        df_raw = client.fetch_aqi_data()
        
        # 清理資料
        df_clean = client.clean_aqi_data(df_raw)
        
        # 統計資訊
        stats = client.get_aqi_statistics(df_clean)
        
        print("\n=== AQI 資料統計 ===")
        for key, value in stats.items():
            if isinstance(value, float):
                print(f"{key}: {value:.2f}")
            else:
                print(f"{key}: {value}")
        
        # 顯示前幾筆資料
        print("\n=== 前 5 筆測站資料 ===")
        print(df_clean.head())
        
        return df_clean
        
    except Exception as e:
        print(f"執行失敗: {e}")
        return None


if __name__ == "__main__":
    main()
