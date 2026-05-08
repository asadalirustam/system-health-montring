"""
============================================================
  SYSTEM HEALTH MONITORING SYSTEM (V2 - SIMPLIFIED)
  --------------------------------------------------
  Features: CPU, RAM, Disk monitoring | 5s Live Refresh
============================================================
"""

import os
import time
import psutil
import platform
from abc import ABC, abstractmethod
from datetime import datetime

# --- COLOR UTILITY ---
class Color:
    RESET, BOLD = "\033[0m", "\033[1m"
    RED, GREEN, YELLOW, CYAN, MAGENTA = "\033[91m", "\033[92m", "\033[93m", "\033[96m", "\033[95m"

    @staticmethod
    def out(text, color): return f"{color}{text}{Color.RESET}"

# --- LOGGER (File Handling Concept) ---
class Logger:
    def __init__(self, file="system_health_log.txt"):
        self.file = file

    def log(self, msg):
        """Append to file (File Handling: 'a' mode)"""
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with open(self.file, "a", encoding="utf-8") as f:
                f.write(f"[{ts}] {msg}\n")
        except: pass

    def read_logs(self, lines=5):
        """Read from file (File Handling: 'r' mode)"""
        try:
            if not os.path.exists(self.file):
                return ["No logs found."]
            with open(self.file, "r", encoding="utf-8") as f:
                content = f.readlines()
                return content[-lines:] if content else ["Log is empty."]
        except Exception as e:
            return [f"Error reading logs: {e}"]

    def clear_logs(self):
        """Write to file to clear it (File Handling: 'w' mode)"""
        try:
            with open(self.file, "w", encoding="utf-8") as f:
                f.write("") # Overwrite with empty string
        except: pass

# --- BASE MONITOR (Abstraction) ---
class SystemMonitor(ABC):
    def __init__(self, name):
        self.name = name

    @abstractmethod
    def get_usage(self): pass

    def _bar(self, pct, color):
        filled = int(30 * pct / 100)
        return f"{color}{'█' * filled}{Color.RESET}{'░' * (30 - filled)}"

    def display(self):
        val = self.get_usage()
        color = Color.GREEN if val < 50 else (Color.YELLOW if val < 80 else Color.RED)
        print(f"  {Color.out(self.name, Color.CYAN + Color.BOLD)}")
        print(f"  [{self._bar(val, color)}] {color}{val:.1f}%{Color.RESET}\n")
        return val

# --- CHILD MONITORS (Inheritance/Polymorphism) ---
class CPUMonitor(SystemMonitor):
    def __init__(self): super().__init__("CPU")
    def get_usage(self): return psutil.cpu_percent(interval=0.5)

class RAMMonitor(SystemMonitor):
    def __init__(self): super().__init__("RAM")
    def get_usage(self): return psutil.virtual_memory().percent

class DiskMonitor(SystemMonitor):
    def __init__(self): super().__init__("Disk")
    def get_usage(self): return psutil.disk_usage("/").percent

# --- APP LOGIC ---
def clear(): os.system("cls" if os.name == "nt" else "clear")

def move_to_top(): print("\033[H", end="") # Moves cursor to top-left without clearing buffer

def print_header(title):
    print(Color.out(f"\n  {'='*45}", Color.CYAN))
    print(Color.out(f"  {title.center(43)}", Color.CYAN + Color.BOLD))
    print(Color.out(f"  {'='*45}\n", Color.CYAN))

def monitor_loop(monitors, logger):
    """Runs continuously until user stops it."""
    clear() # Clear once at the start
    try:
        while True:
            move_to_top() # Re-position cursor to top instead of clearing
            print_header("LIVE MONITORING (Press Ctrl+C to stop)")
            for m in monitors:
                usage = m.display()
                logger.log(f"{m.name}: {usage}%")
            time.sleep(1)
    except KeyboardInterrupt:
        pass # Catch Ctrl+C and return to menu

def main():
    if os.name == "nt": os.system("color")
    monitors = {"1": CPUMonitor(), "2": RAMMonitor(), "3": DiskMonitor()}
    logger = Logger()

    while True:
        clear()
        print_header("SYSTEM HEALTH MENU")
        print(f"  {Color.out('1.', Color.GREEN)} CPU Usage")
        print(f"  {Color.out('2.', Color.GREEN)} RAM Usage")
        print(f"  {Color.out('3.', Color.GREEN)} Disk Usage")
        print(f"  {Color.out('4.', Color.GREEN)} Dashboard (All)")
        print(f"  {Color.out('5.', Color.GREEN)} System Info")
        print(f"  {Color.out('6.', Color.YELLOW)} View Logs (File Handling)")
        print(f"  {Color.out('7.', Color.YELLOW)} Clear Logs (File Handling)")
        print(f"  {Color.out('0.', Color.RED)} Exit")
        
        choice = input(f"\n  {Color.BOLD}Select option: {Color.RESET}").strip()

        if choice in monitors:
            monitor_loop([monitors[choice]], logger)
        elif choice == "4":
            monitor_loop(list(monitors.values()), logger)
        elif choice == "5":
            clear()
            print_header("SYSTEM INFO")
            print(f"  OS: {platform.system()} {platform.release()}")
            print(f"  Cores: {psutil.cpu_count()}")
            print(f"  RAM: {psutil.virtual_memory().total / (1024**3):.2f} GB")
            input(f"\n  {Color.BOLD}Press Enter to return...{Color.RESET}")
        elif choice == "6":
            clear()
            print_header("RECENT LOGS")
            logs = logger.read_logs(10)
            for line in logs:
                print(f"  {line.strip()}")
            input(f"\n  {Color.BOLD}Press Enter to return...{Color.RESET}")
        elif choice == "7":
            logger.clear_logs()
            print(Color.out("\n  Logs cleared successfully!", Color.GREEN))
            time.sleep(1.5)
        elif choice == "0":
            print(Color.out("\n  Exiting... Goodbye! 👋\n", Color.MAGENTA))
            break
        else:
            print(Color.out("  Invalid Choice!", Color.RED))
            time.sleep(1)

if __name__ == "__main__":
    main()
