import tkinter as tk
from tkinter import messagebox, filedialog
import serial
import serial.tools.list_ports
import datetime
import re
import json
import os
import glob

class IQS_Universal_GUI:
    def __init__(self, master):
        self.master = master
        master.title("IQS 通用 I2C 開發平台 (終極資料驅動版)")
        
        self.serial_port = None
        self.write_queue = []
        self.is_polling = False
        
        # 聯動觸發控制旗標
        self.linkage_enabled = tk.BooleanVar(value=False)
        self.has_fired_this_trigger = False
        
        # 動態 JSON 載入容器
        self.current_json_map = None
        self.hardware_config = None

        # --- 掃描 profiles 資料夾 ---
        self.profile_dir = "profiles"
        if not os.path.exists(self.profile_dir):
            os.makedirs(self.profile_dir)
        self.profile_files = glob.glob(os.path.join(self.profile_dir, "*.json"))

        # --- UI 佈局 ---
        control_frame = tk.Frame(master)
        control_frame.pack(padx=10, pady=5, fill=tk.X)
        self.default_bg = "#f0f0f0"

        # COM Port 區
        tk.Label(control_frame, text="COM Port:").grid(row=0, column=0, sticky=tk.E)
        self.port_var = tk.StringVar()
        self.port_combo = tk.OptionMenu(control_frame, self.port_var, *self.get_ports())
        self.port_combo.grid(row=0, column=1, sticky=tk.W)
        self.btn_connect = tk.Button(control_frame, text="連線", command=self.toggle_connection, width=10)
        self.btn_connect.grid(row=0, column=2, padx=5)

        # 動態目標 IC 選擇區 (下拉選單取代 Radiobutton)
        mode_frame = tk.LabelFrame(control_frame, text="目標 IC Profile 選擇")
        mode_frame.grid(row=0, column=3, columnspan=2, padx=10, sticky=tk.W)
        
        self.selected_profile = tk.StringVar()
        if self.profile_files:
            # 只顯示檔名不顯示路徑
            display_names = [os.path.basename(f) for f in self.profile_files]
            self.selected_profile.set(display_names[0])
            self.combo_ic = tk.OptionMenu(mode_frame, self.selected_profile, *display_names, command=self.load_ic_profile)
        else:
            self.selected_profile.set("未找到 JSON")
            self.combo_ic = tk.OptionMenu(mode_frame, self.selected_profile, "未找到 JSON")
            self.combo_ic.config(state=tk.DISABLED)
        self.combo_ic.pack(side=tk.LEFT, padx=5, pady=2)

        # 參數輸入區
        self.lbl_dev = tk.Label(control_frame, text="Device Addr (Hex):")
        self.lbl_dev.grid(row=1, column=0, sticky=tk.E)
        self.ent_dev = tk.Entry(control_frame); self.ent_dev.grid(row=1, column=1)

        self.lbl_reg = tk.Label(control_frame, text="Reg Addr (Hex):")
        self.lbl_reg.grid(row=2, column=0, sticky=tk.E)
        self.ent_reg = tk.Entry(control_frame); self.ent_reg.grid(row=2, column=1)

        self.lbl_dat = tk.Label(control_frame, text="Data (Hex):")
        self.lbl_dat.grid(row=3, column=0, sticky=tk.E)
        self.ent_dat = tk.Entry(control_frame); self.ent_dat.grid(row=3, column=1)

        # 手動按鈕區 
        tk.Button(control_frame, text="讀取 (Read)", command=self.read_i2c_manual, bg="lightgreen", width=12).grid(row=4, column=0, pady=10)
        tk.Button(control_frame, text="寫入 (Write)", command=self.write_i2c_manual, bg="lightblue", width=12).grid(row=4, column=1)
        self.btn_import = tk.Button(control_frame, text="匯入 .h 檔並寫入", command=self.import_and_write_header, bg="orange", width=16)
        self.btn_import.grid(row=4, column=2, padx=5)
        self.btn_fire = tk.Button(control_frame, text="FIRE (觸發)", command=self.do_fire, bg="#ff4d4d", fg="white", width=12)
        self.btn_fire.grid(row=4, column=3)

        # ==========================================
        # 統一UI：即時狀態監控 & 動態事件觀測
        # ==========================================
        self.mon_frame = tk.LabelFrame(control_frame, text="即時狀態監控 & 動態事件觀測", font=("Arial", 10, "bold"), fg="#333")
        self.mon_frame.grid(row=5, column=0, columnspan=5, sticky=tk.EW, pady=5, ipadx=5, ipady=5)
        
        # 左側狀態列
        left_obs = tk.Frame(self.mon_frame)
        left_obs.pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        btn_row1 = tk.Frame(left_obs)
        btn_row1.pack(pady=2, fill=tk.X)
        self.btn_ack_rst = tk.Button(btn_row1, text="ACK RST", width=14, command=lambda: self.execute_generic_command("ack_rst", self.btn_ack_rst))
        self.btn_ack_rst.pack(side=tk.LEFT, padx=2)
        self.btn_reati = tk.Button(btn_row1, text="Re-ATI", width=8, command=lambda: self.execute_generic_command("re_ati"), bg="#64B5F6", fg="white")
        self.btn_reati.pack(side=tk.LEFT, padx=2)
        self.btn_save_md = tk.Button(btn_row1, text="Save Max-Delta", width=14, command=lambda: self.execute_generic_command("save_max_delta"), bg="#9C27B0", fg="white")
        self.btn_save_md.pack(side=tk.LEFT, padx=2)
        
        self.lbl_pwr = tk.Label(left_obs, text="電源模式: 未連線", width=40, relief=tk.GROOVE, font=("Arial", 10, "bold"))
        self.lbl_pwr.pack(pady=4)
        self.lbl_trig = tk.Label(left_obs, text="TRIGGER: 閒置", width=40, relief=tk.GROOVE, font=("Arial", 10, "bold"))
        self.lbl_trig.pack(pady=4)
        
        # 跨晶片聯動開關
        linkage_frame = tk.Frame(left_obs)
        linkage_frame.pack(pady=2, fill=tk.X)
        self.chk_linkage = tk.Checkbutton(linkage_frame, text="🔗 啟用 聯動觸發至 391 (Level >", 
                                          variable=self.linkage_enabled, font=("Arial", 9, "bold"), fg="#D84315")
        self.chk_linkage.pack(side=tk.LEFT)
        self.ent_linkage_thresh = tk.Entry(linkage_frame, width=5, font=("Arial", 9, "bold"), justify="center")
        self.ent_linkage_thresh.insert(0, "50")
        self.ent_linkage_thresh.pack(side=tk.LEFT)
        tk.Label(linkage_frame, text=")", font=("Arial", 9, "bold"), fg="#D84315").pack(side=tk.LEFT)
        
        # 右側長條圖
        right_obs = tk.Frame(self.mon_frame)
        right_obs.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=20)
        self.lbl_trig_title = tk.Label(right_obs, text="Trigger Level", font=("Arial", 9, "bold"))
        self.lbl_trig_title.pack()
        self.canvas = tk.Canvas(right_obs, width=80, height=130, bg="#212121", highlightthickness=2, highlightbackground="#555")
        self.canvas.pack(pady=5)
        self.bar_rect = self.canvas.create_rectangle(15, 130, 65, 130, fill="#00E676", outline="")
        self.bar_text = self.canvas.create_text(40, 120, text="0", fill="white", font=("Arial", 10, "bold"))

        # LOG 視窗
        log_label_frame = tk.LabelFrame(master, text="系統資訊列 (LOG)")
        log_label_frame.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)
        self.text_log = tk.Text(log_label_frame, height=12, state=tk.DISABLED, bg="#f4f4f4")
        self.text_log.pack(padx=5, pady=5, fill=tk.BOTH, expand=True)

        # 初始化載入第一個 Profile
        if self.profile_files:
            self.load_ic_profile(self.selected_profile.get())

    def log_message(self, msg):
        ts = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
        self.text_log.config(state=tk.NORMAL)
        self.text_log.insert(tk.END, f"[{ts}] {msg}\n")
        lines = int(self.text_log.index('end-1c').split('.')[0])
        if lines > 600: self.text_log.delete('1.0', f'{lines-500}.0')
        self.text_log.see(tk.END)
        self.text_log.config(state=tk.DISABLED)

    def get_ports(self):
        return [p.device for p in serial.tools.list_ports.comports()] or ["無可用 COM Port"]

    # ==========================================
    # JSON 驅動：載入 Profile 與配置介面
    # ==========================================
    def load_ic_profile(self, selected_file):
        json_path = os.path.join(self.profile_dir, selected_file)
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.current_json_map = data.get("registers", {})
                self.hardware_config = data.get("hardware_config", {})
            self.log_message(f"📁 系統: 成功載入設定檔 {selected_file}")
        except Exception as e:
            self.log_message(f"⚠ 錯誤: 無法載入 {selected_file} ({str(e)})")
            self.current_json_map = None
            self.hardware_config = None
            return

        # 依據 JSON 動態設定 UI 與底層格式
        if self.hardware_config:
            ic_name = data.get("ic_name", "未知 IC")
            protocol = self.hardware_config.get("i2c_protocol", {})
            addr_len = protocol.get("addr_length_bits", 8)
            data_len = protocol.get("data_length_bits", 16)
            
            default_addr = self.hardware_config.get("default_i2c_addr", "0x44")
            self.lbl_reg.config(text=f"Reg Addr ({addr_len}-bit):")
            self.lbl_dat.config(text=f"Data ({data_len}-bit):")
            
            self.ent_dev.delete(0, tk.END); self.ent_dev.insert(0, default_addr)
            self.ent_reg.delete(0, tk.END); self.ent_reg.insert(0, "0x0000" if addr_len == 16 else "0x00")
            self.ent_dat.delete(0, tk.END); self.ent_dat.insert(0, "0x0000" if data_len == 16 else "0x00")
            
            # 更新狀態列標題 (相容舊字串與新字典格式)
            stat_regs = self.hardware_config.get("status_regs", {})
            pwr_info = stat_regs.get("power_mode")
            pwr_reg = pwr_info.get("reg", "未知") if isinstance(pwr_info, dict) else (pwr_info or "未知")
            trig_reg = stat_regs.get("trigger_level")
            
            title_text = f"即時狀態監控 ({pwr_reg}"
            if trig_reg: title_text += f" / {trig_reg}"
            title_text += ")"
            self.mon_frame.config(text=title_text)

            # 更新按鈕啟用狀態 (依據指令支援度)
            cmds = self.hardware_config.get("commands", {})
            self.btn_ack_rst.config(state=tk.NORMAL if cmds.get("ack_rst") else tk.DISABLED)
            self.btn_reati.config(state=tk.NORMAL if cmds.get("re_ati") else tk.DISABLED)
            self.btn_save_md.config(state=tk.NORMAL if cmds.get("save_max_delta") else tk.DISABLED)
            
            # 聯動與長條圖啟用狀態
            has_trigger = self.hardware_config.get("supports_linkage", False)
            self.chk_linkage.config(state=tk.NORMAL if has_trigger else tk.DISABLED)
            self.ent_linkage_thresh.config(state=tk.NORMAL if has_trigger else tk.DISABLED)
            if not has_trigger: self.linkage_enabled.set(False)

            # 若已連線，動態通知 ESP32 改變底層模式
            if self.serial_port and self.serial_port.is_open:
                self.sync_esp32_mode(protocol.get("requires_rdy_pin", False))
                self.log_message(f"系統: 底層已切換至 {ic_name} 配置")

    def sync_esp32_mode(self, requires_rdy):
        mode_cmd = "M,1\n" if requires_rdy else "M,0\n"
        self.serial_port.write(mode_cmd.encode())

    def toggle_connection(self):
        if self.serial_port and self.serial_port.is_open:
            self.is_polling = False
            self.serial_port.close()
            self.btn_connect.config(text="連線", bg=self.default_bg)
            self.log_message("系統: 已斷線")
        else:
            try:
                self.serial_port = serial.Serial(self.port_var.get(), 115200, timeout=0.5)
                self.btn_connect.config(text="斷線", bg="green")
                self.log_message("系統: 連線成功，同步模式中...")
                
                self.is_polling = True
                if self.hardware_config:
                    req_rdy = self.hardware_config.get("i2c_protocol", {}).get("requires_rdy_pin", False)
                    self.sync_esp32_mode(req_rdy)
                    
                self.master.after(2000, self.poll_status)
            except Exception as e:
                self.log_message(f"錯誤: 連線失敗 ({e})")

    # ==========================================
    # 萬用指令執行器 (Generic RMW Command Executor)
    # ==========================================
    def execute_generic_command(self, cmd_key, btn_widget=None):
        if not self.hardware_config: return
        cmds = self.hardware_config.get("commands", {})
        
        if cmd_key not in cmds or not cmds[cmd_key]:
            self.log_message(f"⚠ 此 Profile 未定義 {cmd_key.upper()} 指令")
            return
            
        reg = cmds[cmd_key]["reg"]
        bit = cmds[cmd_key]["bit"]
        
        # Read
        val = self._read_reg(self.ent_dev.get(), reg)
        if val is not None:
            # Modify
            new_val = val | (1 << bit)
            
            # 依據 JSON 決定寫入的 Hex 格式
            data_len = self.hardware_config.get("i2c_protocol", {}).get("data_length_bits", 16)
            fmt = "0x{:04X}" if data_len == 16 else "0x{:02X}"
            
            # Write
            if self._write_reg(self.ent_dev.get(), reg, fmt.format(new_val)):
                self.log_message(f"✅ 執行: {cmd_key.upper()} 已發送 (Reg: {reg}, Bit: {bit})")
                if btn_widget:
                    btn_widget.config(bg=self.default_bg, fg="black", text="ACK RST (已清除)")

    def fire_391_from_327(self):
        if not self.serial_port or not self.serial_port.is_open: return
        try:
            self.serial_port.reset_input_buffer()
            self.serial_port.write(b"M,0\n")
            self.serial_port.readline() 
            self.serial_port.write(b"W,0x54,0x2003,0x01\n")
            res = self.serial_port.readline().decode('utf-8', errors='ignore').strip()
            
            # 切回當前的模式
            req_rdy = self.hardware_config.get("i2c_protocol", {}).get("requires_rdy_pin", False)
            self.sync_esp32_mode(req_rdy)
            self.serial_port.readline()
            
            if "OK" in res:
                self.log_message(f"🔗 [跨晶片聯動] 成功觸發 Haptic 回饋！")
            else:
                self.log_message(f"❌ [跨晶片聯動失敗] 回報: {res}")
        except Exception as e:
            self.log_message(f"❌ 聯動通訊異常: {e}")

    # ==========================================
    # 資料驅動的輪詢邏輯
    # ==========================================
    def poll_status(self):
        if not self.is_polling or not self.hardware_config: return
        
        poll_delay = 500
        stat_regs = self.hardware_config.get("status_regs", {})
        
        # 取得 Power Mode 設定 (相容舊版字串或新版字典)
        pwr_info = stat_regs.get("power_mode")
        pwr_reg = pwr_info.get("reg") if isinstance(pwr_info, dict) else pwr_info
        
        trig_reg = stat_regs.get("trigger_level")
        ic_name = self.hardware_config.get("ic_name", "").upper()

        if pwr_reg:
            pwr_val = self._read_reg(self.ent_dev.get(), pwr_reg)
            if pwr_val is not None:
                # 1. 統一從狀態暫存器判斷 Reset Flag (Bit 0)
                if (pwr_val & 0x01): 
                    self.btn_ack_rst.config(bg="red", fg="white", text="⚠ 偵測到 RESET")
                else: 
                    self.btn_ack_rst.config(bg=self.default_bg, fg="black", text="ACK RST (正常)")

                # 2. 萬用 Power Mode 查表解析引擎 (取代原有的寫死 if/else)
                if isinstance(pwr_info, dict):
                    mask = int(str(pwr_info.get("mask", "0xFF")), 0)
                    shift = int(pwr_info.get("shift", 0))
                    
                    power_mode = (pwr_val & mask) >> shift
                    states = pwr_info.get("states", {})
                    
                    state_data = states.get(str(power_mode))
                    if state_data:
                        pm_txt = state_data.get("label", f"狀態 ({power_mode})")
                        pm_color = state_data.get("color", "#E0E0E0")
                    else:
                        pm_txt = f"未定義 ({power_mode})"
                        pm_color = "#E0E0E0"
                        
                    self.lbl_pwr.config(text=f"電源: {pm_txt}", bg=pm_color)
                else:
                    # 相容舊版 string 格式
                    self.lbl_pwr.config(text=f"狀態值: 0x{pwr_val:04X}", bg=self.default_bg)

                # 3. 觸發事件與聯動邏輯
                if trig_reg:
                    val_level = self._read_reg(self.ent_dev.get(), trig_reg)
                    if val_level is not None:
                        self.update_bar_chart(val_level)
                        
                        trigger_active = bool(pwr_val & 0x1000) if ("327" in ic_name or "377" in ic_name) else False
                        
                        if trigger_active or val_level > 0:
                            self.lbl_trig.config(text=f"TRIGGER: 作用中 ({val_level})", bg="#ff4d4d", fg="white")
                            poll_delay = 50 
                        else:
                            self.lbl_trig.config(text="TRIGGER: 閒置", bg=self.default_bg, fg="black")

                        if self.linkage_enabled.get():
                            try: threshold = int(self.ent_linkage_thresh.get())
                            except ValueError: threshold = 50
                                
                            if val_level > threshold:
                                if not self.has_fired_this_trigger:
                                    self.fire_391_from_327()
                                    self.has_fired_this_trigger = True
                            else:
                                self.has_fired_this_trigger = False
        else:
            self.lbl_pwr.config(text="電源模式: 依設定檔隱藏", bg=self.default_bg)
            self.lbl_trig.config(text="TRIGGER: 依設定檔隱藏", bg=self.default_bg, fg="gray")
            
        self.master.after(poll_delay, self.poll_status)

    def update_bar_chart(self, val):
        display_val = val
        vis_val = min(val, 255) 
        h = (vis_val / 255.0) * 130
        y_top = 130 - h
        
        if vis_val < 100: bar_color = "#00E676"
        elif vis_val < 200: bar_color = "#FFEB3B"
        else: bar_color = "#FF5252"
        
        self.canvas.itemconfig(self.bar_rect, fill=bar_color)
        self.canvas.coords(self.bar_rect, 15, y_top, 65, 130)
        text_y = y_top - 10 if y_top > 20 else y_top + 12
        self.canvas.itemconfig(self.bar_text, text=str(display_val))
        self.canvas.coords(self.bar_text, 40, text_y)

    # ==========================================
    # 底層 I2C 通訊
    # ==========================================
    def is_polling_internal_call(self, reg):
        if not self.hardware_config: return False
        stat_regs = self.hardware_config.get("status_regs", {})
        pwr_info = stat_regs.get("power_mode")
        pwr_reg = pwr_info.get("reg") if isinstance(pwr_info, dict) else pwr_info
        return reg in [pwr_reg, stat_regs.get("trigger_level")]

    def _read_reg(self, dev, reg):
        if not self.serial_port: return None
        try:
            self.serial_port.reset_input_buffer()
            self.serial_port.write(f"R,{dev},{reg}\n".encode())
            res = self.serial_port.readline().decode('utf-8', errors='ignore').strip()
            if res.startswith("OK,"): 
                val = int(res.split(",")[1], 16)
                if not self.is_polling_internal_call(reg): 
                    self.log_message(f"🔍 [讀取] Reg: {reg} -> 0x{val:04X} ({val})")
                return val
        except Exception: pass
        return None

    def _write_reg(self, dev_addr, reg_addr, data):
        if not self.serial_port or not self.serial_port.is_open: return False
        try:
            self.serial_port.reset_input_buffer()
            self.serial_port.write(f"W,{dev_addr},{reg_addr},{data}\n".encode())
            res = self.serial_port.readline().decode('utf-8', errors='ignore').strip()
            if "OK," in res: 
                self.log_message(f"✏️ [寫入] Reg: {reg_addr} = {data}")
                return True
            else:
                self.log_message(f"❌ [寫入失敗] Reg: {reg_addr} = {data} | 回報: {res}")
                return False
        except Exception: return False

    def read_i2c_manual(self):
        reg = self.ent_reg.get()
        val = self._read_reg(self.ent_dev.get(), reg)
        if val is not None:
            data_len = self.hardware_config.get("i2c_protocol", {}).get("data_length_bits", 16) if self.hardware_config else 16
            fmt = "0x{:04X}" if data_len == 16 else "0x{:02X}"
            self.ent_dat.delete(0, tk.END); self.ent_dat.insert(0, fmt.format(val))

    def write_i2c_manual(self):
        self._write_reg(self.ent_dev.get(), self.ent_reg.get(), self.ent_dat.get())

    def do_fire(self):
        self._write_reg(self.ent_dev.get(), "0x2003", "0x01")

    # ==========================================
    # JSON 驅動的 Header 匯入引擎
    # ==========================================
    def import_and_write_header(self):
        if not self.serial_port or not self.serial_port.is_open:
            messagebox.showwarning("警告", "請先連線 COM Port，才能執行批次寫入")
            return

        if not self.current_json_map:
            messagebox.showwarning("警告", "JSON 註冊表未載入，無法解析檔案。")
            return

        file_path = filedialog.askopenfilename(filetypes=(("Header Files", "*.h"), ("All Files", "*.*")))
        if not file_path: return
        
        self.log_message(f"系統: 開始解析檔案 -> {os.path.basename(file_path)}")
        self.write_queue.clear() 
        pattern = re.compile(r'#define\s+([A-Z0-9_]+)\s+(0x[0-9A-Fa-f]+)')
        
        try:
            addr_to_val = {}
            data_len = self.hardware_config.get("i2c_protocol", {}).get("data_length_bits", 16)

            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    match = pattern.search(line)
                    if match:
                        name = match.group(1)
                        val = int(match.group(2), 16)
                        
                        if name in self.current_json_map:
                            reg_info = self.current_json_map[name]
                            addr = reg_info["i2c_addr"]
                            byte_idx = reg_info["byte_pos"]
                            
                            if addr not in addr_to_val:
                                addr_to_val[addr] = [0x00, 0x00] 
                            addr_to_val[addr][byte_idx] = val
            
            if not addr_to_val:
                self.log_message("⚠ 警告: 檔案中找不到與 JSON 映射表相符的設定。")
                return
                
            for addr in sorted(addr_to_val.keys()):
                bytes_val = addr_to_val[addr]
                if data_len == 16:
                    word_val = (bytes_val[1] << 8) | bytes_val[0]
                    self.write_queue.append((f"Reg 0x{addr:02X}", f"0x{addr:02X}", f"0x{word_val:04X}"))
                else:
                    self.write_queue.append((f"Reg 0x{addr:02X}", f"0x{addr:02X}", f"0x{bytes_val[0]:02X}"))

            self.log_message(f"系統: 解析完成，共 {len(self.write_queue)} 筆設定準備寫入。")
            self.btn_import.config(state=tk.DISABLED) 
            self.btn_fire.config(state=tk.DISABLED)
            
            self.process_write_queue()

        except Exception as e:
            self.log_message(f"❌ 錯誤: 讀取檔案失敗 ({str(e)})")

    def process_write_queue(self):
        if not self.write_queue:
            self.log_message("✅ 系統: .h 檔批次寫入全部完成！")
            self.btn_import.config(state=tk.NORMAL) 
            self.btn_fire.config(state=tk.NORMAL)
            return

        reg_name, reg_addr, reg_data = self.write_queue.pop(0)
        dev_addr = self.ent_dev.get()
        
        if self._write_reg(dev_addr, reg_addr, reg_data):
            self.master.after(50, self.process_write_queue)
        else:
            self.log_message(f"❌ 寫入失敗中止批次")
            self.btn_import.config(state=tk.NORMAL)
            self.btn_fire.config(state=tk.NORMAL)
            self.write_queue.clear() 

if __name__ == "__main__":
    root = tk.Tk()
    gui = IQS_Universal_GUI(root)
    root.mainloop()