# CEO 명령창: 명령을 inbox에 넣으면 aios.py 워커(로컬 Ollama)가 처리하고 보고서를 projects\<이름>\reports 에 만든다.
# 실행: python ceo_window.py  (또는 C:\AI_OS\start_ceo.bat)
# 안전: 비밀번호 입력·설정 변경·메일 발송은 이 창이 시키지 않는다(초안까지). 사건 파일은 읽기만, 공유판에는 한 줄 추가만.
import datetime, json, os, pathlib, subprocess, sys, threading, tkinter as tk
import urllib.request
from tkinter import ttk, scrolledtext

ROOT = pathlib.Path(__file__).resolve().parent.parent
INBOX = ROOT / "inbox"
PROJECTS = ROOT / "projects"
LOG = ROOT / "logs" / "aios.log"
BOARD = pathlib.Path(r"C:\Users\dayily\Desktop\해킹 의심자료 모음\사건기록\세션공유판.md")
AIOS = ROOT / "bin" / "aios.py"
BLOCKED = ("비밀번호", "인증번호", "otp", "pin ", "공장 초기화", "초기화해", "계정 삭제", "송금", "이체")


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def ollama_ok():
    try:
        urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=2)
        return True
    except Exception:
        return False


def worker_running():
    try:
        out = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'aios\\.py.*worker' }).Count"],
            capture_output=True, text=True, timeout=15, creationflags=0x08000000).stdout.strip()
        return out.isdigit() and int(out) > 0
    except Exception:
        return False


def enqueue(project, command):
    """inbox에 'PROJECT: 이름' 첫 줄 + 명령을 BOM 없는 UTF-8로 저장한다. 파일 경로를 돌려준다."""
    low = command.lower()
    for w in BLOCKED:
        if w in low:
            raise ValueError(f"'{w}' 관련 일은 이 창이 시키지 않습니다. 직접 하세요.")
    INBOX.mkdir(parents=True, exist_ok=True)
    name = datetime.datetime.now().strftime("ceo_%Y%m%d_%H%M%S.txt")
    p = INBOX / name
    p.write_text(f"PROJECT: {project}\n{command.strip()}\n", encoding="utf-8")
    return p


def board_note(project, command):
    line = f"{now()} [CEO창] [{project}] 명령 접수: {command.strip()[:80]} | 근거: C:\\AI_OS\\inbox | 반론 바람\n"
    with open(BOARD, "a", encoding="utf-8") as f:
        f.write(line)


def latest_reports(n=8):
    reps = sorted(PROJECTS.glob("*/reports/*_CEO.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    return reps[:n]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CEO 명령창 (로컬 AI_OS)")
        self.geometry("820x640")
        top = ttk.Frame(self); top.pack(fill="x", padx=8, pady=6)
        ttk.Label(top, text="프로젝트").pack(side="left")
        self.project = ttk.Combobox(top, width=22, values=[p.name for p in PROJECTS.iterdir() if p.is_dir()] or ["test"])
        self.project.set("test"); self.project.pack(side="left", padx=6)
        self.board = tk.BooleanVar(value=False)
        ttk.Checkbutton(top, text="사건 공유판에도 한 줄 기록", variable=self.board).pack(side="left", padx=10)
        self.status = ttk.Label(top, text="상태 확인 중…"); self.status.pack(side="right")
        ttk.Label(self, text="CEO 명령 (여러 줄 가능)").pack(anchor="w", padx=8)
        self.box = scrolledtext.ScrolledText(self, height=9, wrap="word"); self.box.pack(fill="x", padx=8)
        row = ttk.Frame(self); row.pack(fill="x", padx=8, pady=6)
        ttk.Button(row, text="보내기", command=self.send).pack(side="left")
        ttk.Button(row, text="워커 켜기", command=self.start_worker).pack(side="left", padx=6)
        ttk.Button(row, text="새로고침", command=self.refresh).pack(side="left")
        ttk.Label(self, text="최근 보고서 (더블클릭하면 열림)").pack(anchor="w", padx=8)
        self.lst = tk.Listbox(self, height=6); self.lst.pack(fill="x", padx=8)
        self.lst.bind("<Double-Button-1>", self.open_report)
        ttk.Label(self, text="로그 (aios.log 끝 12줄)").pack(anchor="w", padx=8, pady=(6, 0))
        self.logbox = scrolledtext.ScrolledText(self, height=10, state="disabled"); self.logbox.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.reports = []
        self.refresh()
        self.after(15000, self.auto)

    def send(self):
        cmd = self.box.get("1.0", "end").strip()
        if not cmd:
            return
        try:
            p = enqueue(self.project.get().strip() or "test", cmd)
            if self.board.get():
                board_note(self.project.get().strip() or "test", cmd)
        except Exception as e:
            self.status.config(text=str(e)); return
        self.box.delete("1.0", "end")
        self.status.config(text=f"접수: {p.name}")
        self.refresh()

    def start_worker(self):
        if worker_running():
            self.status.config(text="워커가 이미 켜져 있음"); return
        subprocess.Popen([sys.executable.replace("python.exe", "pythonw.exe"), str(AIOS), "worker"],
                         creationflags=0x08000000, cwd=str(ROOT))
        self.status.config(text="워커 시작함")

    def open_report(self, _e):
        i = self.lst.curselection()
        if i:
            os.startfile(self.reports[i[0]])

    def refresh(self):
        self.reports = latest_reports()
        self.lst.delete(0, "end")
        for r in self.reports:
            self.lst.insert("end", f"{datetime.datetime.fromtimestamp(r.stat().st_mtime):%m-%d %H:%M}  {r.parent.parent.name}  {r.name}")
        try:
            tail = LOG.read_text(encoding="utf-8").splitlines()[-12:]
        except Exception:
            tail = []
        self.logbox.config(state="normal"); self.logbox.delete("1.0", "end")
        self.logbox.insert("end", "\n".join(tail)); self.logbox.config(state="disabled")
        pend = len(list(INBOX.glob("*.txt")))
        threading.Thread(target=self._stat, args=(pend,), daemon=True).start()

    def _stat(self, pend):
        o, w = ollama_ok(), worker_running()
        self.after(0, lambda: self.status.config(
            text=f"Ollama {'켜짐' if o else '꺼짐'} | 워커 {'켜짐' if w else '꺼짐'} | 대기 {pend}건"))

    def auto(self):
        self.refresh(); self.after(15000, self.auto)


if __name__ == "__main__":
    App().mainloop()
