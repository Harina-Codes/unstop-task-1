from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from .intents import extract_intent
from .design import design_architecture
from .generator import generate_app_config
from .validator import validate_config, repair_config
from .runtime import simulate_runtime
from .eval import evaluate_dataset

app = FastAPI(title="App Generation Pipeline")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("generate.html", {"request": request})


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.get("/templates", response_class=HTMLResponse)
def templates_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/my-apps", response_class=HTMLResponse)
def my_apps(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/evaluation", response_class=HTMLResponse)
def evaluation(request: Request):
    return templates.TemplateResponse("evaluation.html", {"request": request})


@app.get("/api/eval")
def api_eval():
    return evaluate_dataset()


@app.get("/settings", response_class=HTMLResponse)
def settings(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/generate")
def generate(request: Request, prompt: str = Form(...)):
    intent = extract_intent(prompt)
    architecture = design_architecture(intent)
    config = generate_app_config(intent, architecture)
    report = validate_config(config)
    repairs = []
    if not report.valid:
        config = repair_config(config)
        report = validate_config(config)
        repairs.append("auto-repaired")
    runtime_report = simulate_runtime(config)
    response = {
        "config": config.model_dump(),
        "validation": report.model_dump(),
        "runtime": runtime_report.model_dump(),
        "repairs": repairs,
    }
    return templates.TemplateResponse("generate.html", {"request": request, "response": response, "prompt": prompt})


@app.post("/api/generate")
def api_generate(payload: dict):
    prompt = payload.get("prompt", "")
    intent = extract_intent(prompt)
    architecture = design_architecture(intent)
    config = generate_app_config(intent, architecture)
    report = validate_config(config)
    repairs = []
    if not report.valid:
        config = repair_config(config)
        report = validate_config(config)
        repairs.append("auto-repaired")
    runtime_report = simulate_runtime(config)
    return JSONResponse(
        content={
            "config": config.model_dump(),
            "validation": report.model_dump(),
            "runtime": runtime_report.model_dump(),
            "repairs": repairs,
        }
    )
