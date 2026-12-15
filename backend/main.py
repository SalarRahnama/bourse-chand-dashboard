"""Same-origin FastAPI server for the offline presentation."""
from typing import Literal

from fastapi import Depends, FastAPI, Query, Request, Response
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import services as store
from .schemas import Forecast, Stock, Project

app = FastAPI(title="Bourse Chand", docs_url=None, redoc_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])


@app.middleware("http")
async def local_errors(request: Request, call_next):
    try:
        response = await call_next(request)
    except FileNotFoundError:
        response = JSONResponse({"error": "missing_artifact"}, 503)
    except (OSError, ValueError, TypeError, KeyError, IndexError, AssertionError):
        response = JSONResponse({"error": "invalid_artifact"}, 503)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(store.Problem)
async def problem(request, exc):
    return JSONResponse({"error": exc.code}, exc.status)


@app.get("/api/health")
def health():
    store.verify()
    return {"status": "ok", "artifacts": "verified"}


@app.get("/api/project")
def project() -> Project:
    return store.project()


@app.get("/api/stocks")
def stocks() -> list[Stock]:
    return [store.stock(s) for s in store.NAMES]


def known(symbol: str):
    return store.resolve(symbol)


def evaluated(s: str = Depends(known)):
    if s == store.SHORT:
        raise store.Problem("insufficient_data", 409)
    return s


path = "/api/stocks/{symbol}"


@app.get(path)
def detail(s: str = Depends(known)):
    return store.detail(s)


@app.get(path + "/history")
def history(s: str = Depends(known), limit: int | None = Query(None, ge=1, le=1100)):
    rows = store.frame(s, "clean")
    return store.records(rows.tail(limit) if limit else rows)


@app.get(path + "/features")
def features(s: str = Depends(known)):
    return store.records(store.frame(s, "history")[["date", *store.FEATURES]])


@app.get(path + "/forecast", response_model_exclude_none=True)
def forecast(s: str = Depends(known)) -> Forecast:
    return store.forecast(s)


@app.get(path + "/evaluation")
def evaluation(s: str = Depends(evaluated)):
    return store.evaluation(s)


@app.get(path + "/experiments")
def experiments(s: str = Depends(evaluated)):
    return store.report(s, "experiment_log")


@app.get(path + "/predictions")
def predictions(task: Literal["classification", "regression"] = "regression",
                s: str = Depends(evaluated)):
    return store.predictions(s, task)


@app.get(path + "/sensitivity")
def sensitivity(s: str = Depends(evaluated)):
    return store.report(s, "sensitivity")


@app.get(path + "/figures/{figure_name}")
def figure(figure_name: str, s: str = Depends(known)):
    file = store.figures(s).get(figure_name)
    if not file:
        raise store.Problem("unknown_figure", 404)
    return Response(content=store.checked(file), media_type="image/png")


dist = store.ROOT / "frontend/dist"
if (dist / "index.html").is_file():
    app.mount("/", StaticFiles(directory=dist, html=True), name="dashboard")
