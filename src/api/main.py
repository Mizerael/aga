import uvicorn
from fastapi import FastAPI

from api.moderation.router import router

app = FastAPI(title="AI Guardrails")
app.include_router(router)


def main() -> None:
    uvicorn.run(app, env_file=".env")


if __name__ == "__main__":
    main()
