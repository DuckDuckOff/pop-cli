#!/usr/bin/env python3
"""
Pop CLI - Multi-API Crypto & Dev Tool
Run with: python crypto_cli.py [command]
Or through Ollama: ollama run pop-cli "your prompt"
"""

import os
import sys
import json
import subprocess
import requests
from typing import Optional, Dict, Any
from pathlib import Path

# Config
CONFIG_FILE = Path.home() / ".popcli_config.json"

class Colors:
    RESET = "\033[0m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"

def load_config() -> Dict:
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text())
    return {}

def save_config(config: Dict):
    CONFIG_FILE.write_text(json.dumps(config, indent=2))

def get_env(key: str, default: str = "") -> str:
    return os.environ.get(key, default)

def print_success(msg): print(f"{Colors.GREEN}✓ {msg}{Colors.RESET}")
def print_error(msg): print(f"{Colors.RED}✗ {msg}{Colors.RESET}")
def print_info(msg): print(f"{Colors.CYAN}ℹ {msg}{Colors.RESET}")
def print_header(msg): print(f"\n{Colors.MAGENTA}═══ {msg} ═══{Colors.RESET}\n")

# ==================== CRYPTO APIs ====================

class CoinbaseAPI:
    """Coinbase API wrapper"""
    
    def __init__(self, api_key: str = None, api_secret: str = None):
        self.api_key = api_key or get_env("COINBASE_API_KEY")
        self.api_secret = api_secret or get_env("COINBASE_API_SECRET")
        self.base_url = "https://api.coinbase.com"
    
    def get_price(self, symbol: str) -> Optional[float]:
        try:
            resp = requests.get(f"{self.base_url}/v2/prices/{symbol}/USD")
            return float(resp.json()["data"]["amount"])
        except Exception as e:
            print_error(f"Coinbase: {e}")
            return None
    
    def get_portfolio(self):
        """Get portfolio balances"""
        print_info("Use Coinbase SDK: pip install coinbase-sdk")
        return None

class CurveAPI:
    """Curve Finance API"""
    
    def __init__(self):
        self.base_url = "https://api.curve.fi"
    
    def get_pools(self):
        try:
            resp = requests.get(f"{self.base_url}/getPools", timeout=10)
            return resp.json().get("data", {})
        except Exception as e:
            print_error(f"Curve: {e}")
            return None
    
    def get_gauge_weights(self):
        try:
            resp = requests.get(f"{self.base_url}/getGaugeWeights", timeout=10)
            return resp.json().get("data", {})
        except Exception as e:
            print_error(f"Curve: {e}")
            return None

class HyperliquidAPI:
    """Hyperliquid API"""
    
    def __init__(self, private_key: str = None):
        self.private_key = private_key or get_env("HYPERLIQUID_PRIVATE_KEY")
        self.base_url = "https://api.hyperliquid.xyz"
    
    def get_markets(self):
        try:
            resp = requests.post(f"{self.base_url}/info", 
                                json={"type": "meta"}, timeout=10)
            return resp.json()
        except Exception as e:
            print_error(f"Hyperliquid: {e}")
            return None
    
    def get_user_state(self, address: str):
        try:
            resp = requests.post(f"{self.base_url}/info",
                                json={"type": "userState", "user": address}, timeout=10)
            return resp.json()
        except Exception as e:
            print_error(f"Hyperliquid: {e}")
            return None

class DuneAPI:
    """Dune Analytics API"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or get_env("DUNE_API_KEY")
        self.base_url = "https://api.dune.com/api/v1"
    
    def run_query(self, query_id: int) -> Optional[Dict]:
        if not self.api_key:
            print_error("Dune API key required (set DUNE_API_KEY)")
            return None
        try:
            resp = requests.get(
                f"{self.base_url}/query/{query_id}/results",
                headers={"x-dune-api-key": self.api_key},
                timeout=30
            )
            return resp.json()
        except Exception as e:
            print_error(f"Dune: {e}")
            return None
    
    def execute_query(self, query_id: int) -> Optional[str]:
        if not self.api_key:
            print_error("Dune API key required")
            return None
        try:
            resp = requests.post(
                f"{self.base_url}/query/{query_id}/execute",
                headers={"x-dune-api-key": self.api_key}
            )
            return resp.json().get("execution_id")
        except Exception as e:
            print_error(f"Dune: {e}")
            return None

# ==================== DEV APIs ====================

class GitTool:
    """Git operations wrapper"""
    
    def run(self, *args) -> str:
        try:
            result = subprocess.run(["git"] + list(args), 
                                  capture_output=True, text=True)
            return result.stdout or result.stderr
        except Exception as e:
            return f"Error: {e}"
    
    def status(self):
        return self.run("status", "-s")
    
    def log(self, n: int = 10):
        return self.run("log", f"-{n}", "--oneline")
    
    def diff(self):
        return self.run("diff")
    
    def branch(self):
        return self.run("branch", "-a")
    
    def recent_commits(self, n: int = 5):
        return self.run("log", f"-{n}", "--pretty=format:%h %s")

class VercelTool:
    """Vercel CLI wrapper"""
    
    def __init__(self, token: str = None):
        self.token = token or get_env("VERCEL_TOKEN")
        self.base_url = "https://api.vercel.com"
    
    def list_deployments(self, project: str = None):
        if not self.token:
            print_error("Vercel token required (set VERCEL_TOKEN)")
            return None
        try:
            url = f"{self.base_url}/v6/deployments"
            params = {"project": project} if project else {}
            resp = requests.get(url, headers={"Authorization": f"Bearer {self.token}"}, 
                              params=params, timeout=10)
            return resp.json().get("deployments", [])
        except Exception as e:
            print_error(f"Vercel: {e}")
            return None
    
    def get_project(self, project_name: str):
        if not self.token:
            print_error("Vercel token required")
            return None
        try:
            resp = requests.get(
                f"{self.base_url}/v6/projects/{project_name}",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10
            )
            return resp.json()
        except Exception as e:
            print_error(f"Vercel: {e}")
            return None

class RailwayTool:
    """Railway CLI wrapper"""
    
    def __init__(self, token: str = None):
        self.token = token or get_env("RAILWAY_TOKEN")
        self.base_url = "https://backboard.railway.app/project/v2"
    
    def list_services(self, project_id: str = None):
        if not self.token:
            print_error("Railway token required (set RAILWAY_TOKEN)")
            return None
        if not project_id:
            print_error("Project ID required")
            return None
        try:
            resp = requests.get(
                f"{self.base_url}/services/{project_id}",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10
            )
            return resp.json()
        except Exception as e:
            print_error(f"Railway: {e}")
            return None
    
    def get_deployments(self, service_id: str):
        if not self.token:
            return None
        try:
            resp = requests.get(
                f"{self.base_url}/deployments/{service_id}",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10
            )
            return resp.json()
        except Exception as e:
            print_error(f"Railway: {e}")
            return None

# ==================== FUN TOOLS ====================

class FunTools:
    """Creative & fun utilities"""
    
    @staticmethod
    def ascii_art(text: str) -> str:
        import random
        chars = list(text.upper())
        art = []
        for char in chars:
            if char.isalpha():
                rows = [
                    " ┐ ",
                    " │ ",
                    " └─",
                    " ┌─",
                    " ─ ",
                    " │ ",
                ]
                art.append(random.choice(rows))
            elif char == " ":
                art.append("   ")
            else:
                art.append(f" {char} ")
        return "".join(art)
    
    @staticmethod
    def random_emoji() -> str:
        import random
        emojis = ["🚀", "💎", "🔥", "✨", "🌈", "🎯", "💰", "🔮", "🎨", "🎮"]
        return random.choice(emojis)
    
    @staticmethod
    def quote() -> str:
        import random
        quotes = [
            "Build in public. Ship fast. Iterate.",
            "The best way to predict the future is to build it.",
            "Ship is the word.",
            "Done is better than perfect.",
            "Code is poetry.",
            "Web3 is the future.",
        ]
        return random.choice(quotes)
    
    @staticmethod
    def cow_say(text: str) -> str:
        return f"""
        {text}
           \\
            \\
               __
              /  \\
             |  @|__ 
             |     \\
            /|     |\\
           / |     | \\
          |__|     |__|
        """
    
    @staticmethod
    def countdown(seconds: int = 10):
        import time
        for i in range(seconds, 0, -1):
            print(f"\r{i}... ", end="", flush=True)
            time.sleep(1)
        print("\n🚀 GO!")

# ==================== MAIN CLI ====================

def help_menu():
    return """
╔═══════════════════════════════════════════════════════════════╗
║                     POP CLI - Available Commands              ║
╠═══════════════════════════════════════════════════════════════╣
║ CRYPTO                                                            ║
║   coinbase price <symbol>    - Get crypto price (BTC, ETH...)   ║
║   curve pools                - List Curve Finance pools         ║
║   curve gauges               - Get gauge weights                ║
║   hyperliquid markets        - List Hyperliquid markets         ║
║   hyperliquid state <addr>   - Get user state                   ║
║   dune run <query_id>        - Run Dune query                   ║
║   dune execute <query_id>   - Execute Dune query               ║
║                                                                    ║
║ DEV TOOLS                                                         ║
║   git status                 - Git status                       ║
║   git log                    - Recent commits                   ║
║   git diff                   - Show changes                     ║
║   git branch                 - List branches                    ║
║   vercel list                - List deployments                 ║
║   vercel project <name>     - Get project info                 ║
║   railway services <proj_id>- List Railway services             ║
║                                                                    ║
║ FUN                                                               ║
║   ascii <text>               - ASCII art generator               ║
║   emoji                      - Random emoji                      ║
║   quote                      - Random dev quote                 ║
║   cow <text>                 - Cow say!                          ║
║   countdown                  - Countdown timer                   ║
║                                                                    ║
║ UTILITY                                                           ║
║   config                     - Show/set config                  ║
║   env                        - List environment vars             ║
║   help                       - Show this menu                   ║
╚═══════════════════════════════════════════════════════════════╝

Examples:
  python crypto_cli.py coinbase price BTC
  python crypto_cli.py git log
  python crypto_cli.py quote
  python crypto_cli.py hyperliquid markets
"""

def run_command(args):
    if not args:
        print(help_menu())
        return
    
    cmd = args[0].lower()
    subcmd = args[1] if len(args) > 1 else None
    
    # Crypto
    if cmd == "coinbase" and subcmd == "price":
        api = CoinbaseAPI()
        symbol = args[2].upper() if len(args) > 2 else "BTC"
        price = api.get_price(symbol)
        if price:
            print_success(f"{symbol}: ${price:,.2f}")
    
    elif cmd == "curve" and subcmd == "pools":
        print_header("Curve Pools")
        api = CurveAPI()
        pools = api.get_pools()
        if pools:
            print(f"Found {len(pools)} pools")
    
    elif cmd == "curve" and subcmd == "gauges":
        print_header("Curve Gauge Weights")
        api = CurveAPI()
        data = api.get_gauge_weights()
        if data:
            print("Gauge weights retrieved")
    
    elif cmd == "hyperliquid" and subcmd == "markets":
        print_header("Hyperliquid Markets")
        api = HyperliquidAPI()
        data = api.get_markets()
        if data:
            print(json.dumps(data, indent=2)[:500])
    
    elif cmd == "hyperliquid" and subcmd == "state":
        addr = args[2] if len(args) > 2 else None
        if addr:
            api = HyperliquidAPI()
            data = api.get_user_state(addr)
            if data:
                print(json.dumps(data, indent=2)[:500])
        else:
            print_error("Usage: hyperliquid state <address>")
    
    elif cmd == "dune" and subcmd == "run":
        query_id = args[2] if len(args) > 2 else None
        if query_id:
            api = DuneAPI()
            result = api.run_query(int(query_id))
            if result:
                print(json.dumps(result, indent=2)[:1000])
        else:
            print_error("Usage: dune run <query_id>")
    
    elif cmd == "dune" and subcmd == "execute":
        query_id = args[2] if len(args) > 2 else None
        if query_id:
            api = DuneAPI()
            exec_id = api.execute_query(int(query_id))
            if exec_id:
                print_success(f"Execution ID: {exec_id}")
        else:
            print_error("Usage: dune execute <query_id>")
    
    # Dev Tools
    elif cmd == "git":
        git = GitTool()
        if subcmd == "status":
            print(git.status())
        elif subcmd == "log":
            print(git.log())
        elif subcmd == "diff":
            print(git.diff())
        elif subcmd == "branch":
            print(git.branch())
        else:
            print_error(f"Unknown git command: {subcmd}")
    
    elif cmd == "vercel":
        vercel = VercelTool()
        if subcmd == "list":
            print_header("Vercel Deployments")
            deps = vercel.list_deployments()
            if deps:
                for d in deps[:5]:
                    print(f"  {d.get('name', '?')} - {d.get('state', '?')}")
        elif subcmd == "project" and args[2]:
            proj = vercel.get_project(args[2])
            if proj:
                print(json.dumps(proj, indent=2)[:500])
        else:
            print_error("Usage: vercel list | project <name>")
    
    elif cmd == "railway":
        railway = RailwayTool()
        if subcmd == "services" and args[2]:
            services = railway.list_services(args[2])
            if services:
                print(json.dumps(services, indent=2)[:500])
        else:
            print_error("Usage: railway services <project_id>")
    
    # Fun
    elif cmd == "ascii" and subcmd:
        print(FunTools.ascii_art(" ".join(args[1:])))
    
    elif cmd == "emoji":
        print(FunTools.random_emoji())
    
    elif cmd == "quote":
        print(f'"{FunTools.quote()}"')
    
    elif cmd == "cow" and subcmd:
        print(FunTools.cow_say(" ".join(args[1:])))
    
    elif cmd == "countdown":
        FunTools.countdown()
    
    # Utility
    elif cmd == "config":
        config = load_config()
        print(json.dumps(config, indent=2))
    
    elif cmd == "env":
        print_header("Environment Variables")
        for key in ["COINBASE_API_KEY", "DUNE_API_KEY", "VERCEL_TOKEN", "RAILWAY_TOKEN", "HYPERLIQUID_PRIVATE_KEY"]:
            val = get_env(key)
            status = Colors.GREEN + "set" + Colors.RESET if val else Colors.RED + "not set" + Colors.RESET
            print(f"  {key}: {status}")
    
    elif cmd == "help":
        print(help_menu())
    
    else:
        print_error(f"Unknown command: {cmd}")
        print("Run 'python crypto_cli.py help' for options")

if __name__ == "__main__":
    run_command(sys.argv[1:])