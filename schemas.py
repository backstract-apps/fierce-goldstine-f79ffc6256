from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class MaysonIntegrations(BaseModel):
    provider: str
    access_token: str
    token_type: str
    refresh_token: Optional[str]=None
    expires_in: Optional[Union[int, float]]=None
    expires_at: datetime.time
    scope: Optional[str]=None
    token_metadata: Optional[str]=None
    is_active: int
    connected_at: datetime.time
    updated_at: datetime.time


class ReadMaysonIntegrations(BaseModel):
    provider: str
    access_token: str
    token_type: str
    refresh_token: Optional[str]=None
    expires_in: Optional[Union[int, float]]=None
    expires_at: datetime.time
    scope: Optional[str]=None
    token_metadata: Optional[str]=None
    is_active: int
    connected_at: datetime.time
    updated_at: datetime.time
    class Config:
        from_attributes = True


class Tasks(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    is_completed: Optional[Union[int, float]]=None
    priority: Optional[str]=None
    due_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadTasks(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    is_completed: Optional[Union[int, float]]=None
    priority: Optional[str]=None
    due_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostTasks(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    is_completed: Optional[Union[int, float]]=None
    priority: Optional[str]=None
    due_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTasksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    is_completed: Optional[Union[int, float]]=None
    priority: Optional[str]=None
    due_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutIntegrationNotionUpdateDatabase(BaseModel):
    database_id: str = Field(..., max_length=100)
    title: Optional[str]=None
    description: Optional[str]=None
    parent_page_id: Optional[str]=None

    class Config:
        from_attributes = True



class PostIntegrationNotionSearchPage(BaseModel):
    search_term: str = Field(..., max_length=255)

    class Config:
        from_attributes = True



class PutIntegrationNotionModifyPage(BaseModel):
    page_id: str = Field(..., max_length=100)
    data_source_id: Optional[str]=None
    properties: Optional[str]=None

    class Config:
        from_attributes = True



class PostIntegrationNotionCreatePage(BaseModel):
    page_title: str = Field(..., max_length=255)
    data_source_id: Optional[str]=None
    properties: Optional[str]=None

    class Config:
        from_attributes = True



class PutIntegrationNotionUpdatePageMarkdown(BaseModel):
    page_id: str = Field(..., max_length=100)
    old_string: str = Field(..., max_length=2000)
    new_string: str = Field(..., max_length=2000)

    class Config:
        from_attributes = True



class PutIntegrationNotionAppendBlockChildren(BaseModel):
    block_id: str = Field(..., max_length=100)
    content: str = Field(..., max_length=2000)

    class Config:
        from_attributes = True



class PutIntegrationNotionUpdateBlock(BaseModel):
    block_id: str = Field(..., max_length=100)
    content: str = Field(..., max_length=2000)

    class Config:
        from_attributes = True



class PostIntegrationNotionCreateDatabase(BaseModel):
    parent_page_id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None

    class Config:
        from_attributes = True



class PostIntegrationNotionCreateDataSource(BaseModel):
    parent_database_id: str = Field(..., max_length=100)
    properties: Any = Field(...)
    title: Optional[str]=None

    class Config:
        from_attributes = True



class PutIntegrationNotionUpdateDataSource(BaseModel):
    data_source_id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)

    class Config:
        from_attributes = True



class PostIntegrationNotionQueryDataSource(BaseModel):
    data_source_id: str = Field(..., max_length=100)
    filter_properties: Optional[Any]=None
    sorts: Optional[Any]=None
    filter: Optional[Any]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetTasksIdQueryParams(BaseModel):
    """Query parameter validation for get_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTasksIdQueryParams(BaseModel):
    """Query parameter validation for delete_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetIntegrationNotionRetrieveDataSourceQueryParams(BaseModel):
    """Query parameter validation for get_integration_notion_retrieve_data_source"""
    data_source_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class GetIntegrationNotionRetrievePageQueryParams(BaseModel):
    """Query parameter validation for get_integration_notion_retrieve_page"""
    page_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class GetIntegrationNotionPageMarkdownQueryParams(BaseModel):
    """Query parameter validation for get_integration_notion_page_markdown"""
    page_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class GetIntegrationNotionRetrieveBlockQueryParams(BaseModel):
    """Query parameter validation for get_integration_notion_retrieve_block"""
    block_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class GetIntegrationNotionRetrieveDataSourceSimpleQueryParams(BaseModel):
    """Query parameter validation for get_integration_notion_retrieve_data_source_simple"""
    data_source_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class GetIntegrationNotionListDataSourceTemplatesQueryParams(BaseModel):
    """Query parameter validation for get_integration_notion_list_data_source_templates"""
    data_source_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class GetIntegrationNotionRetrievePropertyQueryParams(BaseModel):
    """Query parameter validation for get_integration_notion_retrieve_property"""
    page_id: Optional[str] = Field(None)
    property_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class GetIntegrationNotionRetrieveBlockChildrenQueryParams(BaseModel):
    """Query parameter validation for get_integration_notion_retrieve_block_children"""
    block_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class GetIntegrationNotionRetrieveDatabaseQueryParams(BaseModel):
    """Query parameter validation for get_integration_notion_retrieve_database"""
    database_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class DeleteIntegrationNotionDeleteBlockQueryParams(BaseModel):
    """Query parameter validation for delete_integration_notion_delete_block"""
    block_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True
