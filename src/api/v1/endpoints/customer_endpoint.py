from typing import Annotated

from fastapi import APIRouter, Path, Query

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.customer.create_customer_command import CreateCustomerCommand
from src.application.commands.customer.delete_any_customers_command import (
    DeleteAnyCustomerCommand,
)
from src.application.commands.customer.delete_customer_command import DeleteCustomerCommand
from src.application.commands.customer.update_customer_command import UpdateCustomerCommand
from src.application.queries.customer.get_customer_query import GetCustomerQuery
from src.application.queries.customer.get_customers_query import GetCustomersQuery
from src.domain.dtos.customer.customer_dtos import (
    CreateCustomerDto,
    CustomerDto,
    DeleteAnyCustomerDto,
    UpdateCustomerDto,
)
from src.domain.dtos.response_dtos import (
    ApiCollectionResponse,
    ApiSingletonResponse,
    BasePagination,
)
from src.domain.enums.authorities_enum import EPermission
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("Customer Resource")
router = APIRouter(prefix="/admin/customers", tags=[EApiTag.CUSTOMER])


# @! Get all customers
@router.get(
    "",
    response_model=ApiCollectionResponse[CustomerDto],
    dependencies=[AuthorizationDeps(permission=EPermission.CUSTOMER_READ)],
    name="Get all customers",
)
async def get_all_customers(
    pageable: Annotated[BasePagination, Query()], dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        GetCustomersQuery(page=pageable.page, page_size=pageable.page_size)
    )


# @! Get customer
@router.get(
    "/{customer_id}",
    response_model=ApiSingletonResponse[CustomerDto],
    dependencies=[AuthorizationDeps(permission=EPermission.CUSTOMER_READ)],
    name="Get customer",
)
async def get_customer(customer_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(GetCustomerQuery(customer_id=customer_id))


# @! Create customer
@router.post(
    "",
    response_model=ApiSingletonResponse[CustomerDto],
    dependencies=[AuthorizationDeps(permission=EPermission.CUSTOMER_WRITE)],
    name="Create customer",
)
async def create_customer(payload: CreateCustomerDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(
        CreateCustomerCommand(name=payload.name, description=payload.description)
    )


# @! Update customer
@router.put(
    "/{customer_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.CUSTOMER_UPDATE)],
    name="Update customer",
)
async def update_customer(
    customer_id: Annotated[int, Path()], payload: UpdateCustomerDto, dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        UpdateCustomerCommand(
            customer_id=customer_id, name=payload.name, description=payload.description
        )
    )


# @! Delete customer
@router.delete(
    "/{customer_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.CUSTOMER_DELETE)],
    name="Delete customer",
)
async def delete_customer(customer_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(DeleteCustomerCommand(customer_id=customer_id))


# @! Delete any customers
@router.delete(
    "",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.CUSTOMER_DELETE)],
    name="Delete any customers",
)
async def delete_any_customers(payload: DeleteAnyCustomerDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(DeleteAnyCustomerCommand(customer_ids=payload.customer_ids))
