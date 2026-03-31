# **GitHub 作業繳交指南：分享你的研究成果**

在「遙測與空間資訊之分析與應用」課程中，GitHub 不只是存放檔案的地方，更是你**研究邏輯**與**開發專業度**的平台。請依照以下步驟分享你的作業。

## **1\. 繳交前的最後檢查 (Pre-submission Checklist)**

在將連結發給老師前，請確保：

* \[ \] **安全性：** 檢查 .gitignore 是否有效，確保 .env 檔案**沒有**被上傳到 GitHub。  
* \[ \] **完整性：** 檔案夾結構是否清晰（/data, /outputs, main.py）。  
* \[ \] **可重現性：** 是否有 requirements.txt 讓老師能快速還原你的開發環境。  
* \[ \] **紀錄性：** 你的 Commit Messages 是否清楚描述了分析步驟（例如：feat: 修正 TWD97 座標偏位並計算測站距離）。

## **2\. 如何分享你的作業 (How to Share)**

### **方案 A：公開倉庫 (Public Repository) \- 推薦**

若您的研究內容不涉及敏感隱私，建議設為 Public。

1. 前往你的 GitHub 專案頁面。  
2. 複製網址列的連結，格式應為：https://github.com/你的帳號/專案名稱。  
3. 將此連結貼至 **NTU Cool** 的作業繳交區。

### **方案 B：私有倉庫 (Private Repository)**

若您不希望公開代碼，需手動將老師加入為協作者：

1. 進入專案頁面，點擊上方選單的 **Settings**。  
2. 點擊左側的 **Collaborators**。  
3. 點擊 **Add people**，輸入老師的 GitHub 帳號：wraysu。  
4. 點擊 **Add to this repository**，老師收到邀請信後即可查看。  
* 

## **繳交範例**

**學生姓名：** 王小明 (R12345678)  
**作業題目：** 第一週 \- AQI 空間分析與地圖產製  
**GitHub 連結：** https://github.com/xiaoming-wang/aqi-analysis-2026  
**簡述：** 本次作業成功串接環境部 API，並利用 Haversine 公式計算測站與北車的距離，已將產出 CSV 存於 outputs 資料夾。

# **GitHub Submission Guide: Sharing Your Research Results**

In the course "Analysis and Application of Remote Sensing and Spatial Information," GitHub is more than just a storage space; it is a platform to demonstrate your **research logic** and **development professionalism**. Please follow the steps below to share your assignment.

## **1\. Pre-submission Checklist**

Before sending the link to the instructor, please ensure:

* \[ \] **Security**: Check if `.gitignore` is effective to ensure the `.env` file is **NOT** uploaded to GitHub.  
* \[ \] **Completeness**: Is the folder structure clear (including `/data`, `/outputs`, `main.py`)?  
* \[ \] **Reproducibility**: Is there a `requirements.txt` file so the instructor can quickly restore your development environment?  
* \[ \] **Traceability**: Do your Commit Messages clearly describe the analytical steps (e.g., `feat: corrected TWD97 coordinate offset and calculated station distance`)?

## **2\. How to Share Your Work**

### **Option A: Public Repository (Recommended)**

If your research content does not involve sensitive privacy, it is recommended to set it to Public.

1. Go to your GitHub project page.  
2. Copy the URL from the address bar, formatted as: `https://github.com/YourAccount/ProjectName`.  
3. Paste this link into the **NTU Cool** assignment submission area.

### **Option B: Private Repository**

If you do not wish to make your code public, you must manually add the instructor as a collaborator:

1. Enter the project page and click **Settings** in the top menu.  
2. Click **Collaborators** on the left menu.  
3. Click **Add people** and enter the instructor's GitHub account: **`wraysu`**.  
4. Click **Add to this repository**. The instructor will be able to view it after accepting the invitation email.

## **3\. Why Doesn't the Instructor Accept Screenshots?**

* **Verification**: The instructor needs to run your program to confirm the accuracy of the remote sensing analytical values.  
* **Reviewing the Process**: Through Commit history, the instructor can understand how you collaborated with AI to solve problems, which is a key part of grading.  
* **Professional Standards**: Sharing Repository links is the standard collaboration method in both industry and academia.

## **🚩 Submission Example**

**Student Name**: Ming Wang (R12345678) 

**Assignment Title**: Week 1 \- AQI Spatial Analysis and Map Generation 

**GitHub Link**: `https://github.com/ming-wang/aqi-analysis-2026` **Description**: Successfully integrated the MOENV API and used the Haversine formula to calculate the distance between stations and Taipei Main Station. Analytical results have been saved as a CSV in the `/outputs` folder.

