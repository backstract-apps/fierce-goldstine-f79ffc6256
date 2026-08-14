from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_tasks(
    request: Request,
    db: Session,
):

    query = db.query(models.Tasks)

    tasks_all = query.all()
    tasks_all = (
        [new_data.to_dict() for new_data in tasks_all] if tasks_all else tasks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_all": tasks_all},
    }
    return res


async def get_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    tasks_one = query.first()

    tasks_one = (
        (tasks_one.to_dict() if hasattr(tasks_one, "to_dict") else vars(tasks_one))
        if tasks_one
        else tasks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_one": tasks_one},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostTasks,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    description: str = raw_data.description
    is_completed: Union[int, float] = raw_data.is_completed
    priority: str = raw_data.priority
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "priority": priority,
        "description": description,
        "due_date_dt": due_date_dt,
        "is_completed": is_completed,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_tasks = models.Tasks(**record_to_be_added)
    db.add(new_tasks)
    db.commit()
    db.refresh(new_tasks)
    tasks_inserted_record = new_tasks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_inserted_record": tasks_inserted_record},
    }
    return res


async def put_tasks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTasksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    description: str = raw_data.description
    is_completed: Union[int, float] = raw_data.is_completed
    priority: str = raw_data.priority
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))
    tasks_edited_record = query.first()

    if tasks_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "priority": priority,
            "description": description,
            "due_date_dt": due_date_dt,
            "is_completed": is_completed,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(tasks_edited_record, key, value)

        db.commit()

        db.refresh(tasks_edited_record)

        tasks_edited_record = (
            tasks_edited_record.to_dict()
            if hasattr(tasks_edited_record, "to_dict")
            else vars(tasks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_edited_record": tasks_edited_record},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tasks_deleted = record_to_delete.to_dict()
    else:
        tasks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_deleted": tasks_deleted},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_integration_notion_update_database(
    request: Request,
    db: Session,
    raw_data: schemas.PutIntegrationNotionUpdateDatabase,
):
    database_id: str = raw_data.database_id
    title: str = raw_data.title
    description: str = raw_data.description
    parent_page_id: str = raw_data.parent_page_id

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(401, "Notion integration is not connected")

        import httpx

        body = {}
        if parent_page_id:
            body["parent"] = {"type": "page_id", "page_id": parent_page_id}
        if title:
            body["title"] = [{"type": "text", "text": {"content": title}}]
        if description:
            body["description"] = [{"type": "text", "text": {"content": description}}]

        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient() as client:
            apiResponse = await client.patch(
                f"https://api.notion.com/v1/databases/{database_id}",
                headers=headers,
                json=body,
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_retrieve_data_source(
    request: Request,
    db: Session,
    data_source_id: str,
):

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {"Authorization": f"Bearer {token}", "Notion-Version": "2026-03-11"}
        async with httpx.AsyncClient() as client:
            apiResponse = await client.get(
                f"https://api.notion.com/v1/data_sources/{data_source_id}",
                headers=headers,
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_retrieve_page(
    request: Request,
    db: Session,
    page_id: str,
):

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {"Authorization": f"Bearer {token}", "Notion-Version": "2026-03-11"}
        async with httpx.AsyncClient() as client:
            apiResponse = await client.get(
                f"https://api.notion.com/v1/pages/{page_id}", headers=headers
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def post_integration_notion_search_page(
    request: Request,
    db: Session,
    raw_data: schemas.PostIntegrationNotionSearchPage,
):
    search_term: str = raw_data.search_term

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }
        payload = {
            "query": search_term,
            "filter": {"property": "object", "value": "page"},
        }
        async with httpx.AsyncClient() as client:
            apiResponse = await client.post(
                "https://api.notion.com/v1/search", headers=headers, json=payload
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_page_markdown(
    request: Request,
    db: Session,
    page_id: str,
):

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {"Authorization": f"Bearer {token}", "Notion-Version": "2026-03-11"}
        async with httpx.AsyncClient() as client:
            apiResponse = await client.get(
                f"https://api.notion.com/v1/pages/{page_id}/markdown", headers=headers
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_retrieve_block(
    request: Request,
    db: Session,
    block_id: str,
):

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {"Authorization": f"Bearer {token}", "Notion-Version": "2026-03-11"}
        async with httpx.AsyncClient() as client:
            apiResponse = await client.get(
                f"https://api.notion.com/v1/blocks/{block_id}", headers=headers
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_retrieve_data_source_simple(
    request: Request,
    db: Session,
    data_source_id: str,
):

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {"Authorization": f"Bearer {token}", "Notion-Version": "2026-03-11"}
        async with httpx.AsyncClient() as client:
            apiResponse = await client.get(
                f"https://api.notion.com/v1/data_sources/{data_source_id}",
                headers=headers,
            )
        notion_response = apiResponse.json()

        def simplify_data_source(data_source: dict) -> dict:
            try:
                simple_properties = {}
                for name, definition in data_source["properties"].items():
                    property_type = definition["type"]
                    simple_property = {"type": property_type}
                    if property_type == "select":
                        simple_property["options"] = [
                            option["name"] for option in definition["select"]["options"]
                        ]
                    elif property_type == "multi_select":
                        simple_property["options"] = [
                            option["name"]
                            for option in definition["multi_select"]["options"]
                        ]
                    simple_properties[name] = simple_property
                return {
                    "data_source_id": data_source["id"],
                    "title": (
                        data_source["title"][0]["plain_text"]
                        if data_source.get("title")
                        else ""
                    ),
                    "properties": simple_properties,
                }
            except Exception as e:
                raise ValueError(f"Failed to load properties: {e}")

        notion_response = (
            simplify_data_source(notion_response)
            if notion_response.get("status") != 404
            else notion_response
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def put_integration_notion_modify_page(
    request: Request,
    db: Session,
    raw_data: schemas.PutIntegrationNotionModifyPage,
):
    page_id: str = raw_data.page_id
    data_source_id: str = raw_data.data_source_id
    properties: str = raw_data.properties

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )

        token = getattr(_notion_ns, "token", None) if _notion_ns else None

        if not token:
            raise HTTPException(401, "Notion integration is not connected")

        # properties is a JSON string in the incoming request
        try:
            properties = json.loads(properties)
        except json.JSONDecodeError:
            raise HTTPException(400, "properties must contain valid JSON")

        if not isinstance(properties, dict):
            raise HTTPException(400, "properties must be a JSON object")

        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }

        import httpx

        async with httpx.AsyncClient() as client:

            # Get current data source schema
            data_source_response = await client.get(
                f"https://api.notion.com/v1/data_sources/{data_source_id}",
                headers=headers,
            )

            if data_source_response.status_code >= 400:
                raise HTTPException(
                    data_source_response.status_code, data_source_response.json()
                )

            data_source = data_source_response.json()
            data_source_properties = data_source["properties"]

            # Convert friendly properties to Notion properties
            notion_properties = {}

            def notion_property_value(property_definition: dict, value) -> dict:
                property_type = property_definition["type"]
                if property_type == "title":
                    return {
                        "title": [
                            {
                                "type": "text",
                                "text": {"content": value},
                            }
                        ]
                    }
                if property_type == "rich_text":
                    return {
                        "rich_text": [
                            {
                                "type": "text",
                                "text": {"content": value},
                            }
                        ]
                    }
                if property_type == "select":
                    return {"select": {"name": value}}
                if property_type == "number":
                    return {"number": value}
                if property_type == "checkbox":
                    return {"checkbox": value}
                if property_type == "url":
                    return {"url": value}
                if property_type == "email":
                    return {"email": value}
                if property_type == "date":
                    return {"date": {"start": value}}
                raise HTTPException(
                    400, f"Unsupported Notion property type: {property_type}"
                )

            for property_name, value in properties.items():
                definition = data_source_properties.get(property_name)
                if not definition:
                    raise HTTPException(
                        400,
                        f"Property '{property_name}' does not exist in the data source",
                    )
                notion_properties[property_name] = notion_property_value(
                    definition, value
                )

            # Send to Notion
            body = {"properties": notion_properties}
            api_response = await client.patch(
                f"https://api.notion.com/v1/pages/{page_id}",
                headers=headers,
                json=body,
            )

            if api_response.status_code >= 400:
                raise HTTPException(api_response.status_code, api_response.json())

            return api_response.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def post_integration_notion_create_page(
    request: Request,
    db: Session,
    raw_data: schemas.PostIntegrationNotionCreatePage,
):
    page_title: str = raw_data.page_title
    data_source_id: str = raw_data.data_source_id
    properties: str = raw_data.properties

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )

        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(401, "Notion integration is not connected")

        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }

        def is_valid_input(data_source_id, properties):
            # P1: Validate data_source_id :: Check that it's not None, not empty (""), and not just spaces ("  ")
            if not data_source_id or not str(data_source_id).strip():
                print(
                    "Failed Priority 1: data_source_id is None, empty, or whitespace."
                )
                return False

            # P2: Validate properties :: Must be either a Python dict (JSON object) or a valid non-empty string
            if properties is None:
                print("Failed Priority 2: properties is None.")
                return False

            # Check 2A: Is it a Python dictionary (already parsed JSON)?
            if isinstance(properties, dict):
                return True

            # Check 2B: Is it a valid non-empty string?
            if isinstance(properties, str) and properties.strip():
                # If 'properties' must strictly be a valid JSON string, parse it:
                try:
                    json.loads(properties)
                    return True
                except (json.JSONDecodeError, TypeError):
                    # If ANY non-empty string is allowed (even non-JSON), return True here instead.
                    print("Failed Priority 2: string is not valid JSON format.")
                    return False

            return False

        import httpx

        async with httpx.AsyncClient() as client:

            if is_valid_input(data_source_id, properties):

                # 1. Retrieve the current data source schema
                data_source_response = await client.get(
                    f"https://api.notion.com/v1/data_sources/{data_source_id}",
                    headers=headers,
                )

                if data_source_response.status_code >= 400:
                    raise HTTPException(
                        data_source_response.status_code, data_source_response.json()
                    )

                data_source = data_source_response.json()
                data_source_properties = data_source.get("properties", {})

                # 2. Find the title property
                title_property_name = None

                for property_name, definition in data_source_properties.items():
                    if definition.get("type") == "title":
                        title_property_name = property_name
                        break

                if not title_property_name:
                    raise HTTPException(
                        400, "Data source does not contain a title property"
                    )

                # 3. Build Notion properties
                notion_properties = {}

                # page_title always controls the title property
                notion_properties[title_property_name] = {
                    "title": [{"type": "text", "text": {"content": page_title}}]
                }

                def notion_property_value(property_definition: dict, value) -> dict:
                    property_type = property_definition["type"]
                    if property_type == "title":
                        return {
                            "title": [
                                {
                                    "type": "text",
                                    "text": {"content": value},
                                }
                            ]
                        }
                    if property_type == "rich_text":
                        return {
                            "rich_text": [
                                {
                                    "type": "text",
                                    "text": {"content": value},
                                }
                            ]
                        }
                    if property_type == "select":
                        return {"select": {"name": value}}
                    if property_type == "number":
                        return {"number": value}
                    if property_type == "checkbox":
                        return {"checkbox": value}
                    if property_type == "url":
                        return {"url": value}
                    if property_type == "email":
                        return {"email": value}
                    if property_type == "date":
                        return {"date": {"start": value}}
                    raise HTTPException(
                        400, f"Unsupported Notion property type: {property_type}"
                    )

                # 4. Convert additional user-friendly properties
                for property_name, value in properties.items():
                    definition = data_source_properties.get(property_name)
                    if not definition:
                        raise HTTPException(
                            400,
                            f"Property '{property_name}' does not exist in the data source",
                        )

                    # Don't allow the client to override page_title through properties.
                    if definition.get("type") == "title":
                        continue

                    property_type = definition.get("type")

                    # Validate select values against current schema
                    if property_type == "select":
                        options = definition.get("select", {}).get("options", [])

                        allowed_values = {option["name"] for option in options}

                        if value not in allowed_values:
                            raise HTTPException(
                                400,
                                f"Invalid value '{value}' for property '{property_name}'. Allowed values: {allowed_values}",
                            )

                    notion_properties[property_name] = notion_property_value(
                        definition, value
                    )

                body = {
                    "parent": {"data_source_id": data_source_id},
                    "properties": notion_properties,
                }

            else:
                body = {
                    "parent": {"workspace": True},
                    "properties": {
                        "title": [{"type": "text", "text": {"content": page_title}}]
                    },
                }

            # 5. Create Notion page
            api_response = await client.post(
                "https://api.notion.com/v1/pages",
                headers=headers,
                json=body,
            )

            if api_response.status_code >= 400:
                raise HTTPException(api_response.status_code, api_response.json())

            notion_response = api_response.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_list_data_source_templates(
    request: Request,
    db: Session,
    data_source_id: str,
):

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {"Authorization": f"Bearer {token}", "Notion-Version": "2026-03-11"}
        async with httpx.AsyncClient() as client:
            apiResponse = await client.get(
                f"https://api.notion.com/v1/data_sources/{data_source_id}/templates",
                headers=headers,
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_retrieve_property(
    request: Request,
    db: Session,
    page_id: str,
    property_id: str,
):

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {"Authorization": f"Bearer {token}", "Notion-Version": "2026-03-11"}
        async with httpx.AsyncClient() as client:
            apiResponse = await client.get(
                f"https://api.notion.com/v1/pages/{page_id}/properties/{property_id}",
                headers=headers,
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def put_integration_notion_update_page_markdown(
    request: Request,
    db: Session,
    raw_data: schemas.PutIntegrationNotionUpdatePageMarkdown,
):
    page_id: str = raw_data.page_id
    old_string: str = raw_data.old_string
    new_string: str = raw_data.new_string

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        body = {
            "type": "update_content",
            "update_content": {
                "content_updates": [{"old_str": old_string, "new_str": new_string}]
            },
        }
        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient() as client:
            apiResponse = await client.patch(
                f"https://api.notion.com/v1/pages/{page_id}/markdown",
                headers=headers,
                json=body,
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def put_integration_notion_append_block_children(
    request: Request,
    db: Session,
    raw_data: schemas.PutIntegrationNotionAppendBlockChildren,
):
    block_id: str = raw_data.block_id
    content: str = raw_data.content

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        body = {
            "children": [
                {
                    "type": "paragraph",
                    "paragraph": {"rich_text": [{"text": {"content": content}}]},
                }
            ]
        }
        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient() as client:
            apiResponse = await client.patch(
                f"https://api.notion.com/v1/blocks/{block_id}/children",
                headers=headers,
                json=body,
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_retrieve_block_children(
    request: Request,
    db: Session,
    block_id: str,
):

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {"Authorization": f"Bearer {token}", "Notion-Version": "2026-03-11"}
        async with httpx.AsyncClient() as client:
            apiResponse = await client.get(
                f"https://api.notion.com/v1/blocks/{block_id}/children", headers=headers
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_retrieve_database(
    request: Request,
    db: Session,
    database_id: str,
):

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {"Authorization": f"Bearer {token}", "Notion-Version": "2026-03-11"}
        async with httpx.AsyncClient() as client:
            apiResponse = await client.get(
                f"https://api.notion.com/v1/databases/{database_id}",
                headers=headers,
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def put_integration_notion_update_block(
    request: Request,
    db: Session,
    raw_data: schemas.PutIntegrationNotionUpdateBlock,
):
    block_id: str = raw_data.block_id
    content: str = raw_data.content

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        body = {"paragraph": {"rich_text": [{"text": {"content": content}}]}}
        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient() as client:
            apiResponse = await client.patch(
                f"https://api.notion.com/v1/blocks/{block_id}",
                headers=headers,
                json=body,
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def delete_integration_notion_delete_block(
    request: Request,
    db: Session,
    block_id: str,
):

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {"Authorization": f"Bearer {token}", "Notion-Version": "2026-03-11"}
        async with httpx.AsyncClient() as client:
            apiResponse = await client.delete(
                f"https://api.notion.com/v1/blocks/{block_id}", headers=headers
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def post_integration_notion_create_database(
    request: Request,
    db: Session,
    raw_data: schemas.PostIntegrationNotionCreateDatabase,
):
    parent_page_id: str = raw_data.parent_page_id
    title: str = raw_data.title
    description: str = raw_data.description

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(401, "Notion integration is not connected")

        import httpx

        body = {
            "parent": {"type": "page_id", "page_id": parent_page_id},
            "title": [{"type": "text", "text": {"content": title}}],
        }
        if description:
            body["description"] = [{"type": "text", "text": {"content": description}}]

        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient() as client:
            apiResponse = await client.post(
                "https://api.notion.com/v1/databases",
                headers=headers,
                json=body,
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def post_integration_notion_create_data_source(
    request: Request,
    db: Session,
    raw_data: schemas.PostIntegrationNotionCreateDataSource,
):
    parent_database_id: str = raw_data.parent_database_id
    properties: dict = raw_data.properties
    title: str = raw_data.title

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(401, "Notion integration is not connected")

        import httpx

        body = {
            "parent": {"type": "database_id", "database_id": parent_database_id},
            "properties": properties,
        }
        if title:
            body["title"] = [{"type": "text", "text": {"content": title}}]

        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient() as client:
            apiResponse = await client.post(
                "https://api.notion.com/v1/data_sources",
                headers=headers,
                json=body,
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def put_integration_notion_update_data_source(
    request: Request,
    db: Session,
    raw_data: schemas.PutIntegrationNotionUpdateDataSource,
):
    data_source_id: str = raw_data.data_source_id
    title: str = raw_data.title

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(401, "Notion integration is not connected")

        import httpx

        body = {"title": [{"type": "text", "text": {"content": title}}]}

        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient() as client:
            apiResponse = await client.patch(
                f"https://api.notion.com/v1/data_sources/{data_source_id}",
                headers=headers,
                json=body,
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def post_integration_notion_query_data_source(
    request: Request,
    db: Session,
    raw_data: schemas.PostIntegrationNotionQueryDataSource,
):
    data_source_id: str = raw_data.data_source_id
    filter_properties: list = raw_data.filter_properties
    sorts: list = raw_data.sorts
    filter: dict = raw_data.filter

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(401, "Notion integration is not connected")

        import httpx

        body = {}
        if filter_properties:
            body["filter_properties"] = filter_properties
        if sorts:
            body["sorts"] = sorts
        if filter:
            body["filter"] = filter

        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient() as client:
            apiResponse = await client.post(
                f"https://api.notion.com/v1/data_sources/{data_source_id}/query",
                headers=headers,
                json=body,
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res
