import re
import sys
import time

from dotenv import load_dotenv

load_dotenv()
import app.agents as agents
import app.supervisor as sup
from app.evaluate import INVENTED_WORDS
from app.supervisor_cases import CASES

TAG = re.compile(r"\[([\w\-.]+)\]")
MD = re.compile(r"\[([\w\-]+\.md)\]")


def run_old(question):
    r = agents.workflow.invoke({"question": question})
    return r, ["documents"] + (["logs"] if r.get("logs") else [])


def run_new(question):
    r = sup.supervisor_workflow.invoke({"question": question})
    return r, r.get("called", [])


def answer_problems(case, r):
    if case.get("routing_only"):
        return []
    text = r.get("resolution") or ""
    if case.get("not_found"):
        return [] if "could not find this in the documents" in text.lower() else ["no refusal"]
    cited = set(MD.findall(text))
    problems = []
    for need in (case["source"], case.get("also")):
        if need and need not in cited:
            problems.append("missing " + need)
    if not cited <= set(r.get("sources", [])):
        problems.append("cites unsearched doc")
    problems += ["invented " + w for w in INVENTED_WORDS if w in text.lower()]
    if any(line.strip() and not TAG.search(line) for line in text.splitlines()):
        problems.append("line without source")
    return problems


def judge(case, run):
    try:
        r, called = run(case["question"])
    except Exception as error:
        return False, False, [], ["error " + str(error)[:60]]
    miss = [h for h in case["must_call"] if h not in called]
    bad = [h for h in case["must_not_call"] if h in called]
    problems = answer_problems(case, r)
    return not (miss or bad), not problems, called, miss + ["not " + h for h in bad] + problems


tot = {"old": [0, 0, 0], "new": [0, 0, 0]}
ONLY = [int(x) for x in sys.argv[1:]]
chosen = [(i, c) for i, c in enumerate(CASES, 1) if not ONLY or i in ONLY]
for i, case in chosen:
    for name, run in (("old", run_old), ("new", run_new)):
        route_ok, ans_ok, called, why = judge(case, run)
        tot[name][0] += route_ok
        tot[name][1] += ans_ok
        tot[name][2] += len(called)
        flag = "ok  " if route_ok and ans_ok else "FAIL"
        print(f"C: {i:02d} {name} {flag} called={called} {'; '.join(why)} :: {case['question'][:45]}", flush=True)
        time.sleep(3)
print("C: TOTAL routing  old", tot["old"][0], "new", tot["new"][0], "of", len(chosen))
print("C: TOTAL answers  old", tot["old"][1], "new", tot["new"][1], "of", len(chosen), "(routing-only questions count as ok)")
print("C: helper calls   old", tot["old"][2], "new", tot["new"][2])