from typing import Annotated

from fastapi import Depends, Request

from src.api.dependencies.authentication_deps import AuthenticationDeps
from src.api.dependencies.cache_deps import CacheManagerDeps
from src.api.dependencies.database_deps import AlchemySessionDeps
from src.domain.registry.dispatcher import Dispatcher


# Share alchemy session dependency
async def get_dispatcher(
    request: Request,
    async_session: AlchemySessionDeps,
    user: AuthenticationDeps,
    cache_manager: CacheManagerDeps,
):
    cq_registry = request.app.state.cq_registry
    dependency_plan = request.app.state.ioc_container_plan
    dispatcher = Dispatcher(
        async_session=async_session,
        cache_manager=cache_manager,
        user=user,
        cq_registry=cq_registry,
        dependency_plan=dependency_plan,
    )
    return dispatcher


DispatcherDeps = Annotated[Dispatcher, Depends(get_dispatcher)]
