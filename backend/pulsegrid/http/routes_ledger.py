"""遥测册、隔离廊、链路窗、负载板。"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Request

from pulsegrid.http.deps import get_principal
from pulsegrid.security.hmac_session import Principal

router = APIRouter()


@router.get("/telemetry")
def telemetry(
    request: Request,
    bay: str = "",
    limit: int = Query(default=200, ge=1, le=500),
    principal: Principal = Depends(get_principal),
) -> dict:
    del principal
    return {"rows": request.app.state.store.list_telemetry(limit=limit, bay=bay.strip())}


@router.get("/quarantine")
def quarantine(
    request: Request,
    limit: int = Query(default=200, ge=1, le=500),
    principal: Principal = Depends(get_principal),
) -> dict:
    del principal
    return {"rows": request.app.state.store.list_quarantine(limit=limit)}


@router.get("/link-board")
def link_board(request: Request, principal: Principal = Depends(get_principal)) -> dict:
    del principal
    return {"rows": request.app.state.store.list_link_board()}


@router.get("/load-board")
def load_board(request: Request, principal: Principal = Depends(get_principal)) -> dict:
    """负载阈值面：读数越阈如实显示，齐套灯与熔断闩锁同源。"""
    del principal
    board = request.app.state.pipeline.governor.snapshot()
    board["events"] = request.app.state.store.list_load_events(limit=10)
    return board
