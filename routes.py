from fastapi import APIRouter, Request, Depends, HTTPException, UploadFile, Query, Form, File
from sqlalchemy.orm import Session
from typing import List, Annotated, Optional
import service, models, schemas
from database import SessionLocal
from middleware.application_middleware import notion_integration_platform_notion_integration_group_dependency, default_dependency


router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get('/users/')
async def get_users(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.get_users(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/tasks/')
async def get_tasks(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.get_tasks(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/tasks/id/')
async def get_tasks_id(request: Request, query: schemas.GetTasksIdQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.get_tasks_id(request, db, query.id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/users/id/')
async def get_users_id(request: Request, query: schemas.GetUsersIdQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.get_users_id(request, db, query.id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/tasks/')
async def post_tasks(request: Request, raw_data: schemas.PostTasks, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.post_tasks(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/tasks/id/')
async def put_tasks_id(request: Request, raw_data: schemas.PutTasksId, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.put_tasks_id(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/users/')
async def post_users(request: Request, raw_data: schemas.PostUsers, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.post_users(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/users/id/')
async def put_users_id(request: Request, raw_data: schemas.PutUsersId, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.put_users_id(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.delete('/tasks/id/')
async def delete_tasks_id(request: Request, query: schemas.DeleteTasksIdQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.delete_tasks_id(request, db, query.id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.delete('/users/id/')
async def delete_users_id(request: Request, query: schemas.DeleteUsersIdQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.delete_users_id(request, db, query.id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/integration/notion/update-database')
async def put_integration_notion_update_database(request: Request, raw_data: schemas.PutIntegrationNotionUpdateDatabase, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.put_integration_notion_update_database(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/retrieve-data-source')
async def get_integration_notion_retrieve_data_source(request: Request, query: schemas.GetIntegrationNotionRetrieveDataSourceQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_retrieve_data_source(request, db, query.data_source_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/retrieve-page')
async def get_integration_notion_retrieve_page(request: Request, query: schemas.GetIntegrationNotionRetrievePageQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_retrieve_page(request, db, query.page_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/notion/search-page')
async def post_integration_notion_search_page(request: Request, raw_data: schemas.PostIntegrationNotionSearchPage, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_notion_search_page(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/page-markdown')
async def get_integration_notion_page_markdown(request: Request, query: schemas.GetIntegrationNotionPageMarkdownQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_page_markdown(request, db, query.page_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/retrieve-block')
async def get_integration_notion_retrieve_block(request: Request, query: schemas.GetIntegrationNotionRetrieveBlockQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_retrieve_block(request, db, query.block_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/retrieve-data-source-simple')
async def get_integration_notion_retrieve_data_source_simple(request: Request, query: schemas.GetIntegrationNotionRetrieveDataSourceSimpleQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_retrieve_data_source_simple(request, db, query.data_source_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/integration/notion/modify-page')
async def put_integration_notion_modify_page(request: Request, raw_data: schemas.PutIntegrationNotionModifyPage, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.put_integration_notion_modify_page(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/notion/create-page')
async def post_integration_notion_create_page(request: Request, raw_data: schemas.PostIntegrationNotionCreatePage, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_notion_create_page(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/list-data-source-templates')
async def get_integration_notion_list_data_source_templates(request: Request, query: schemas.GetIntegrationNotionListDataSourceTemplatesQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_list_data_source_templates(request, db, query.data_source_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/retrieve-property')
async def get_integration_notion_retrieve_property(request: Request, query: schemas.GetIntegrationNotionRetrievePropertyQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_retrieve_property(request, db, query.page_id, query.property_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/integration/notion/update-page-markdown')
async def put_integration_notion_update_page_markdown(request: Request, raw_data: schemas.PutIntegrationNotionUpdatePageMarkdown, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.put_integration_notion_update_page_markdown(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/integration/notion/append-block-children')
async def put_integration_notion_append_block_children(request: Request, raw_data: schemas.PutIntegrationNotionAppendBlockChildren, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.put_integration_notion_append_block_children(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/retrieve-block-children')
async def get_integration_notion_retrieve_block_children(request: Request, query: schemas.GetIntegrationNotionRetrieveBlockChildrenQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_retrieve_block_children(request, db, query.block_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/retrieve-database')
async def get_integration_notion_retrieve_database(request: Request, query: schemas.GetIntegrationNotionRetrieveDatabaseQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_retrieve_database(request, db, query.database_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/integration/notion/update-block')
async def put_integration_notion_update_block(request: Request, raw_data: schemas.PutIntegrationNotionUpdateBlock, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.put_integration_notion_update_block(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.delete('/integration/notion/delete-block')
async def delete_integration_notion_delete_block(request: Request, query: schemas.DeleteIntegrationNotionDeleteBlockQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.delete_integration_notion_delete_block(request, db, query.block_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/notion/create-database')
async def post_integration_notion_create_database(request: Request, raw_data: schemas.PostIntegrationNotionCreateDatabase, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_notion_create_database(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/notion/create-data-source')
async def post_integration_notion_create_data_source(request: Request, raw_data: schemas.PostIntegrationNotionCreateDataSource, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_notion_create_data_source(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/integration/notion/update-data-source')
async def put_integration_notion_update_data_source(request: Request, raw_data: schemas.PutIntegrationNotionUpdateDataSource, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.put_integration_notion_update_data_source(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/notion/query-data-source')
async def post_integration_notion_query_data_source(request: Request, raw_data: schemas.PostIntegrationNotionQueryDataSource, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_notion_query_data_source(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

