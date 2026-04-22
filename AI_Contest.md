# 專案名稱：Azoteq IQS 通用 I2C 開發平台 (終極資料驅動版)

## 1. 專案核心目標與架構
本專案為一個基於 Python (Tkinter) 與 ESP32-S3 開發的 I2C 測試與燒錄治具。
* **終極解耦 (Ultimate Decoupling)**：Python 程式碼本身「完全不認識」任何特定的 IC 型號（如 IQS327、IQS391）。
* **資料驅動 (Data-Driven)**：所有硬體行為（通訊協定、暫存器位址、狀態解析邏輯）皆由外部的 JSON 設定檔定義。Python GUI 僅作為純粹的「執行引擎與渲染器」。

## 2. 系統通訊協定 (PC <-> ESP32)
ESP32 韌體負責底層 I2C 時序與硬體腳位控制，Python 透過 Serial 發送以下指令：
* `M,0`：切換為「標準輪詢模式」（16-bit 暫存器位址，8-bit 資料，無 RDY 腳位）。
* `M,1`：切換為「事件驅動模式」（8-bit 暫存器位址，16-bit 資料，啟用 RDY 腳位喚醒與 Force Communication）。
* `R,dev,reg`：讀取指令 (回傳格式：`OK,0x數值`)。
* `W,dev,reg,data`：寫入指令 (回傳格式：`OK,Write Success`)。

## 3. 目錄結構與運作 SOP
* `/i2c_universal_gui.py`：主程式。
* `/H_to_JSON_Builder.py`：自動化建置腳本，用於解析 Azoteq `.h` 檔並生成 JSON。
* `/profiles/`：**必須存在的資料夾**。存放所有 IC 的 JSON 描述檔。
* **SOP**：
  1. 執行 Builder 腳本將新 IC 的 `.h` 檔轉換為 `.json` 並存入 `/profiles/`。
  2. 開啟 GUI，下拉選單會自動掃描並載入設定檔。
  3. 連線後，點擊「匯入 .h 檔並寫入」，GUI 會根據 JSON 字典自動組裝 8-bit/16-bit 資料並批次寫入硬體。

## 4. JSON 設定檔規格 (Schema Definition)
這是在新增或修改 IC 設定時最重要的資料結構，任何新增功能皆須遵循此架構擴充：

```json
{
  "ic_name": "IQS327",
  "hardware_config": {
    "default_i2c_addr": "0x44",
    "i2c_protocol": {
      "addr_length_bits": 8,
      "data_length_bits": 16,
      "requires_rdy_pin": true  // 決定發送 M,1 或 M,0
    },
    "status_regs": {
      "power_mode": {           // 萬用查表解析引擎
        "reg": "0x10",
        "mask": "0x0E",         // 濾除雜訊的遮罩
        "shift": 1,             // LSB 所在的位移量
        "states": {             // 動態定義 UI 顯示文字與顏色
          "0": {"label": "NP", "color": "#FFB74D"},
          "1": {"label": "LP", "color": "#FFF176"}
        }
      },
      "trigger_level": "0x12"   // 供長條圖監控，無此功能則填 null
    },
    "commands": {
      "ack_rst": {"reg": "0x20", "bit": 0},  // 供 Read-Modify-Write 使用
      "re_ati": {"reg": "0x20", "bit": 2}
    },
    "supports_linkage": true    // 決定是否啟用跨晶片聯動 UI
  },
  "registers": {
    "SYSTEM_CONTROL_0": {"i2c_addr": 32, "byte_pos": 0},
    "SYSTEM_CONTROL_1": {"i2c_addr": 32, "byte_pos": 1}
  }
}

## 5. 給 AI 助手的嚴格指示 (AI Guidelines)
嚴禁破壞架構：在進行任何修改時，絕對禁止在 Python 程式碼中寫死暫存器位址（如 0x10, 0x20）或硬體代號（如 IQS327）。所有的狀態監控與指令都必須從 self.hardware_config 動態讀取。

Read-Modify-Write (RMW)：對 16-bit 暫存器的單一位元修改，必須嚴格執行 RMW 流程。

資訊準確度要求：任何硬體數值、時序或邏輯修改，必須具備極高的準確度，嚴禁編造或猜測。