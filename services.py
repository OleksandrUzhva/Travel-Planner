import httpx
from typing import Optional, Dict, Any
import json
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


EXTERNAL_API_CACHE: Dict[str, Dict[str, Any]] = {}
CACHE_TTL_SECONDS = 3600  # 1 hour


class ExternalAPIService:
    """Service for interacting with Art Institute of Chicago API"""
    
    BASE_URL = "https://api.artic.edu/api/v1"
    TIMEOUT = 10.0

    @staticmethod
    def _get_cache_key(external_id: str) -> str:
        """Generate cache key for external ID"""
        return f"artwork_{external_id}"

    @staticmethod
    def _is_cache_valid(cached_item: Dict[str, Any]) -> bool:
        """Check if cache item is still valid"""
        if not cached_item:
            return False
        
        cached_at = datetime.fromisoformat(cached_item.get("cached_at", "1970-01-01"))
        expiry_time = cached_at + timedelta(seconds=CACHE_TTL_SECONDS)
        return datetime.utcnow() < expiry_time

    @classmethod
    def validate_artwork_exists(cls, external_id: str) -> tuple[bool, Optional[Dict[str, Any]]]:
        """
        Validate that artwork exists in Art Institute API
        """
        cache_key = cls._get_cache_key(external_id)
        if cache_key in EXTERNAL_API_CACHE:
            cached_data = EXTERNAL_API_CACHE[cache_key]
            if cls._is_cache_valid(cached_data):
                logger.info(f"Cache hit for external_id: {external_id}")
                return True, cached_data.get("data")
            else:
                del EXTERNAL_API_CACHE[cache_key]

        try:
            with httpx.Client(timeout=cls.TIMEOUT) as client:
                url = f"{cls.BASE_URL}/artworks/{external_id}"
                response = client.get(url)
                
                if response.status_code == 200:
                    data = response.json()
                    artwork_data = data.get("data", {})
                    
                    EXTERNAL_API_CACHE[cache_key] = {
                        "data": artwork_data,
                        "cached_at": datetime.utcnow().isoformat(),
                        "status": "success"
                    }
                    
                    logger.info(f"Artwork {external_id} found and cached")
                    return True, artwork_data
                
                elif response.status_code == 404:
                    EXTERNAL_API_CACHE[cache_key] = {
                        "data": None,
                        "cached_at": datetime.utcnow().isoformat(),
                        "status": "not_found"
                    }
                    logger.warning(f"Artwork {external_id} not found in external API")
                    return False, None
                else:
                    logger.error(f"External API error: {response.status_code}")
                    return False, None
        
        except httpx.RequestError as e:
            logger.error(f"Error connecting to external API: {str(e)}")
            return False, None
        except Exception as e:
            logger.error(f"Unexpected error in external API call: {str(e)}")
            return False, None

    @staticmethod
    def extract_artwork_info(artwork_data: Dict[str, Any]) -> Dict[str, Optional[str]]:
        """
        Extract relevant information from artwork data
        Returns dict with title and image_url
        """
        title = artwork_data.get("title", "")
        
        image_url = None
        
        if artwork_data.get("image_id"):
            image_url = f"https://www.artic.edu/iiif/2/{artwork_data['image_id']}/full/200,/0/default.jpg"
        
        return {
            "title": title if title else None,
            "image_url": image_url
        }

    @staticmethod
    def clear_cache():
        """Clear all cached data (useful for testing)"""
        EXTERNAL_API_CACHE.clear()
        logger.info("External API cache cleared")
