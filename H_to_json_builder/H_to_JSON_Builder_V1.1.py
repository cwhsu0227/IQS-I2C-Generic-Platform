import re
import json
import os

def build_json_from_h_file():
    print("="*60)
    print(" 🚀 Azoteq IQS 系列 .h 檔轉 JSON 自動建置工具 (終極解耦版)")
    print("="*60)
    
    # --- 1. 取得硬體與通訊基本資訊 ---
    print("\n[第一部分：硬體與通訊協定]")
    ic_name = input("1. 請輸入 IC 型號 (例如 IQS327): ").strip()
    h_filename = input(f"2. 請輸入 {ic_name} 的 .h 檔案名稱 (例如 IQS327_init.h): ").strip()
    
    if not os.path.exists(h_filename):
        print(f"❌ 錯誤: 找不到檔案 {h_filename}，請確認檔案與本腳本在同一個資料夾。")
        return

    default_addr = input("3. 預設 I2C Device Address (例如 0x44): ").strip()
    addr_len = input("4. Address 長度 (bits, 8 或 16): ").strip()
    data_len = input("5. Data 長度 (bits, 8 或 16): ").strip()
    req_rdy = input("6. 是否需要 RDY 腳位喚醒? (y/n): ").strip().lower() == 'y'
    
    # --- 2. 取得狀態監控位址與 Power Mode 設定 ---
    print("\n[第二部分：狀態監控暫存器與 Power Mode 設定]")
    stat_pwr_reg = input("7. 電源狀態 暫存器位址 (例如 0x10，若無請留白): ").strip()
    
    if stat_pwr_reg:
        stat_pwr_mask = input("8. Power Mode 遮罩 Mask (例如 0x0E): ").strip()
        stat_pwr_shift = input("9. Power Mode 位移量 Shift (例如 1): ").strip()
    else:
        stat_pwr_mask = ""
        stat_pwr_shift = ""

    stat_trig = input("10. Trigger Level 暫存器位址 (供長條圖使用，若無請留白): ").strip()

    # --- 3. 取得指令操作暫存器與 Bit 位移 ---
    print("\n[第三部分：硬體操作指令 (ACK RST / Re-ATI)]")
    ack_reg = input("11. ACK RST 暫存器位址 (例如 0x20): ").strip()
    ack_bit = input("12. ACK RST 所在的 Bit 位置 (例如 0): ").strip()
    
    ati_reg = input("13. Re-ATI 暫存器位址 (例如 0x20，若無請留白): ").strip()
    if ati_reg:
        ati_bit = input("14. Re-ATI 所在的 Bit 位置 (例如 2): ").strip()
    else:
        ati_bit = ""

    # --- 構建 JSON 基礎結構 ---
    json_data = {
        "ic_name": ic_name,
        "hardware_config": {
            "default_i2c_addr": default_addr,
            "i2c_protocol": {
                "addr_length_bits": int(addr_len) if addr_len.isdigit() else 8,
                "data_length_bits": int(data_len) if data_len.isdigit() else 16,
                "requires_rdy_pin": req_rdy
            },
            "status_regs": {
                "power_mode": {
                    "reg": stat_pwr_reg,
                    "mask": stat_pwr_mask if stat_pwr_mask else "0xFF",
                    "shift": int(stat_pwr_shift) if stat_pwr_shift.isdigit() else 0,
                    "states": {
                        "0": {"label": "NP (正常運作)", "color": "#FFB74D"},
                        "1": {"label": "LP (低功耗)", "color": "#FFF176"},
                        "2": {"label": "ULP (超低功耗)", "color": "#81C784"},
                        "5": {"label": "HALT (暫停)", "color": "#E0E0E0"}
                    }
                } if stat_pwr_reg else None,
                "trigger_level": stat_trig if stat_trig else None
            },
            "commands": {
                "ack_rst": {
                    "reg": ack_reg, 
                    "bit": int(ack_bit) if ack_bit.isdigit() else 0
                },
                "re_ati": {
                    "reg": ati_reg, 
                    "bit": int(ati_bit) if ati_bit.isdigit() else 0
                } if ati_reg else None
            },
            "supports_linkage": True if stat_trig else False
        },
        "registers": {}
    }

    # --- 4. 開始智能解析 .h 檔的 Memory Map ---
    print("\n🔍 開始掃描並解析 .h 檔...")
    regex_block_start = re.compile(r'/\*\s*Memory Map Position\s*(0x[0-9A-Fa-f]+)\s*-')
    regex_define = re.compile(r'^#define\s+([A-Z0-9_]+)\s+(0x[0-9A-Fa-f]+)')

    current_base_addr = None
    byte_counter = 0

    try:
        with open(h_filename, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                match_start = regex_block_start.search(line)
                if match_start:
                    current_base_addr = int(match_start.group(1), 16)
                    byte_counter = 0 
                    continue
                
                match_define = regex_define.search(line)
                if match_define and current_base_addr is not None:
                    reg_name = match_define.group(1)
                    data_bits = json_data["hardware_config"]["i2c_protocol"]["data_length_bits"]
                    
                    if data_bits == 16:
                        actual_addr = current_base_addr + (byte_counter // 2)
                        byte_pos = byte_counter % 2
                    else:
                        actual_addr = current_base_addr + byte_counter
                        byte_pos = 0

                    json_data["registers"][reg_name] = {
                        "i2c_addr": actual_addr,
                        "byte_pos": byte_pos
                    }
                    byte_counter += 1

        if not os.path.exists("profiles"):
            os.makedirs("profiles")
            
        output_filename = f"profiles/{ic_name.lower()}_regmap.json"
        with open(output_filename, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)
            
        print(f"\n✅ 解析完成！共成功轉換 {len(json_data['registers'])} 個暫存器。")
        print(f"💾 專屬 JSON 檔案已儲存至: {output_filename}")

    except Exception as e:
        print(f"❌ 解析過程中發生錯誤: {e}")

if __name__ == "__main__":
    build_json_from_h_file()