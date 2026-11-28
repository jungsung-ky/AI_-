"""
app_ctl.py — 사용자 마우스·키보드와 독립적인 백그라운드 앱 제어기
1. Kilo Desktop(kilo.exe) CLI 직접 제어 (화면/마우스 무간섭)
2. 일반 Windows 앱 UI Automation(UIA) / Win32 백그라운드 제어
"""
import argparse
import subprocess
import sys

KILO_EXE = r"C:\ProgramData\dayily\KiloDesktop\app-1.0.0\resources\kilo\windows-x64-baseline\bin\kilo.exe"


def cmd_kilo(args):
    """Kilo CLI로 직접 명령 실행 (GUI 마우스/키보드 무간섭)."""
    cmd = [KILO_EXE, "run", *args.message]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.stdout:
        print(res.stdout)
    if res.stderr:
        print(res.stderr, file=sys.stderr)
    return res.returncode


def cmd_windows(_args):
    """현재 열려 있는 최상위 앱 창 목록 출력."""
    import uiautomation as auto

    root = auto.GetRootControl()
    for win in root.GetChildren():
        name = (win.Name or "").strip()
        if name:
            print(f"[PID:{win.ProcessId}] {name}")
    return 0


def cmd_type(args):
    """특정 창에 포커스 뺏기 없이 UIA ValuePattern으로 텍스트 입력."""
    import uiautomation as auto

    win = auto.WindowControl(searchDepth=1, SubName=args.window)
    if not win.Exists(1, 0.2):
        print(f"창을 찾을 수 없음: {args.window}", file=sys.stderr)
        return 1

    edit = win.EditControl(searchDepth=10)
    if edit.Exists(1, 0.2):
        vp = edit.GetValuePattern()
        if vp:
            vp.SetValue(args.text)
            print(f"입력 완료 -> [{win.Name}]")
            return 0

    print("편집 가능한 컨트롤(EditControl/ValuePattern)을 찾지 못했습니다.", file=sys.stderr)
    return 1


def main():
    parser = argparse.ArgumentParser(description="백그라운드 독립 앱 제어기")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_kilo = sub.add_parser("kilo", help="Kilo에 백그라운드로 명령 전달")
    p_kilo.add_argument("message", nargs="+", help="전달할 메시지")
    p_kilo.set_defaults(func=cmd_kilo)

    p_win = sub.add_parser("windows", help="열린 앱 창 목록 조회")
    p_win.set_defaults(func=cmd_windows)

    p_type = sub.add_parser("type", help="특정 앱 창에 백그라운드 텍스트 입력")
    p_type.add_argument("window", help="창 제목 일부")
    p_type.add_argument("text", help="입력할 텍스트")
    p_type.set_defaults(func=cmd_type)

    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
