"""Local FastAPI application for synthetic capstones; explicit fixture credentials.

No production authentication, public deployment, real personal data or model APIs.
"""
import argparse
import hmac
import json
import os
from pathlib import Path
from typing import Annotated, Any, Literal
from fastapi import Depends, FastAPI, Header, HTTPException, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from .project_service import Identity, ProjectService, SessionNotFound, TurnConflict

class SessionRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    app: Literal["government","jobs"]
    use_saved_profile: bool=False

class TurnRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    expected_turn: Annotated[int,Field(strict=True,ge=0)]
    message: Annotated[str,Field(max_length=2000)]=""
    fields: Annotated[dict[str,Any],Field(max_length=12)]=Field(default_factory=dict)

def load_tokens(value):
    """Local teaching configuration only. Token->trusted tenant/user mapping."""
    raw=json.loads(value)
    if not isinstance(raw,dict) or not raw:
        raise ValueError("at least one fixture identity required")
    tokens={}
    for key,ident in raw.items():
        if not isinstance(key,str) or len(key)<16 or not isinstance(ident,dict) or set(ident)!={"tenant","user"}:
            raise ValueError("invalid fixture identity configuration")
        if not all(isinstance(x,str) and 0<len(x)<=80 and x.strip()==x for x in ident.values()):
            raise ValueError("invalid identity")
        tokens[key]=Identity(ident["tenant"],ident["user"])
    return tokens

def create_app(path,tokens):
    if not tokens: raise ValueError("fixture tokens required")
    service=ProjectService(path)
    app=FastAPI(title="Agent Engineering Studio — synthetic capstones")

    @app.exception_handler(RequestValidationError)
    async def validation_error(request,exc):
        # Never reflect raw submitted profile/message in validation errors.
        return JSONResponse({"detail":"invalid request"},status_code=422)

    def authenticate(authorization:Annotated[str|None,Header()]=None):
        if authorization and authorization.startswith("Bearer "):
            key=authorization[7:]
            for candidate,identity in tokens.items():
                if hmac.compare_digest(key.encode(),candidate.encode()):
                    return identity
        raise HTTPException(status_code=401,detail="authentication required",headers={"WWW-Authenticate":"Bearer"})

    def run(fn,*args):
        try:
            return fn(*args)
        except SessionNotFound:
            raise HTTPException(status_code=404,detail="session not found") from None
        except TurnConflict:
            raise HTTPException(status_code=409,detail="turn conflict; read session before retry") from None
        except (ValidationError,ValueError):
            raise HTTPException(status_code=422,detail="invalid request fields") from None

    @app.get("/health")
    def health():
        return {"status":"ok","scope":"synthetic-local-only"}

    @app.post("/sessions",status_code=201)
    def create(req:SessionRequest,identity:Identity=Depends(authenticate)):
        return run(service.create_session,identity,req.app,req.use_saved_profile)

    @app.get("/sessions/{session_id}")
    def get_session(session_id:str,identity:Identity=Depends(authenticate)):
        return run(service.session,identity,session_id)

    @app.post("/sessions/{session_id}/turn")
    def turn(session_id:str,req:TurnRequest,identity:Identity=Depends(authenticate)):
        return run(service.turn,identity,session_id,req.expected_turn,req.message,req.fields)

    @app.post("/sessions/{session_id}/stream")
    def stream(session_id:str,req:TurnRequest,identity:Identity=Depends(authenticate)):
        # Commit the graph before sending SSE; client may re-read after disconnect.
        # This is result-event streaming, not token streaming or resumable event log.
        result=run(service.turn,identity,session_id,req.expected_turn,req.message,req.fields)
        def events():
            yield "event: result\ndata: "+json.dumps(result,ensure_ascii=False)+"\n\n"
            yield "event: complete\ndata: "+json.dumps({"turn":result["turn"]})+"\n\n"
        return StreamingResponse(events(),media_type="text/event-stream",headers={"Cache-Control":"no-store","X-Accel-Buffering":"no"})

    @app.get("/preferences/jobs")
    def preferences(identity:Identity=Depends(authenticate)):
        return service.preferences(identity)

    @app.put("/preferences/jobs")
    def put_preferences(fields:dict[str,Any],identity:Identity=Depends(authenticate)):
        return run(service.put_preferences,identity,fields)

    @app.delete("/preferences/jobs",status_code=204)
    def delete_preferences(identity:Identity=Depends(authenticate)):
        service.delete_preferences(identity)
        return Response(status_code=204)

    @app.middleware("http")
    async def no_store(request,call_next):
        response=await call_next(request)
        response.headers["Cache-Control"]="no-store"
        return response

    return app

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port",type=int,default=8088)
    args=parser.parse_args(argv)
    try:
        tokens=load_tokens(os.environ["AGENT_LAB_TOKENS_JSON"])
        path=Path(os.environ["AGENT_LAB_APP_DATA"])
    except (KeyError,ValueError,TypeError):
        parser.error("set AGENT_LAB_APP_DATA and AGENT_LAB_TOKENS_JSON for isolated synthetic lab")
    import uvicorn
    uvicorn.run(create_app(path,tokens),host="127.0.0.1",port=args.port,workers=1,access_log=False)

if __name__=="__main__":
    main()
