from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Favorites(BaseModel):
    user_id: int
    listing_id: int
    created_at_dt: Optional[Any]=None


class ReadFavorites(BaseModel):
    user_id: int
    listing_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ListingImages(BaseModel):
    listing_id: int
    image_url: str
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadListingImages(BaseModel):
    listing_id: int
    image_url: str
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Listings(BaseModel):
    seller_id: int
    title: str
    make: str
    model: str
    year: int
    price: float
    mileage: Optional[Union[int, float]]=None
    fuel: Optional[str]=None
    transmission: Optional[str]=None
    body_style: Optional[str]=None
    condition: Optional[str]=None
    color: Optional[str]=None
    vin: Optional[str]=None
    description: Optional[str]=None
    location: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadListings(BaseModel):
    seller_id: int
    title: str
    make: str
    model: str
    year: int
    price: float
    mileage: Optional[Union[int, float]]=None
    fuel: Optional[str]=None
    transmission: Optional[str]=None
    body_style: Optional[str]=None
    condition: Optional[str]=None
    color: Optional[str]=None
    vin: Optional[str]=None
    description: Optional[str]=None
    location: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Messages(BaseModel):
    sender_id: int
    receiver_id: int
    listing_id: int
    content: str
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadMessages(BaseModel):
    sender_id: int
    receiver_id: int
    listing_id: int
    content: str
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    reviewer_id: int
    seller_id: int
    listing_id: Optional[Union[int, float]]=None
    rating: int
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    reviewer_id: int
    seller_id: int
    listing_id: Optional[Union[int, float]]=None
    rating: int
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    full_name: Optional[str]=None
    phone: Optional[str]=None
    avatar_url: Optional[str]=None
    role: Optional[str]=None
    location: Optional[str]=None
    bio: Optional[str]=None
    rating_avg: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    full_name: Optional[str]=None
    phone: Optional[str]=None
    avatar_url: Optional[str]=None
    role: Optional[str]=None
    location: Optional[str]=None
    bio: Optional[str]=None
    rating_avg: Optional[float]=None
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




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    reviewer_id: int = Field(...)
    seller_id: int = Field(...)
    listing_id: Optional[int]=None
    rating: int = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    reviewer_id: int = Field(...)
    seller_id: int = Field(...)
    listing_id: Optional[int]=None
    rating: int = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostListings(BaseModel):
    seller_id: int = Field(...)
    title: str = Field(..., max_length=255)
    make: str = Field(..., max_length=100)
    model: str = Field(..., max_length=100)
    year: int = Field(...)
    price: Any = Field(...)
    mileage: Optional[int]=None
    fuel: Optional[str]=None
    transmission: Optional[str]=None
    body_style: Optional[str]=None
    condition: Optional[str]=None
    color: Optional[str]=None
    vin: Optional[str]=None
    description: Optional[str]=None
    location: Optional[str]=None
    status: Optional[str]=None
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



class PutListingsId(BaseModel):
    id: str = Field(..., max_length=100)
    seller_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    make: str = Field(..., max_length=100)
    model: str = Field(..., max_length=100)
    year: Union[int, float] = Field(...)
    price: Any = Field(...)
    mileage: Optional[Union[int, float]]=None
    fuel: Optional[str]=None
    transmission: Optional[str]=None
    body_style: Optional[str]=None
    condition: Optional[str]=None
    color: Optional[str]=None
    vin: Optional[str]=None
    description: Optional[str]=None
    location: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostListingImages(BaseModel):
    listing_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=500)
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFavorites(BaseModel):
    user_id: Union[int, float] = Field(...)
    listing_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFavoritesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    listing_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutListingImagesId(BaseModel):
    id: str = Field(..., max_length=100)
    listing_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=500)
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMessages(BaseModel):
    sender_id: Union[int, float] = Field(...)
    receiver_id: Union[int, float] = Field(...)
    listing_id: Union[int, float] = Field(...)
    content: str = Field(..., max_length=100)
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    sender_id: Union[int, float] = Field(...)
    receiver_id: Union[int, float] = Field(...)
    listing_id: Union[int, float] = Field(...)
    content: str = Field(..., max_length=100)
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: Optional[str]=None
    phone: Optional[str]=None
    avatar_url: Optional[str]=None
    role: Optional[str]=None
    location: Optional[str]=None
    bio: Optional[str]=None
    rating_avg: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: Optional[str]=None
    phone: Optional[str]=None
    avatar_url: Optional[str]=None
    role: Optional[str]=None
    location: Optional[str]=None
    bio: Optional[str]=None
    rating_avg: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetListingsIdQueryParams(BaseModel):
    """Query parameter validation for get_listings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteListingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_listings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFavoritesIdQueryParams(BaseModel):
    """Query parameter validation for get_favorites_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetListingImagesIdQueryParams(BaseModel):
    """Query parameter validation for get_listing_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFavoritesIdQueryParams(BaseModel):
    """Query parameter validation for delete_favorites_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteListingImagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_listing_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
