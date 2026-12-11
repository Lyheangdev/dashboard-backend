import inspect
from typing import get_type_hints

from redis.asyncio import Redis

from src.domain.entities.user_entity import UserEntity
from src.domain.registry.command_query_registry import RegisterApplicationCQType
from src.domain.registry.dependency_registry import RegisterApplicationDependenciesType
from src.domain.registry.dependency_sentimen_type import AsyncSession, DependencySpec
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager

# Add global dependency here, please not, it must be singleton
global_register_instances = {
    AsyncSession: AsyncSession,
    CacheManager: CacheManager,
    UserEntity: UserEntity,
    Redis: Redis,
    SystemCacheService: SystemCacheService,
}

type DependencyPlanType = dict[type, tuple[DependencySpec]]


# @! All service is baed this class, if this class failed or broken, the entire service stop.
def load_ioc_container(
    commands_queries_registry: RegisterApplicationCQType,
    denpencies_registry: RegisterApplicationDependenciesType,
) -> DependencyPlanType:
    plan = {}

    for registration in commands_queries_registry.values():
        handler_cls = registration.handler

        specs = []

        inspect_signature = inspect.signature(handler_cls.__init__)
        inspect_annotation = get_type_hints(handler_cls.__init__)

        for name, parms in inspect_signature.parameters.items():
            if name == "self":
                continue

            if parms.kind in [inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD]:
                raise TypeError(
                    f"Unsupported constructor parameter: {handler_cls.__name__}.{name}"
                )

            deps_type = inspect_annotation.get(name)

            if deps_type is None:
                if parms.default is not inspect.Parameter.empty:
                    continue
                raise TypeError(f"Missing annotation: {handler_cls.__name__}.{name}")

            if deps_type in global_register_instances:
                deps_factory = None

            else:
                deps_factory = denpencies_registry.get(deps_type)
                if deps_factory is None:
                    if parms.default is not inspect.Parameter.empty:
                        continue

                    raise TypeError(
                        f"Unregistered dependency: {deps_type} in {handler_cls.__name__}"
                    )

            specs.append(DependencySpec(name=name, depency_type=deps_type, factory=deps_factory))

        plan[handler_cls] = tuple(specs)

    return plan
