
def build_graph_html(missing_skills, skill_graph):
    nodes = []
    edges = []
    node_ids = {}
    counter = [0]

    def add_node(label, color, size=20):
        if label not in node_ids:
            nid = counter[0]
            node_ids[label] = nid
            nodes.append({"id": nid, "label": label, "color": color, "size": size})
            counter[0] += 1
        return node_ids[label]

    for skill in missing_skills:
        sl   = skill.lower()
        info = skill_graph.get(sl, None)
        if not info:
            continue
        center_id = add_node(skill, "#ff7b72", size=30)
        for rel in info["related"][:5]:
            rel_id = add_node(rel, "#58a6ff", size=20)
            edges.append({"from": center_id, "to": rel_id, "label": "related"})
        for role in info["roles"][:3]:
            role_id = add_node(role, "#3fb950", size=25)
            edges.append({"from": center_id, "to": role_id, "label": "leads to"})

    if not nodes:
        return None

    n = str(nodes).replace("'", chr(34))
    e = str(edges).replace("'", chr(34))

    p = []
    p.append("<!DOCTYPE html><html><head>")
    p.append("<script src='https://cdnjs.cloudflare.com/ajax/libs/vis/4.21.0/vis.min.js'></script>")
    p.append("<link href='https://cdnjs.cloudflare.com/ajax/libs/vis/4.21.0/vis.min.css' rel='stylesheet'/>")
    p.append("<style>")
    p.append("body{background:#0d1117;margin:0;padding:0;}")
    p.append("#graph{width:100%;height:500px;background:#0d1117;border:1px solid #30363d;border-radius:10px;}")
    p.append(".legend{padding:10px;color:white;font-family:Arial;font-size:12px;}")
    p.append(".dot{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:5px;}")
    p.append("</style></head><body>")
    p.append("<div class='legend'>")
    p.append("<span class='dot' style='background:#ff7b72;'></span> Missing Skill &nbsp;")
    p.append("<span class='dot' style='background:#58a6ff;'></span> Related Skills &nbsp;")
    p.append("<span class='dot' style='background:#3fb950;'></span> Career Roles")
    p.append("</div>")
    p.append("<div id='graph'></div>")
    p.append("<script>")
    p.append("var nodes = new vis.DataSet(" + n + ");")
    p.append("var edges = new vis.DataSet(" + e + ");")
    p.append("var c = document.getElementById('graph');")
    p.append("var data = {nodes:nodes,edges:edges};")
    p.append("var opt = {")
    p.append("  nodes:{shape:'dot',font:{color:'#ffffff',size:13},borderWidth:2},")
    p.append("  edges:{color:{color:'#30363d'},font:{color:'#8b949e',size:10},arrows:{to:{enabled:true,scaleFactor:0.5}}},")
    p.append("  physics:{enabled:true,barnesHut:{gravitationalConstant:-3000,springLength:120}},")
    p.append("  interaction:{hover:true,zoomView:true,dragView:true}")
    p.append("};")
    p.append("new vis.Network(c, data, opt);")
    p.append("</script></body></html>")
    return "".join(p)
