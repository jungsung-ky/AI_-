# AI_OS: 영구 로컬 AI 환경 (토큰 0). 모든 프로젝트 공용.
# 구조: CEO 명령 -> 부사장(hq)이 업무 분해(JSON) -> 역할별 실행 -> 부사장 최종 보고 -> 프로젝트 기억 기록
#
# 명령:
#   python aios.py new <프로젝트>                       # 프로젝트 폴더 생성
#   python aios.py ceo <프로젝트> <명령.txt>            # 명령 1회 실행 (UTF-8 파일)
#   python aios.py worker [--once]                     # inbox 감시 루프 (영구 실행용)
#   python aios.py fact <프로젝트> --text --source --status 확인됨|추정|미확인
#   python aios.py search <프로젝트> <키워드>
#
# 안전 규칙: 비밀번호 입력·메일 자동 발송·보안 설정 변경은 업무로 만들지 않는다(초안까지).

import argparse, datetime, json, pathlib, sys, time, urllib.request
from ollama_ondemand import ensure_ollama_for_task, shutdown_ollama_after_task

ROOT = pathlib.Path(__file__).resolve().parent.parent          # C:\AI_OS
CFG = json.loads((ROOT / "config" / "roles.json").read_text(encoding="utf-8-sig"))
PROJECTS = ROOT / "projects"
INBOX = ROOT / "inbox"
INBOX_DONE = ROOT / "inbox_done"
LOG = ROOT / "logs" / "aios.log"
ROLES = CFG["roles"]
HQ = ROLES["hq"]["model"]


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def log(msg):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{now()} {msg}\n")


def llm(model, prompt, json_mode=False):
    ensure_ollama_for_task()
    body = {"model": model, "prompt": prompt, "stream": False, "keep_alive": 0,
            "options": {"temperature": 0.2, "num_ctx": 16384}}
    if json_mode:
        body["format"] = "json"
    req = urllib.request.Request(CFG["ollama_url"], data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as r:
        return json.loads(r.read().decode("utf-8"))["response"]


# ---------- 기억 (프로젝트별 append-only 원장) ----------
def fact_add(project, text, source, status):
    if status not in ("확인됨", "추정", "미확인"):
        sys.exit("status는 확인됨/추정/미확인")
    if not source:
        sys.exit("source(원본 경로) 없이는 저장하지 않는다")
    p = PROJECTS / project
    p.mkdir(parents=True, exist_ok=True)
    rec = {"time": now(), "text": text, "source": source, "status": status}
    with open(p / "facts.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


def fact_search(project, kw):
    p = PROJECTS / project / "facts.jsonl"
    if not p.exists():
        return []
    rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    return [r for r in rows if kw.lower() in (r["text"] + " " + r["source"]).lower()]


# ---------- 부사장 분해 -> 역할 실행 -> 최종 보고 ----------
def plan(project, command):
    names = [k for k in ROLES if k != "hq"]
    prompt = (f"너는 {project} 프로젝트의 부사장(hq)이다. CEO 명령을 하위 업무로 나눠라.\n"
              f"사용 가능한 역할: {', '.join(names)}\n"
              '출력은 JSON만: {"tasks":[{"role":"역할","task":"업무 내용"}]}\n'
              "업무는 최대 5개. 비밀번호 입력, 메일 발송, 보안·계정 설정 변경은 업무로 만들지 않는다.\n\n"
              f"CEO 명령: {command}")
    data = json.loads(llm(HQ, prompt, json_mode=True))
    return [t for t in data.get("tasks", []) if t.get("role") in names]


def run_role(project, role, task, tag, outdir):
    r = ROLES[role]
    prompt = (f"너는 {project} 프로젝트의 {r['title']}({role})다. 한국어로 답한다.\n"
              "규칙: 결론 먼저. 주장마다 [확인됨]/[추정]/[미확인]과 확률(%). 근거 없으면 [미확인]. "
              "비밀번호·인증번호 등 민감정보는 출력하지 않는다.\n\n"
              f"업무: {task[:4000]}")
    ans = llm(r["model"], prompt)
    outdir.mkdir(parents=True, exist_ok=True)
    f = outdir / f"{tag}_{role}.md"
    f.write_text(f"# {tag} [{role}] {r['model']}\n\n{ans}\n", encoding="utf-8")
    return ans


def ceo(project, command):
    pdir = PROJECTS / project
    outdir = pdir / "outputs"
    tag = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    tasks = plan(project, command)
    results = []
    for t in tasks:
        ans = run_role(project, t["role"], str(t.get("task", "")), tag, outdir)
        results.append(f"[{t['role']}] {ans}")
    bundle = "\n\n".join(results)[:12000]
    final = llm(HQ, f"너는 {project} 부사장이다. 하위 결과만 근거로 한국어 최종 보고를 써라. "
                    "결론 먼저, 주장마다 [확인됨]/[추정]/[미확인]과 확률(%). 하위 결과에 없는 내용은 쓰지 않는다.\n\n"
                    f"CEO 명령: {command}\n\n{bundle}")
    rep = pdir / "reports" / f"{tag}_CEO.md"
    rep.parent.mkdir(parents=True, exist_ok=True)
    rep.write_text(f"# CEO 보고 {tag}\n명령: {command}\n\n{final}\n", encoding="utf-8")
    fact_add(project, f"CEO 명령 완료: {command[:80]}", str(rep), "추정")
    log(f"DONE ceo project={project} tasks={len(tasks)} report={rep}")
    return rep


# ---------- 워커: inbox 감시 (첫 줄 'PROJECT: 이름') ----------
def process_inbox():
    INBOX.mkdir(parents=True, exist_ok=True)
    INBOX_DONE.mkdir(parents=True, exist_ok=True)
    for f in sorted(INBOX.glob("*.txt")):
        lines = f.read_text(encoding="utf-8-sig").splitlines()
        if not lines or not lines[0].startswith("PROJECT:"):
            log(f"SKIP {f.name}: 첫 줄 'PROJECT: 이름' 없음")
            f.rename(INBOX_DONE / f.name)
            continue
        project = lines[0].split(":", 1)[1].strip()
        command = "\n".join(lines[1:]).strip()
        try:
            rep = ceo(project, command)
            log(f"OK {f.name} -> {rep}")
        except Exception as e:
            log(f"FAIL {f.name}: {e}")
        f.rename(INBOX_DONE / f.name)


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("new"); s.add_argument("project")
    s = sub.add_parser("ceo"); s.add_argument("project"); s.add_argument("file")
    s = sub.add_parser("worker"); s.add_argument("--once", action="store_true")
    s = sub.add_parser("fact"); s.add_argument("project"); s.add_argument("--text", required=True)
    s.add_argument("--source", required=True); s.add_argument("--status", default="미확인")
    s = sub.add_parser("search"); s.add_argument("project"); s.add_argument("kw")
    a = p.parse_args()

    if a.cmd == "new":
        (PROJECTS / a.project).mkdir(parents=True, exist_ok=True)
        print("생성:", PROJECTS / a.project)
    elif a.cmd == "ceo":
        text = pathlib.Path(a.file).read_text(encoding="utf-8-sig").strip()
        print("보고서:", ceo(a.project, text))
    elif a.cmd == "worker":
        log("worker on-demand start")
        process_inbox()
        shutdown_ollama_after_task()
        log("worker on-demand finished & exited")
    elif a.cmd == "fact":
        print("추가됨:", fact_add(a.project, a.text, a.source, a.status))
    elif a.cmd == "search":
        for r in fact_search(a.project, a.kw):
            print(f"{r['time']} | {r['text']} | [{r['status']}] | {r['source']}")


if __name__ == "__main__":
    main()
