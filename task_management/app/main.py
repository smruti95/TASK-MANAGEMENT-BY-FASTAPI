from fastapi import FastAPI
from app.routers import auth_router, user_router, project_router, task_router
from app.core.middleware import setup_middleware


app = FastAPI(title="Task Management API",
     description="Task Management API",
     version="1.0.0")

# Setup Middlewares
setup_middleware(app)


# Include Routers
app.include_router(auth_router.router, prefix="/auth", tags=["Auth"])
app.include_router(user_router.router, prefix="/users", tags=["Users"])
app.include_router(project_router.router, prefix="/projects", tags=["Projects"])
app.include_router(task_router.router, prefix="/tasks", tags=["Tasks"])