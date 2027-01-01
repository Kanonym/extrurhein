# Checks that every number in the reply stands in the figure list (or is a name, a date or a limit explained in the report).
import json,re
F=json.load(open("/srv/desk/a/scratch/figures.json")); pool=" ".join(f["label"]+" "+f["value"]+" "+f["filter"] for f in F.values())
t=open("/srv/desk/a/reply_1.md",encoding="utf-8").read().split("\n---\n")[0]
t=re.sub(r"`[^`]*`","",t)
have=set(re.findall(r"\d+(?:[.:]\d+)?",pool)); rounded={str(round(float(x))) for x in have if re.fullmatch(r"\d+\.\d+",x)}
why={"3":"CNC 3","4639":"part number","85":"my judgement, said so","8":"8D","28.5":"my limit, see report section 5","15:00":"14:58 rounded","11:17":"clock on the machine","13:27":"clock on the machine","2":"sheet number","1":"list number","4":"list number","01":"server name fs01"}
for x in sorted(set(re.findall(r"\d+(?:[.:]\d+)?",t)),key=lambda q:float(q.replace(":","."))):
    print("%-6s %s"%(x,"in the figure list" if x in have else "rounded from the figure list" if x in rounded else why.get(x,"NOT FOUND")))
