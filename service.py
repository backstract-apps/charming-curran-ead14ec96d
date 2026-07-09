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


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.Reviews)

    reviews_all = query.all()
    reviews_all = (
        [new_data.to_dict() for new_data in reviews_all] if reviews_all else reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_all": reviews_all},
    }
    return res


async def get_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    reviews_one = query.first()

    reviews_one = (
        (
            reviews_one.to_dict()
            if hasattr(reviews_one, "to_dict")
            else vars(reviews_one)
        )
        if reviews_one
        else reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_one": reviews_one},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """D03edcW9mt9Gd2Sxw6eLZl8zKTO7v4fv_Jvh54p2z0Y="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_listings(
    request: Request,
    db: Session,
):

    query = db.query(models.Listings)

    listings_all = query.all()
    listings_all = (
        [new_data.to_dict() for new_data in listings_all]
        if listings_all
        else listings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listings_all": listings_all},
    }
    return res


async def get_listings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Listings)
    query = query.filter(and_(models.Listings.id == id))

    listings_one = query.first()

    listings_one = (
        (
            listings_one.to_dict()
            if hasattr(listings_one, "to_dict")
            else vars(listings_one)
        )
        if listings_one
        else listings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listings_one": listings_one},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    reviewer_id: Union[int, float] = raw_data.reviewer_id
    seller_id: Union[int, float] = raw_data.seller_id
    listing_id: Union[int, float] = raw_data.listing_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rating": rating,
        "comment": comment,
        "seller_id": seller_id,
        "listing_id": listing_id,
        "reviewer_id": reviewer_id,
        "created_at_dt": created_at_dt,
    }
    new_reviews = models.Reviews(**record_to_be_added)
    db.add(new_reviews)
    db.commit()
    db.refresh(new_reviews)
    reviews_inserted_record = new_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_inserted_record": reviews_inserted_record},
    }
    return res


async def put_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsId,
):
    id: str = raw_data.id
    reviewer_id: Union[int, float] = raw_data.reviewer_id
    seller_id: Union[int, float] = raw_data.seller_id
    listing_id: Union[int, float] = raw_data.listing_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "comment": comment,
            "seller_id": seller_id,
            "listing_id": listing_id,
            "reviewer_id": reviewer_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(reviews_edited_record, key, value)

        db.commit()

        db.refresh(reviews_edited_record)

        reviews_edited_record = (
            reviews_edited_record.to_dict()
            if hasattr(reviews_edited_record, "to_dict")
            else vars(reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_edited_record": reviews_edited_record},
    }
    return res


async def delete_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reviews_deleted = record_to_delete.to_dict()
    else:
        reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_deleted": reviews_deleted},
    }
    return res


async def post_listings(
    request: Request,
    db: Session,
    raw_data: schemas.PostListings,
):
    seller_id: Union[int, float] = raw_data.seller_id
    title: str = raw_data.title
    make: str = raw_data.make
    model: str = raw_data.model
    year: Union[int, float] = raw_data.year
    price: float = raw_data.price
    mileage: Union[int, float] = raw_data.mileage
    fuel: str = raw_data.fuel
    transmission: str = raw_data.transmission
    body_style: str = raw_data.body_style
    condition: str = raw_data.condition
    color: str = raw_data.color
    vin: str = raw_data.vin
    description: str = raw_data.description
    location: str = raw_data.location
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "vin": vin,
        "fuel": fuel,
        "make": make,
        "year": year,
        "color": color,
        "model": model,
        "price": price,
        "title": title,
        "status": status,
        "mileage": mileage,
        "location": location,
        "condition": condition,
        "seller_id": seller_id,
        "body_style": body_style,
        "description": description,
        "transmission": transmission,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_listings = models.Listings(**record_to_be_added)
    db.add(new_listings)
    db.commit()
    db.refresh(new_listings)
    listings_inserted_record = new_listings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listings_inserted_record": listings_inserted_record},
    }
    return res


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


async def put_listings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutListingsId,
):
    id: str = raw_data.id
    seller_id: Union[int, float] = raw_data.seller_id
    title: str = raw_data.title
    make: str = raw_data.make
    model: str = raw_data.model
    year: Union[int, float] = raw_data.year
    price: float = raw_data.price
    mileage: Union[int, float] = raw_data.mileage
    fuel: str = raw_data.fuel
    transmission: str = raw_data.transmission
    body_style: str = raw_data.body_style
    condition: str = raw_data.condition
    color: str = raw_data.color
    vin: str = raw_data.vin
    description: str = raw_data.description
    location: str = raw_data.location
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Listings)
    query = query.filter(and_(models.Listings.id == id))
    listings_edited_record = query.first()

    if listings_edited_record:
        for key, value in {
            "id": id,
            "vin": vin,
            "fuel": fuel,
            "make": make,
            "year": year,
            "color": color,
            "model": model,
            "price": price,
            "title": title,
            "status": status,
            "mileage": mileage,
            "location": location,
            "condition": condition,
            "seller_id": seller_id,
            "body_style": body_style,
            "description": description,
            "transmission": transmission,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(listings_edited_record, key, value)

        db.commit()

        db.refresh(listings_edited_record)

        listings_edited_record = (
            listings_edited_record.to_dict()
            if hasattr(listings_edited_record, "to_dict")
            else vars(listings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listings_edited_record": listings_edited_record},
    }
    return res


async def delete_listings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Listings)
    query = query.filter(and_(models.Listings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        listings_deleted = record_to_delete.to_dict()
    else:
        listings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listings_deleted": listings_deleted},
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


async def get_favorites(
    request: Request,
    db: Session,
):

    query = db.query(models.Favorites)

    favorites_all = query.all()
    favorites_all = (
        [new_data.to_dict() for new_data in favorites_all]
        if favorites_all
        else favorites_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_all": favorites_all},
    }
    return res


async def get_favorites_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Favorites)
    query = query.filter(and_(models.Favorites.id == id))

    favorites_one = query.first()

    favorites_one = (
        (
            favorites_one.to_dict()
            if hasattr(favorites_one, "to_dict")
            else vars(favorites_one)
        )
        if favorites_one
        else favorites_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_one": favorites_one},
    }
    return res


async def get_listing_images(
    request: Request,
    db: Session,
):

    query = db.query(models.ListingImages)

    listing_images_all = query.all()
    listing_images_all = (
        [new_data.to_dict() for new_data in listing_images_all]
        if listing_images_all
        else listing_images_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listing_images_all": listing_images_all},
    }
    return res


async def get_listing_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ListingImages)
    query = query.filter(and_(models.ListingImages.id == id))

    listing_images_one = query.first()

    listing_images_one = (
        (
            listing_images_one.to_dict()
            if hasattr(listing_images_one, "to_dict")
            else vars(listing_images_one)
        )
        if listing_images_one
        else listing_images_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listing_images_one": listing_images_one},
    }
    return res


async def post_listing_images(
    request: Request,
    db: Session,
    raw_data: schemas.PostListingImages,
):
    listing_id: Union[int, float] = raw_data.listing_id
    image_url: str = raw_data.image_url
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "image_url": image_url,
        "listing_id": listing_id,
        "sort_order": sort_order,
        "created_at_dt": created_at_dt,
    }
    new_listing_images = models.ListingImages(**record_to_be_added)
    db.add(new_listing_images)
    db.commit()
    db.refresh(new_listing_images)
    listing_images_inserted_record = new_listing_images.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listing_images_inserted_record": listing_images_inserted_record},
    }
    return res


async def post_favorites(
    request: Request,
    db: Session,
    raw_data: schemas.PostFavorites,
):
    user_id: Union[int, float] = raw_data.user_id
    listing_id: Union[int, float] = raw_data.listing_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "listing_id": listing_id,
        "created_at_dt": created_at_dt,
    }
    new_favorites = models.Favorites(**record_to_be_added)
    db.add(new_favorites)
    db.commit()
    db.refresh(new_favorites)
    favorites_inserted_record = new_favorites.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_inserted_record": favorites_inserted_record},
    }
    return res


async def put_favorites_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFavoritesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    listing_id: Union[int, float] = raw_data.listing_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Favorites)
    query = query.filter(and_(models.Favorites.id == id))
    favorites_edited_record = query.first()

    if favorites_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "listing_id": listing_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(favorites_edited_record, key, value)

        db.commit()

        db.refresh(favorites_edited_record)

        favorites_edited_record = (
            favorites_edited_record.to_dict()
            if hasattr(favorites_edited_record, "to_dict")
            else vars(favorites_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_edited_record": favorites_edited_record},
    }
    return res


async def delete_favorites_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Favorites)
    query = query.filter(and_(models.Favorites.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        favorites_deleted = record_to_delete.to_dict()
    else:
        favorites_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_deleted": favorites_deleted},
    }
    return res


async def put_listing_images_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutListingImagesId,
):
    id: str = raw_data.id
    listing_id: Union[int, float] = raw_data.listing_id
    image_url: str = raw_data.image_url
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ListingImages)
    query = query.filter(and_(models.ListingImages.id == id))
    listing_images_edited_record = query.first()

    if listing_images_edited_record:
        for key, value in {
            "id": id,
            "image_url": image_url,
            "listing_id": listing_id,
            "sort_order": sort_order,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(listing_images_edited_record, key, value)

        db.commit()

        db.refresh(listing_images_edited_record)

        listing_images_edited_record = (
            listing_images_edited_record.to_dict()
            if hasattr(listing_images_edited_record, "to_dict")
            else vars(listing_images_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listing_images_edited_record": listing_images_edited_record},
    }
    return res


async def delete_listing_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ListingImages)
    query = query.filter(and_(models.ListingImages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        listing_images_deleted = record_to_delete.to_dict()
    else:
        listing_images_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listing_images_deleted": listing_images_deleted},
    }
    return res


async def get_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.Messages)

    messages_all = query.all()
    messages_all = (
        [new_data.to_dict() for new_data in messages_all]
        if messages_all
        else messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_all": messages_all},
    }
    return res


async def get_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    messages_one = query.first()

    messages_one = (
        (
            messages_one.to_dict()
            if hasattr(messages_one, "to_dict")
            else vars(messages_one)
        )
        if messages_one
        else messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_one": messages_one},
    }
    return res


async def post_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostMessages,
):
    sender_id: Union[int, float] = raw_data.sender_id
    receiver_id: Union[int, float] = raw_data.receiver_id
    listing_id: Union[int, float] = raw_data.listing_id
    content: str = raw_data.content
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "content": content,
        "is_read": is_read,
        "sender_id": sender_id,
        "listing_id": listing_id,
        "receiver_id": receiver_id,
        "created_at_dt": created_at_dt,
    }
    new_messages = models.Messages(**record_to_be_added)
    db.add(new_messages)
    db.commit()
    db.refresh(new_messages)
    messages_inserted_record = new_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_inserted_record": messages_inserted_record},
    }
    return res


async def put_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMessagesId,
):
    id: str = raw_data.id
    sender_id: Union[int, float] = raw_data.sender_id
    receiver_id: Union[int, float] = raw_data.receiver_id
    listing_id: Union[int, float] = raw_data.listing_id
    content: str = raw_data.content
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))
    messages_edited_record = query.first()

    if messages_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "is_read": is_read,
            "sender_id": sender_id,
            "listing_id": listing_id,
            "receiver_id": receiver_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(messages_edited_record, key, value)

        db.commit()

        db.refresh(messages_edited_record)

        messages_edited_record = (
            messages_edited_record.to_dict()
            if hasattr(messages_edited_record, "to_dict")
            else vars(messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_edited_record": messages_edited_record},
    }
    return res


async def delete_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        messages_deleted = record_to_delete.to_dict()
    else:
        messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_deleted": messages_deleted},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    avatar_url: str = raw_data.avatar_url
    role: str = raw_data.role
    location: str = raw_data.location
    bio: str = raw_data.bio
    rating_avg: float = raw_data.rating_avg
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "role": role,
        "phone": phone,
        "user_id": user_id,
        "location": location,
        "full_name": full_name,
        "avatar_url": avatar_url,
        "rating_avg": rating_avg,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    avatar_url: str = raw_data.avatar_url
    role: str = raw_data.role
    location: str = raw_data.location
    bio: str = raw_data.bio
    rating_avg: float = raw_data.rating_avg
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "role": role,
            "phone": phone,
            "user_id": user_id,
            "location": location,
            "full_name": full_name,
            "avatar_url": avatar_url,
            "rating_avg": rating_avg,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW0uc3JpdmFzdGF2YSswODk4NzhAbm92b3N0YWNrLmNvbSIsICJ1c2VyX2lkIjogIjhlYjM1YTM0ZjExYjRlMjhhN2RhZjBkMDA0ZjU2M2YzIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIjhlYjM1YTM0ZjExYjRlMjhhN2RhZjBkMDA0ZjU2M2YzIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg0MTk0NzE4LCAiZXhwaXJ5X3RpbWUiOiAxNzg0MTk0NzE4fTHkdCOBejBTyBKXXuObz5MMvmwPar5NaXrh6W1pJ_AXKfVGFRE1q6kP72tRJtg1ubU9ksiq5yYxuHDPc-LC0gA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_1968b1cf5c6d4dd580879bf9cbf78831",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """D03edcW9mt9Gd2Sxw6eLZl8zKTO7v4fv_Jvh54p2z0Y="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """D03edcW9mt9Gd2Sxw6eLZl8zKTO7v4fv_Jvh54p2z0Y=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
