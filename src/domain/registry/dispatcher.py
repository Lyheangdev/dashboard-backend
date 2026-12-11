from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.user_entity import UserEntity
from src.domain.interface.business_registry import HandlerStruct
from src.domain.registry.command_query_registry import RegisterApplicationCQType
from src.domain.registry.ioc_container import DependencyPlanType, global_register_instances
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager


class Dispatcher:
    # inject global dependency here
    def __init__(
        self,
        *,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        user: UserEntity,
        cq_registry: RegisterApplicationCQType,
        dependency_plan: DependencyPlanType,
        redis: Redis,
        system_cache: SystemCacheService,
    ):
        self.async_session = async_session
        self.cache_manager = cache_manager
        self.user = user
        self.command_query_registry = cq_registry
        self.dependency_plan = dependency_plan
        self.redis = redis
        self.system_cache = system_cache

    # Add global deps, please do something into this method
    def resolve_global_singleton_registration(self, cls: type) -> object | None:
        if cls is AsyncSession:
            return self.async_session
        elif cls is CacheManager:
            return self.cache_manager
        elif cls is UserEntity:
            return self.user
        elif cls is Redis:
            return self.redis
        elif cls is SystemCacheService:
            return self.system_cache
        else:
            return None

    def resolve_dependencies(self, handler_cls: type):
        plan = self.dependency_plan.get(handler_cls)

        if plan is None:
            raise RuntimeError(f"Missing dependency plan: {handler_cls.__name__}")

        dependencies = {}

        for deps in plan:
            deps_type = deps.depency_type

            if deps_type in global_register_instances:
                cls_type = global_register_instances.get(deps_type)
                factory = self.resolve_global_singleton_registration(cls_type)
            else:
                factory = deps.factory(self.async_session)
            dependencies[deps.name] = factory
        return dependencies

    async def handle[CR](self, cr: CR):
        registration = self.command_query_registry.get(type(cr))

        if registration is None:
            raise RuntimeError(f"Missing registration of : {type(cr).__name__}")

        handler_cls = registration.handler
        dependencies = self.resolve_dependencies(handler_cls)

        cq_handler: HandlerStruct = handler_cls(**dependencies)
        return await cq_handler.handle(cr)
