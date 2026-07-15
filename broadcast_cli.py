#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
我的世界基岩版 - 自动广播命令行工具
支持配置管理，窗口选择，Ctrl+Alt+Q 热键退出
"""

import os
import sys
import json
import time
import random
import ctypes
from ctypes import wintypes
import pyperclip
import pygetwindow as gw
import keyboard  # 用于热键监听

# ========== 免责声明 ==========
def show_disclaimer():
    print("\n" + "=" * 60)
    print("⚠️  免责声明".center(60))
    print("=" * 60)
    print("本工具通过模拟键盘输入实现自动发送聊天消息。")
    print("使用本工具可能违反《我的世界》用户协议及网易游戏规定。")
    print("使用者需自行承担一切后果（包括但不限于账号封禁）。")
    print("作者不承担任何因使用本工具引起的法律责任。")
    print("=" * 60)
    print("输入 y 表示你已阅读并同意以上条款，否则输入 n 退出。")
    choice = input("> ").strip().lower()
    if choice != 'y':
        print("已退出。")
        sys.exit(0)

# ========== Windows API 定义 ==========
user32 = ctypes.windll.user32
user32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
user32.FindWindowW.restype = wintypes.HWND
user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.SetForegroundWindow.restype = wintypes.BOOL
user32.ShowWindow.argtypes = [wintypes.HWND, wintypes.INT]
user32.ShowWindow.restype = wintypes.BOOL
user32.GetForegroundWindow.argtypes = []
user32.GetForegroundWindow.restype = wintypes.HWND

SW_RESTORE = 9
INPUT_KEYBOARD = 1
KEYEVENTF_KEYDOWN = 0x0000
KEYEVENTF_KEYUP = 0x0002

class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_void_p)
    ]

class INPUT_UNION(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT)]

class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("union", INPUT_UNION)]

user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
user32.SendInput.restype = wintypes.UINT

def send_key(vk_code, press=True):
    """模拟按键按下或释放"""
    inputs = (INPUT * 1)()
    inputs[0].type = INPUT_KEYBOARD
    inputs[0].union.ki.wVk = vk_code
    inputs[0].union.ki.dwFlags = KEYEVENTF_KEYDOWN if press else KEYEVENTF_KEYUP
    user32.SendInput(1, inputs, ctypes.sizeof(INPUT))

def send_ctrl_v(turbo=False):
    """模拟 Ctrl+V，turbo=True 时无内部延迟"""
    send_key(0x11, True)   # Ctrl 按下
    if not turbo: time.sleep(0.02)
    send_key(0x56, True)   # V 按下
    if not turbo: time.sleep(0.02)
    send_key(0x56, False)  # V 释放
    if not turbo: time.sleep(0.02)
    send_key(0x11, False)  # Ctrl 释放
    if not turbo: time.sleep(0.02)

def activate_window(hwnd):
    if not hwnd:
        return False
    user32.ShowWindow(hwnd, SW_RESTORE)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.1)
    return True

def is_window_foreground(hwnd):
    return user32.GetForegroundWindow() == hwnd

# ========== 核心发送函数 ==========
def send_message(msg, open_chat_each=True, turbo=False):
    try:
        pyperclip.copy(msg)
        if not turbo: time.sleep(0.05)

        if open_chat_each:
            send_key(ord('T'), True)
            if not turbo: time.sleep(0.05)
            send_key(ord('T'), False)
            if not turbo: time.sleep(0.05)

        send_ctrl_v(turbo)  # 传递 turbo 参数

        send_key(0x0D, True)   # Enter 按下
        if not turbo: time.sleep(0.02)
        send_key(0x0D, False)  # Enter 释放
        if not turbo: time.sleep(0.02)

        return True
    except Exception as e:
        print(f"[错误] 发送失败: {e}")
        return False

# ========== 配置管理（保持不变） ==========
PROFILES_DIR = "profiles"

def ensure_profiles_dir():
    if not os.path.exists(PROFILES_DIR):
        os.makedirs(PROFILES_DIR)

def list_profiles():
    if not os.path.exists(PROFILES_DIR):
        return []
    return [f for f in os.listdir(PROFILES_DIR) if f.endswith('.json')]

def load_profile(filename):
    path = os.path.join(PROFILES_DIR, filename)
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return None

def save_profile(name, messages):
    ensure_profiles_dir()
    safe_name = name.replace(" ", "_") + ".json"
    path = os.path.join(PROFILES_DIR, safe_name)
    data = {"name": name, "messages": messages}
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[保存] 配置文件已保存为 {safe_name}")

def delete_profile(filename):
    path = os.path.join(PROFILES_DIR, filename)
    if os.path.exists(path):
        os.remove(path)
        print(f"[删除] 已删除 {filename}")
    else:
        print("[错误] 文件不存在。")

def modify_profile(filename):
    profile = load_profile(filename)
    if not profile:
        print("[错误] 无法加载配置文件。")
        return
    print(f"\n当前配置 '{profile['name']}' 的消息列表：")
    for i, msg in enumerate(profile['messages'], 1):
        print(f"  {i}. {msg}")
    print("\n请选择操作：")
    print("1. 追加消息")
    print("2. 删除指定消息")
    print("3. 修改指定消息")
    print("4. 清空所有消息")
    print("5. 返回上级菜单")
    choice = input("请输入选项 (1-5): ").strip()
    if choice == '1':
        new_msg = input("请输入要追加的消息: ").strip()
        if new_msg:
            profile['messages'].append(new_msg)
            save_profile(profile['name'], profile['messages'])
            print("[修改] 已追加消息。")
    elif choice == '2':
        try:
            idx = int(input("请输入要删除的消息序号: ")) - 1
            if 0 <= idx < len(profile['messages']):
                removed = profile['messages'].pop(idx)
                save_profile(profile['name'], profile['messages'])
                print(f"[修改] 已删除消息: {removed}")
            else:
                print("[错误] 序号无效。")
        except:
            print("[错误] 请输入有效数字。")
    elif choice == '3':
        try:
            idx = int(input("请输入要修改的消息序号: ")) - 1
            if 0 <= idx < len(profile['messages']):
                new_text = input("请输入新的消息内容: ").strip()
                if new_text:
                    profile['messages'][idx] = new_text
                    save_profile(profile['name'], profile['messages'])
                    print("[修改] 消息已更新。")
            else:
                print("[错误] 序号无效。")
        except:
            print("[错误] 请输入有效数字。")
    elif choice == '4':
        confirm = input("确定要清空所有消息吗？(y/n): ").strip().lower()
        if confirm == 'y':
            profile['messages'] = []
            save_profile(profile['name'], profile['messages'])
            print("[修改] 已清空所有消息。")
    else:
        print("返回上级菜单。")

def view_profiles():
    files = list_profiles()
    if not files:
        print("当前没有配置文件。")
        return
    print("\n所有配置文件：")
    for i, f in enumerate(files, 1):
        profile = load_profile(f)
        if profile:
            print(f"  {i}. {profile['name']} (共 {len(profile['messages'])} 条消息)")
        else:
            print(f"  {i}. {f} (加载失败)")

# ========== 配置文件管理菜单 ==========
def config_menu():
    while True:
        print("\n" + "=" * 40)
        print("配置文件管理".center(40))
        print("=" * 40)
        print("1. 查看所有配置文件")
        print("2. 新建配置文件")
        print("3. 删除配置文件")
        print("4. 修改配置文件")
        print("5. 返回主菜单")
        choice = input("请选择 (1-5): ").strip()
        if choice == '1':
            view_profiles()
        elif choice == '2':
            name = input("请输入新配置文件的名称: ").strip()
            if not name:
                print("[错误] 名称不能为空。")
                continue
            print("请输入消息（每行一条，空行结束）：")
            msgs = []
            while True:
                line = input().strip()
                if not line:
                    break
                msgs.append(line)
            if msgs:
                save_profile(name, msgs)
            else:
                print("[提示] 未输入任何消息，未保存。")
        elif choice == '3':
            files = list_profiles()
            if not files:
                print("没有配置文件可删除。")
                continue
            print("已有配置文件：")
            for i, f in enumerate(files, 1):
                print(f"  {i}. {f}")
            try:
                idx = int(input("请输入要删除的序号: ")) - 1
                if 0 <= idx < len(files):
                    confirm = input(f"确定要删除 {files[idx]} 吗？(y/n): ").strip().lower()
                    if confirm == 'y':
                        delete_profile(files[idx])
                else:
                    print("[错误] 序号无效。")
            except:
                print("[错误] 请输入有效数字。")
        elif choice == '4':
            files = list_profiles()
            if not files:
                print("没有配置文件可修改。")
                continue
            print("已有配置文件：")
            for i, f in enumerate(files, 1):
                print(f"  {i}. {f}")
            try:
                idx = int(input("请输入要修改的序号: ")) - 1
                if 0 <= idx < len(files):
                    modify_profile(files[idx])
                else:
                    print("[错误] 序号无效。")
            except:
                print("[错误] 请输入有效数字。")
        elif choice == '5':
            break
        else:
            print("[错误] 无效选项，请重新输入。")

# ========== 广播交互流程 ==========
def load_or_create_messages():
    files = list_profiles()
    if files:
        print("\n📂 检测到已有配置文件：")
        for i, f in enumerate(files):
            profile = load_profile(f)
            if profile:
                print(f"  {i+1}. {profile['name']} (共 {len(profile['messages'])} 条)")
            else:
                print(f"  {i+1}. {f} (加载失败)")
        choice = input("是否加载已有配置文件？(y/n，默认n): ").strip().lower()
        if choice == 'y':
            idx = input(f"请输入序号 (1-{len(files)}): ").strip()
            try:
                idx = int(idx) - 1
                profile = load_profile(files[idx])
                if profile:
                    print(f"[加载] 成功加载 '{profile['name']}'，共 {len(profile['messages'])} 条消息。")
                    return profile['messages'], profile['name']
                else:
                    print("[错误] 加载失败。")
            except:
                print("[错误] 无效序号。")
    # 手动输入
    print("\n📝 请输入要发送的消息（每行一条，输入空行结束）：")
    msgs = []
    while True:
        line = input().strip()
        if not line:
            break
        msgs.append(line)
    if not msgs:
        print("[提示] 未输入任何消息，将使用默认示例消息。")
        msgs = ["§6[公告] 欢迎来到服务器！", "§a[通知] 祝大家游戏愉快！"]
    print("\n当前消息列表：")
    for i, msg in enumerate(msgs, 1):
        print(f"  {i}. {msg}")
    save_choice = input("是否保存当前消息列表为配置文件？(y/n): ").strip().lower()
    if save_choice == 'y':
        name = input("请输入配置文件名称（如 '日常问候'）: ").strip()
        if name:
            save_profile(name, msgs)
        else:
            print("[跳过] 未输入名称，不保存。")
    return msgs, None

def get_delay():
    print("\n⏰ 请输入开始延迟（秒，0表示立即开始，支持小数）：")
    while True:
        inp = input("> ").strip()
        try:
            val = float(inp)
            if val >= 0:
                return val
            else:
                print("请输入非负数。")
        except:
            print("请输入有效的数字。")

def get_interval():
    print("\n⏱️  请设置发送间隔（秒，支持小数）：")
    while True:
        inp = input("基础间隔 (如 300): ").strip()
        try:
            base = float(inp)
            if base <= 0:
                print("间隔必须大于0。")
                continue
            break
        except:
            print("请输入有效数字。")
    print("请输入波动范围（秒，实际间隔 = 基础间隔 ± 随机波动）：")
    while True:
        inp = input("波动值 (如 30，表示 ±30秒): ").strip()
        try:
            wave = float(inp)
            if wave < 0:
                print("波动值不能为负。")
                continue
            break
        except:
            print("请输入有效数字。")
    if wave == 0:
        return (base, base)
    else:
        return (max(0.1, base - wave), base + wave)

def select_window():
    print("\n🔍 正在搜索包含 'Minecraft' 的窗口...")
    windows = gw.getWindowsWithTitle('Minecraft')
    if not windows:
        keyword = input("未找到窗口，请输入窗口标题关键词（如 '世界'）: ").strip()
        if keyword:
            windows = gw.getWindowsWithTitle(keyword)
        if not windows:
            print("[错误] 未找到任何匹配窗口，程序退出。")
            sys.exit(1)
    print("\n找到以下窗口：")
    for i, win in enumerate(windows):
        print(f"  {i+1}. {win.title} (HWND: {win._hWnd})")
    while True:
        idx = input(f"请选择窗口序号 (1-{len(windows)}): ").strip()
        try:
            idx = int(idx) - 1
            if 0 <= idx < len(windows):
                return windows[idx]
            else:
                print("序号超出范围。")
        except:
            print("请输入有效数字。")

# ========== 全局停止标志 ==========
stop_flag = False

def on_hotkey():
    global stop_flag
    stop_flag = True
    print("\n[热键] 检测到 Ctrl+Alt+Q，正在停止...")

def broadcast_loop(messages, selected_window, interval_min, interval_max,
                   open_chat_each=True, turbo=False, auto_activate=False):
    global stop_flag
    print("\n🚀 开始广播！")
    if not auto_activate:
        print("⚠️  请确保游戏窗口处于前台（手动点击激活），否则消息可能发送到其他窗口。")
    else:
        print("🔄 自动激活窗口已启用。")
    print("按 Ctrl+Alt+Q 可随时停止广播。")

    keyboard.add_hotkey('ctrl+alt+q', on_hotkey)
    print("[热键] Ctrl+Alt+Q 已注册")

    idx = 0
    try:
        while not stop_flag:
            if not auto_activate:
                if not is_window_foreground(selected_window._hWnd):
                    print("[提示] 当前前台窗口不是目标窗口，请手动点击游戏窗口使其激活，等待2秒...")
                    time.sleep(2)
                    continue
            else:
                if not activate_window(selected_window._hWnd):
                    print("[警告] 激活窗口失败，等待2秒...")
                    time.sleep(2)
                    continue

            msg = messages[idx % len(messages)]
            idx += 1

            ok = send_message(msg, open_chat_each, turbo)
            if ok:
                print(f"[发送] {msg}")
            else:
                print("[警告] 发送失败，等待2秒...")
                time.sleep(2)
                continue

            wait = random.uniform(interval_min, interval_max)
            print(f"[等待] 下次发送将在 {wait:.1f} 秒后")
            remain = wait
            while remain > 0 and not stop_flag:
                time.sleep(min(0.5, remain))
                remain -= 0.5
    except KeyboardInterrupt:
        print("\n[停止] 用户中断，程序退出。")
    finally:
        keyboard.remove_hotkey('ctrl+alt+q')
        print("[热键] 已注销 Ctrl+Alt+Q")

# ========== 主菜单 ==========
def main():
    show_disclaimer()
    print("\n欢迎使用我的世界自动广播工具 (命令行版)")

    while True:
        print("\n" + "=" * 40)
        print("主菜单".center(40))
        print("=" * 40)
        print("1. 编辑配置文件")
        print("2. 开始自动广播")
        print("3. 退出")
        choice = input("请选择 (1-3): ").strip()
        if choice == '1':
            config_menu()
        elif choice == '2':
            messages, _ = load_or_create_messages()
            if not messages:
                print("[错误] 没有消息，无法开始广播。")
                continue

            open_chat = input("\n是否每次发送前按 T 打开聊天栏？(y/n，默认y): ").strip().lower()
            open_chat_each = open_chat != 'n'

            turbo = input("是否开启极速模式（移除内部延迟，风险较高）？(y/n，默认n): ").strip().lower() == 'y'

            auto_activate = input("是否启用自动激活窗口（尝试将窗口置前）？(y/n，默认n): ").strip().lower() == 'y'

            interval_min, interval_max = get_interval()

            selected_window = select_window()
            print(f"已选择窗口: {selected_window.title}")

            delay = get_delay()
            if delay > 0:
                print(f"等待 {delay} 秒后开始... (按 Ctrl+C 或 Ctrl+Alt+Q 取消)")
                time.sleep(delay)

            broadcast_loop(messages, selected_window, interval_min, interval_max,
                           open_chat_each, turbo, auto_activate)
        elif choice == '3':
            print("退出程序。")
            break
        else:
            print("[错误] 无效选项，请重新输入。")

if __name__ == "__main__":
    main() 