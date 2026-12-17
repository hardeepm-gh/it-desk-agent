import json, urllib.request
import os
APP=os.environ["GLPI_APP_TOKEN"]; USER=os.environ["GLPI_USER_TOKEN"]
def req(url, data=None, headers={}):
    r=urllib.request.Request(url, data=json.dumps(data).encode() if data else None, headers={"Content-Type":"application/json",**headers}, method="POST" if data else "GET")
    return json.load(urllib.request.urlopen(r))
tok=req("http://localhost:8081/apirest.php/initSession", {}, {"App-Token":APP,"Authorization":f"user_token {USER}"})["session_token"]
H={"App-Token":APP,"Session-Token":tok}
cases=[("05-vpn-not-connecting.md","vpn not connecting"),("06-outlook-email.md","outlook email"),("07-teams-zoom-av.md","teams zoom av"),("08-laptop-slow-disk-full.md","laptop slow disk full"),("09-software-install.md","software install"),("10-software-repair.md","software repair"),("11-access-request.md","access request"),("12-group-membership.md","group membership"),("13-new-joiner.md","new joiner"),("14-hardware-request.md","hardware request"),("15-generic-kb-selfhelp.md","generic kb selfhelp")]
for expected,cat in cases:
    t=req("http://localhost:8081/apirest.php/Ticket", {"input":{"name":f"{cat} - live test","content":cat}}, H)
    tid=str(t["id"])
    try:
        out=req("http://localhost:8000/ticket/run", {"ticket_id":tid,"category":cat})
        kb=out.get("kb_docs",[""])[0]
        print(tid, "PASS" if kb==expected and out.get("verified") else "FAIL", "expected",expected,"got",kb,"verified",out.get("verified"),"esc",out.get("escalation_reason"))
    except Exception as e:
        print(tid,"ERROR",expected,e)
