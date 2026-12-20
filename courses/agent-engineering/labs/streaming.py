"""Bounded parser for WeKnora knowledge-chat SSE (not agent-chat replay)."""
import json
from dataclasses import dataclass

class StreamProtocolError(RuntimeError):
    pass

@dataclass(frozen=True)
class ChatResult:
    text: str
    event_count: int

def parse_knowledge_chat(lines, *, max_bytes=4*1024*1024, max_events=2048):
    """Read newline-terminated byte lines; stop only at complete/done.

    An answer event with done=true is not the terminal stream event.
    No implicit replay, no partial success, no raw error payload in exceptions.
    """
    data, text = [], []
    event="message"
    total=count=0
    for raw in lines:
        total+=len(raw)
        if total>max_bytes:
            raise StreamProtocolError("SSE byte budget exceeded")
        if not raw.endswith(b"\n"):
            raise StreamProtocolError("incomplete SSE line")
        try:
            line=raw.decode("utf-8").rstrip("\r\n")
        except UnicodeError:
            raise StreamProtocolError("invalid SSE UTF-8") from None
        if line.startswith(":"):
            continue
        if line:
            field,_,value=line.partition(":")
            if value.startswith(" "): value=value[1:]
            if field=="event": event=value
            elif field=="data": data.append(value)
            continue
        if not data:
            event="message"
            continue
        if event!="message":
            raise StreamProtocolError("unexpected SSE event")
        try:
            frame=json.loads("\n".join(data))
        except ValueError:
            raise StreamProtocolError("malformed SSE JSON") from None
        data=[]
        event="message"
        count+=1
        if count>max_events:
            raise StreamProtocolError("SSE event budget exceeded")
        if not isinstance(frame,dict) or not isinstance(frame.get("response_type"),str):
            raise StreamProtocolError("invalid SSE frame")
        typ=frame["response_type"]
        if typ=="error":
            raise StreamProtocolError("remote chat error")
        if typ=="answer":
            content=frame.get("content","")
            if not isinstance(content,str):
                raise StreamProtocolError("invalid SSE answer")
            detail=frame.get("data")
            if isinstance(detail,dict) and detail.get("truncated") is True:
                raise StreamProtocolError("model output truncated")
            text.append(content)
        elif typ=="complete":
            if frame.get("done") is not True:
                raise StreamProtocolError("invalid SSE completion")
            result="".join(text)
            if not result.strip():
                raise StreamProtocolError("empty SSE answer")
            return ChatResult(result,count)
    raise StreamProtocolError("SSE ended before complete")
