import os
import re
import socket
import json
import time
import sys
import uuid
from typing import Optional
import requests
import urllib3

# Suppress insecure request warnings safely
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class Colors:
    """Utility class for terminal text color formatting."""
    GREEN = "\033[1;32m"
    YELLOW = "\033[1;33m"
    RED = "\033[1;31m"
    WHITE = "\033[1;37m"
    CYAN = "\033[1;36m"
    MAGENTA = "\033[1;35m"
    GRAY = "\033[1;90m"
    RESET = "\033[0m"


class WiFiBypassTool:
    FIXED_URL = (
        "https://portal-as.ruijienetworks.com/api/auth/wifidog?stage=portal&"
        "gw_id=984a6b9da30e&gw_sn=H1TA1EN003183&gw_address=192.168.110.1&"
        "gw_port=2060&ip=192.168.110.189&mac=88:2f:92:d4:c9:e0&slot_num=14&"
        "nasip=192.168.1.198&ssid=VLAN233&ustate=0&mac_req=1&url=http%3A%2F%2F192.168.0.1%2F&"
        "chap_id=%5C361&chap_challenge=%5C155%5C234%5C000%5C201%5C352%5C275%5C342%5C210%5C202%5C327%5C272%5C071%5C026%5C330%5C115%5C266"
    )
    
    AUTH_ENDPOINT = "https://portal-as.ruijienetworks.com/api/auth/voucher/?lang=en_US"
    USER_AGENT = (
        "Mozilla/5.0 (Linux; Android 12; K) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/139.0.0.0 Mobile Safari/537.36"
    )

    def __init__(self) -> None:
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.USER_AGENT,
            'Accept': 'application/json, text/plain, */*',
            'Connection': 'keep-alive'
        })
        self.session.verify = False

    @staticmethod
    def clear_screen() -> None:
        os.system('clear' if os.name == 'posix' else 'cls')

    @staticmethod
    def animate_text(text: str, delay: float = 0.01) -> None:
        for char in text:
            sys.stdout.write(char)
            sys.stdout.flush()
            time.sleep(delay)
        print()

    @staticmethod
    def detect_mac_address() -> str:
        try:
            mac_num = hex(uuid.getnode())[2:].zfill(12)
            formatted_mac = ":".join(mac_num[i:i+2] for i in range(0, 12, 2))
            if len(formatted_mac) == 17:
                return formatted_mac
        except Exception:
            pass
        return "88:2f:92:d4:c9:e0"

    @staticmethod
    def detect_gateway_ip() -> str:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            
            ip_parts = local_ip.split('.')
            if ip_parts[0] in ["192", "10", "172"]:
                ip_parts[-1] = "1"
                return ".".join(ip_parts)
        except Exception:
            pass
        return "192.168.110.1"

    @staticmethod
    def animate_loading_bar(duration: float = 1.0, description: str = "Processing") -> None:
        frames = [
            f"{Colors.RED}██░░░░░░░░ 20%",
            f"{Colors.YELLOW}██████░░░░ 60%",
            f"{Colors.GREEN}██████████ 100%"
        ]
        
        interval = duration / len(frames)
        for frame in frames:
            sys.stdout.write(f"\r {Colors.CYAN}⚙ {Colors.WHITE}{description:<22} {frame}{Colors.RESET}")
            sys.stdout.flush()
            time.sleep(interval)
        sys.stdout.write(f"\r {Colors.GREEN}✔ {Colors.WHITE}{description:<22} {Colors.GREEN}[ COMPLETE ]{Colors.RESET}\n")
        sys.stdout.flush()

    def print_banner(self) -> None:
        c, r, y, g, m, w, gray = Colors.CYAN, Colors.RED, Colors.YELLOW, Colors.GREEN, Colors.MAGENTA, Colors.WHITE, Colors.GRAY
        
        # 78 Characters Width Layout
        print(f"{c}╭" + "─" * 76 + f"╮")
        print(f"{c}│{r}   ███████╗██╗      ██████╗ ███╗   ██╗███╗   ███╗██╗   ██╗███████╗██╗  ██╗   {c}│")
        print(f"{c}│{r}   ██╔════╝██║     ██╔═══██╗████╗  ██║████╗ ████║██║   ██║██╔════╝██║ ██╔╝   {c}│")
        print(f"{c}│{y}   █████╗  ██║     ██║   ██║██╔██╗ ██║██╔████╔██║██║   ██║███████╗█████╔╝    {c}│")
        print(f"{c}│{y}   ██╔══╝  ██║     ██║   ██║██║╚██╗██║██║╚██╔╝██║██║   ██║╚════██║██╔═██╗    {c}│")
        print(f"{c}│{g}   ███████╗███████╗╚██████╔╝██║ ╚████║██║ ╚═╝ ██║╚██████╔╝███████║██║  ██╗   {c}│")
        print(f"{c}│{g}   ╚══════╝╚══════╝ ╚═════╝ ╚═╝  ╚═══╝╚═╝     ╚═╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝   {c}│")
        print(f"{c}├" + "─" * 76 + f"┤")
        print(f"{c}│{m}                       ✦  ELONMUSK WI-FI BYPASS  ✦                         {c}│")
        print(f"{c}│{gray}  Developer : {w}JOHN KO | @JohnKo{gray}         Community : {w}t.me/starlinkfreezone{gray}     {c}│")
        print(f"{c}╰" + "─" * 76 + f"╯{w}\n")

    def _replace_mac(self, url: str, new_mac: str) -> str:
        return re.sub(r'([?&]mac=)[^&]*', r'\g<1>' + new_mac, url)

    def get_session_id(self, session_url: str, mac_address: str) -> Optional[str]:
        final_url = self._replace_mac(session_url, mac_address)
        headers = {'Referer': final_url}
        try:
            response = self.session.get(final_url, headers=headers, timeout=10, allow_redirects=True)
            match = re.search(r"[?&]sessionId=([a-zA-Z0-9\-_\.]+)", response.url)
            return match.group(1) if match else None
        except requests.RequestException as e:
            print(f" {Colors.RED}✖ Error (Session Get): {e}{Colors.WHITE}")
            return None

    def login_voucher(self, session_id: str, voucher: str) -> Optional[str]:
        payload = {
            "accessCode": voucher,
            "sessionId": session_id,
            "apiVersion": 1
        }
        headers = {
            "Content-Type": "application/json",
            "Origin": "https://portal-as.ruijienetworks.com",
            "Referer": f"https://portal-as.ruijienetworks.com/download/static/maccauth/src/index.html?sessionId={session_id}",
        }
        try:
            response = self.session.post(self.AUTH_ENDPOINT, json=payload, headers=headers, timeout=10)
            try:
                res_data = response.json()
                if "data" in res_data and "token" in res_data["data"]:
                    return res_data["data"]["token"]
            except (json.JSONDecodeError, TypeError, KeyError):
                pass
            
            match = re.search(r'token=([^&"\']+)', response.text)
            return match.group(1) if match else None
        except requests.RequestException as e:
            print(f" {Colors.RED}✖ Auth Center Error: {e}{Colors.WHITE}")
            return None

    def execute_bypass(self) -> None:
        self.clear_screen()
        self.print_banner()
        
        session_url = self.FIXED_URL
        mac_address = self.detect_mac_address()
        gateway_ip = self.detect_gateway_ip()
        
        # Environment Section Panel
        print(f" {Colors.CYAN}╭─[ System Information ]" + "─" * 52)
        print(f" {Colors.CYAN}│ {Colors.WHITE}Local MAC Target {Colors.GRAY}➜  {Colors.YELLOW}{mac_address:<22} {Colors.CYAN}│ {Colors.WHITE}Gateway Target {Colors.GRAY}➜  {Colors.YELLOW}{gateway_ip}")
        print(f" {Colors.CYAN}╰" + "─" * 74 + "\n")
        
        print(f" {Colors.YELLOW}➜  အချက်အလက်များ ဖြည့်စွက်ရန်{Colors.WHITE}")
        voucher = input(f" {Colors.GREEN}🔔 Voucher Code : {Colors.WHITE}").strip()

        if not voucher:
            print(f"\n {Colors.RED}✖ Error: Voucher Code မဖြစ်မနေ ထည့်သွင်းပေးရပါမည်။{Colors.WHITE}")
            return

        print()
        self.animate_loading_bar(duration=0.6, description="Initializing Pipeline")
        self.animate_loading_bar(duration=0.6, description="Requesting Session ID")

        session_id = self.get_session_id(session_url, mac_address)
        if not session_id:
            print(f"\n {Colors.RED}✖ Bypass Failed: Portal API နှင့် ချိတ်ဆက်၍မရပါ။{Colors.WHITE}")
            return
        print(f" {Colors.GREEN}✔ Inactive Token Received: {Colors.WHITE}{session_id[:25]}...")
            
        active_session_id = self.login_voucher(session_id, voucher)
        if not active_session_id:
            print(f"\n {Colors.RED}✖ Bypass Failed: Voucher သက်တမ်းမရှိပါ (သို့) ပယ်ဖျက်ခံထားရသည်။{Colors.WHITE}")
            return
        print(f" {Colors.GREEN}✔ Active Authentication ID: {Colors.WHITE}{active_session_id[:25]}...")

        params = {
            'token': active_session_id,
            'phoneNumber': 'JohnKoUser',
        }
        
        try:
            final_req_url = f'http://{gateway_ip}:2060/wifidog/auth'
            response = self.session.get(final_req_url, params=params, timeout=10)
            
            success_conditions = ["baidu.com", "success.html", "success", "ok"]
            is_success_text = any(cond in response.url.lower() or cond in response.text.lower() for cond in success_conditions)
            
            if is_success_text or response.status_code in [200, 204]:
                print(f"\n {Colors.GREEN}╭" + "─" * 74 + "╮")
                self.animate_text(f" {Colors.GREEN}│ ✔ Internet Bypass Successful! အင်တာနက် အသုံးပြုနိုင်ပါပြီ။{' ' * 19}│", delay=0.005)
                print(f" {Colors.GREEN}╰" + "─" * 74 + "╯")
            else:
                print(f"\n {Colors.RED}✖ Internet Bypass Failed: Gateway မှ ခွင့်ပြုချက် ငြင်းပယ်ထားသည်။{Colors.WHITE}")
        except requests.RequestException as e:
            print(f"\n {Colors.RED}✖ Gateway Client Error: {e}{Colors.WHITE}")
        print()


if __name__ == "__main__":
    try:
        tool = WiFiBypassTool()
        tool.execute_bypass()
    except KeyboardInterrupt:
        print(f"\n\n {Colors.RED}⚠ လုပ်ငန်းစဉ်ကို အသုံးပြုသူမှ ရပ်တန့်လိုက်ပါသည်။ Exiting...{Colors.WHITE}\n")
