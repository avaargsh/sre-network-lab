"""Public, synthetic, deterministic exercise contracts. No external calls."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Case:
    lesson: str
    name: str
    args: tuple
    expected: object
    hint: str

@dataclass(frozen=True)
class Task:
    lesson: str
    function: str
    goal: str
    cases: tuple

def case(lesson, name, args, expected, hint):
    return Case(lesson,name,args,expected,hint)

def task(lesson, function, goal, rows):
    return Task(lesson,function,goal,tuple(case(lesson,*row) for row in rows))

TASKS = (
task("01","merge_steps","追加状态更新；保持顺序和重复值，不修改输入。",[
    ("基础·单分支",(["start"],[["left"]]),["start","left"],"将每个节点的增量追加到已有列表。"),
    ("应用·并行汇合",(["start"],[["left"],["right"]]),["start","left","right"],"列表 reducer 合并多个分支，而不是覆盖。"),
    ("边界·无更新",(["start"],[]),["start"],"空更新应保留已有状态。"),
    ("边界·重复事件",([], [["a"],["a"]]),["a","a"],"追加语义不代表自动去重。")]),
task("02","validate_search","检索结果必须属于允许的 KB，且 ID/content 非空；非法返回 None，空结果返回 []。",[
    ("基础·合法结果",([{"id":"a","kb":"hr","content":"年假"}],["hr"]),["a"],"提取证据 ID。"),
    ("应用·越权混入",([{"id":"a","kb":"hr","content":"年假"},{"id":"b","kb":"legal","content":"合同"}],["hr"]),None,"任何越权证据都应让本次结果失败。"),
    ("边界·空结果",([],["hr"]),[],"空结果不同于协议异常。"),
    ("边界·畸形结果",([{"id":"a","kb":"hr","content":" "}],["hr"]),None,"检查非空字符串字段。")]),
task("03","summary_valid","仅接受非空 answer 和非空 citation_ids；每个引用必须在已知证据内，不能有额外字段。",[
    ("基础·正确引用",({"answer":"OK","citation_ids":["a"]},["a"]),True,"引用集合必须属于已知 ID 集合。"),
    ("应用·幻觉引用",({"answer":"OK","citation_ids":["x"]},["a"]),False,"存在未知引用就拒绝。"),
    ("边界·无引用",({"answer":"OK","citation_ids":[]},["a"]),False,"空数组不能支持有依据的回答。"),
    ("边界·非法形状",({"answer":"OK","citation_ids":"a"},["a"]),False,"字符串不是引用数组。")]),
task("04","rag_decision","证据为空不生成；有证据但引用不合法返回 unverified；检索失败始终 unavailable。",[
    ("基础·有依据回答",(["a"],["a"],False),"answered","有效引用支持回答。"),
    ("应用·空检索",([],[],False),"no_evidence","空结果应直接兜底。"),
    ("边界·无效引用",(["a"],["b"],False),"unverified","不能仅凭模型说有引用。"),
    ("边界·检索故障",(["a"],["a"],True),"unavailable","错误不能被旧证据掩盖。")]),
task("05","route_kbs","意图映射到 hr/finance/legal/it；未知或空意图 clarify，任一未授权 denied，允许时去重保序。",[
    ("基础·单知识库",(["hr"],["hr","it"]),("routed",["hr"]),"合法意图选中对应库。"),
    ("应用·混合意图",(["hr","finance","hr"],["hr","finance"]),("routed",["hr","finance"]),"多意图去重但保持首次顺序。"),
    ("边界·部分授权",(["hr","legal"],["hr"]),("denied",[]),"不允许部分返回掩盖拒绝。"),
    ("边界·未知意图",(["unknown"],["hr"]),("clarify",[]),"未知类别不能任意路由。")]),
task("06","tool_batch_valid","工具调用批次必须非空、全部在允许列表且不超预算；本函数只做预检查，不执行工具。",[
    ("基础·合法调用",(["lookup"],["lookup","add_numbers"],2),True,"使用允许列表。"),
    ("应用·并行工具",(["lookup","add_numbers"],["lookup","add_numbers"],2),True,"预算恰好允许两次。"),
    ("边界·未知工具",(["lookup","delete"],["lookup"],2),False,"预检查整批，未知工具拒绝。"),
    ("边界·超预算",(["lookup","lookup"],["lookup"],1),False,"重复调用也消耗预算。")]),
task("07","memory_key","构建 (tenant,user,thread) 三元组，禁止任一字段为空或全空白；不以拼接字符串作权限校验。",[
    ("基础·会话隔离",("t","alice","s1"),("t","alice","s1"),"保留租户、用户、会话三维。"),
    ("应用·相同 thread",("other","alice","s1"),("other","alice","s1"),"不同租户必须分离。"),
    ("边界·分隔符",("a:b","c","d"),("a:b","c","d"),"元组避免连接字符串歧义。"),
    ("边界·缺身份",("t","","s"),None,"缺失身份必须拒绝。")]),
task("08","next_retrieval","检索故障 unavailable；覆盖且质量好 answer；不足且预算未耗完 rewrite，否则 fallback。",[
    ("基础·快速回答",(True,True,1,2,False),"answer","有覆盖、有质量才可回答。"),
    ("应用·重写",(False,True,1,2,False),"rewrite","缺覆盖不能直接回答。"),
    ("边界·预算耗尽",(True,False,2,2,False),"fallback","失败迭代受上限约束。"),
    ("边界·服务错误",(False,False,1,2,True),"unavailable","服务错误不要当低质量循环。")]),
task("09","approval_action","None 等待；rejected 拒绝；approved 且未执行 execute，已执行 replay；其他 invalid。",[
    ("基础·等待",(None,False),"wait","只有明确批准才能执行。"),
    ("应用·审批通过",("approved",False),"execute","批准后执行。"),
    ("边界·拒绝",("rejected",False),"reject","拒绝不产生副作用。"),
    ("边界·重复恢复",("approved",True),"replay","已执行的操作不应重复写入。")]),
task("10","research_next","有非空证据且通过评估 write；否则预算内 research，耗尽 hold。",[
    ("基础·评估通过",(["e1"],True,1,2),"write","评估门通过才写报告。"),
    ("应用·证据不足",([],False,1,2),"research","允许有界补充研究。"),
    ("边界·不可信证据",(["e1"],False,2,2),"hold","有内容不代表有有效证据。"),
    ("边界·空证据误判",([],True,2,2),"hold","评估标记不能代替非空证据。")]),
task("11","select_policy","按地区/主题/日期筛选（start <= date <= end），仅有唯一有效记录返回 ID，否则 None。日期是 ISO YYYY-MM-DD。",[
    ("基础·生效政策",([{"id":"p","region":"示例市","topic":"居住证","start":"2026-01-01","end":"2027-01-01"}],"示例市","居住证","2026-01-01"),"p","开始日包含。"),
    ("应用·跨地区",([{"id":"p","region":"示例市","topic":"居住证","start":"2026-01-01","end":"2027-01-01"}],"演示市","居住证","2026-12-19"),None,"地区必须一致。"),
    ("边界·超过结束日",([{"id":"p","region":"示例市","topic":"居住证","start":"2026-01-01","end":"2027-01-01"}],"示例市","居住证","2027-01-02"),None,"结束日之后不包含。"),
    ("边界·冲突",([{"id":p,"region":"示例市","topic":"居住证","start":"2026-01-01","end":"2027-01-01"} for p in ("a","b")],"示例市","居住证","2026-12-19"),None,"冲突记录应人工核对。")]),
task("12","recommend_score","硬门槛不满足返回 None；满足则技能60%、经验40%加权（float，保留两位小数），维度必须是 0~100 的非布尔数值。",[
    ("基础·完全匹配",(True,100,100),100.0,"权重合计 100%。"),
    ("应用·加权计算",(True,80,50),68.0,"按 0.6 和 0.4 加权。"),
    ("边界·硬门槛",(False,100,100),None,"再高的软分也不能突破硬门槛。"),
    ("边界·非法分数",(True,120,50),None,"不允许超范围数值。")]),
)
