from fastapi import APIRouter


health_router = APIRouter(
    tags=["Health"],
)


@health_router.get(
    "/health",
    summary="Health Check",
)
def health_check():
    return {
        "status": "ok",
    }