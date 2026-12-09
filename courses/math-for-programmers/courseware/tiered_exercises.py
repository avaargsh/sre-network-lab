"""Additional independent levels; L1 registry remains unchanged."""
from exercises import make

TIERED_EXERCISES = {
    ("llm-studio",2,2): make(
        "BPE 多轮有序合并",
        "实现 encode(ids, rules)。ids 是 token ID 列表，rules 是按训练顺序排列的 (a,b,new_id) 列表；每轮从左到右非重叠合并，随后使用下一条规则。返回新列表，不修改输入，不重新统计词频。",
        "逐条规则扫描上轮结果；匹配后前进两位，否则前进一位。后一轮可以使用前一轮的新 ID。",
        "encode",
        "def encode(ids, rules):\n    # TODO: 依次应用已学习规则\n    raise NotImplementedError\n",
        "def encode(ids, rules):\n    result=list(ids)\n    for a,b,new in rules:\n        out=[]\n        i=0\n        while i<len(result):\n            if i+1<len(result) and (result[i],result[i+1])==(a,b):\n                out.append(new)\n                i+=2\n            else:\n                out.append(result[i])\n                i+=1\n        result=out\n    return result\n",
        "def encode(ids, rules):\n    result=list(ids)\n    for a,b,new in reversed(rules):\n        out=[]\n        i=0\n        while i<len(result):\n            if i+1<len(result) and (result[i],result[i+1])==(a,b):\n                out.append(new)\n                i+=2\n            else:\n                out.append(result[i])\n                i+=1\n        result=out\n    return result\n",
        [("级联合并",([97,98,99],[(97,98,256),(256,99,257)]),[257]),
         ("非重叠",([97,97,97],[(97,97,256)]),[256,97]),
         ("空规则",([1,2],[]),[1,2]),
         ("空输入",([],[(1,2,256)]),[]),
         ("顺序敏感",([1,2,3],[(1,2,256),(2,3,257)]),[256,3])]
    ),
    ("llm-studio",2,3): make(
        "BPE 字节级解码与未知字符",
        "实现 decode(ids, rules)。初始 ID 0..255 表示字节；规则 (a,b,new_id) 按拓扑顺序给出，new_id>=256 且唯一，a/b 必须是已定义 ID；ids 中所有 ID 已定义且展开后构成有效 UTF-8。返回原始字符串。不能逐 token 单独 UTF-8 解码。",
        "建立 ID 到 bytes 的词表；依次拼接父节点的字节串；把全部 token 展开并连接后统一 UTF-8 解码。",
        "decode",
        "def decode(ids, rules):\n    # TODO: 构建字节词表并统一解码\n    raise NotImplementedError\n",
        "def decode(ids, rules):\n    vocab={i:bytes([i]) for i in range(256)}\n    for a,b,new in rules:\n        vocab[new]=vocab[a]+vocab[b]\n    return b''.join(vocab[i] for i in ids).decode('utf-8')\n",
        "def decode(ids, rules):\n    vocab={i:bytes([i]) for i in range(256)}\n    for a,b,new in rules:\n        vocab[new]=vocab[a]+vocab[b]\n    return ''.join(vocab[i].decode('utf-8') for i in ids)\n",
        [("ASCII 级联",([257],[(97,98,256),(256,99,257)]),"abc"),
         ("汉字分片",([256,173],[(228,184,256)]),"中"),
         ("未知 emoji",([240,159,167,160],[]),"🧠"),
         ("混合字符",([65,228,184,173,66],[]),"A中B"),
         ("空文本",([],[]),"")]
    ),
}
