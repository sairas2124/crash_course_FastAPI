from typing import List, Optional, Union
from pydantic import BaseModel, Field, field_validator, model_validator


class ProductResponse(BaseModel):
    product_id: Union[int, str]
    name: str = Field(..., min_length=1, max_length=500)
    brand: str = Field(..., min_length=1, max_length=100)
    category: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., ge=0)
    actual_price: Optional[float] = Field(None, ge=0)
    rating: float = Field(..., ge=0.0, le=5.0)
    rating_count: int = Field(..., ge=0)
    description: str = Field(..., min_length=1, max_length=3000)
    image: Optional[str] = None
    link: Optional[str] = None
    text_score: Optional[float] = Field(None, ge=0.0)
    final_score: Optional[float] = Field(None, ge=0.0)

    @field_validator("name", "brand", "category", "description", mode="before")
    @classmethod
    def clean_text_fields(cls, value):
        if value is None:
            raise ValueError("This field cannot be null.")
        value = str(value).strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value

    @field_validator("price", "actual_price", mode="before")
    @classmethod
    def clean_price_fields(cls, value):
        if value is None or value == "":
            return None
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError("Price must be a valid number.")
        if value < 0:
            raise ValueError("Price cannot be negative.")
        return round(value, 2)

    @field_validator("rating", mode="before")
    @classmethod
    def clean_rating(cls, value):
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError("Rating must be a valid number.")
        if value < 0 or value > 5:
            raise ValueError("Rating must be between 0 and 5.")
        return round(value, 2)

    @field_validator("rating_count", mode="before")
    @classmethod
    def clean_rating_count(cls, value):
        try:
            value = int(float(value))
        except (TypeError, ValueError):
            raise ValueError("Rating count must be an integer.")
        if value < 0:
            raise ValueError("Rating count cannot be negative.")
        return value

    @model_validator(mode="after")
    def validate_price_relation(self):
        if self.actual_price is not None and self.actual_price < self.price:
            raise ValueError("actual_price cannot be less than price.")
        return self


class SearchRequest(BaseModel):
    query: Optional[str] = Field("", max_length=300)
    category: Optional[str] = Field("all", max_length=100)
    min_price: Optional[float] = Field(None, ge=0)
    max_price: Optional[float] = Field(None, ge=0)
    min_rating: float = Field(0.0, ge=0.0, le=5.0)
    top_k: int = Field(10, ge=1, le=50)

    @field_validator("query", "category", mode="before")
    @classmethod
    def clean_optional_text(cls, value):
        if value is None:
            return ""
        return str(value).strip()

    @field_validator("min_price", "max_price", mode="before")
    @classmethod
    def clean_budget_fields(cls, value):
        if value is None or value == "":
            return None
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError("Price filter must be a valid number.")
        if value < 0:
            raise ValueError("Price filter cannot be negative.")
        return round(value, 2)

    @model_validator(mode="after")
    def validate_price_range(self):
        if self.min_price is not None and self.max_price is not None:
            if self.min_price > self.max_price:
                raise ValueError("min_price cannot be greater than max_price.")
        return self


class RecommendedProduct(BaseModel):
    product_id: Union[int, str]
    name: str = Field(..., min_length=1, max_length=500)
    brand: str = Field(..., min_length=1, max_length=100)
    category: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., ge=0)
    actual_price: Optional[float] = Field(None, ge=0)
    rating: float = Field(..., ge=0.0, le=5.0)
    rating_count: int = Field(..., ge=0)
    description: Optional[str] = Field("", max_length=3000)
    image: Optional[str] = None
    link: Optional[str] = None
    text_score: Optional[float] = Field(None, ge=0.0)
    final_score: float = Field(..., ge=0.0)

    @field_validator("name", "brand", "category", mode="before")
    @classmethod
    def clean_text_fields(cls, value):
        if value is None:
            raise ValueError("This field cannot be null.")
        value = str(value).strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value

    @model_validator(mode="after")
    def validate_prices(self):
        if self.actual_price is not None and self.actual_price < self.price:
            raise ValueError("actual_price cannot be less than price.")
        return self


class SearchResponse(BaseModel):
    count: int = Field(..., ge=0)
    results: List[RecommendedProduct]

    @model_validator(mode="after")
    def validate_count(self):
        if self.count != len(self.results):
            raise ValueError("count must match the number of results.")
        return self


class CategoryResponse(BaseModel):
    categories: List[str]


class MessageResponse(BaseModel):
    message: str = Field(..., min_length=1, max_length=300)