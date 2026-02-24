from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from app.api.v1.auth.router import router as auth_router
from app.database import engine, Base
from app.utils.response import error_response, success_response

# Automatically creates tables mapped in SQLAlchemy
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Chat App Backend",
    description="FastAPI Backend focused on handling Auth, Chats, and File Transfers."
)

# Exception handler to ensure validation errors follow the standard format
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content=error_response(message="Validation error", details=exc.errors()),
    )

# Exception handler to ensure general errors follow standard format
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content=error_response(message="Internal server error", details=str(exc)),
    )
    
app.include_router(auth_router, prefix="/api/v1")

@app.get("/")
def read_root():
    return success_response(message="Backend engine is running", data={"status": "ok"})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
