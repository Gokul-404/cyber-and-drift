"""
Supabase client for real-time database operations
"""
from typing import Optional, Dict, Any, List
import httpx
import asyncio

from app.core.config import settings


class SupabaseClient:
    """Async Supabase client for database operations"""
    
    def __init__(self):
        self.url = settings.SUPABASE_URL
        self.key = settings.SUPABASE_KEY
        self.service_key = settings.SUPABASE_SERVICE_KEY
        self.headers = {
            "apikey": self.key,
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json"
        }
        self.client = httpx.AsyncClient(headers=self.headers, timeout=30.0)
    
    async def test_connection(self) -> bool:
        """Test Supabase connection"""
        try:
            if not self.url or not self.key:
                print("⚠️  Supabase credentials not configured")
                return False
            
            response = await self.client.get(f"{self.url}/rest/v1/")
            if response.status_code in [200, 404]:  # 404 is OK for base endpoint
                print("✅ Supabase connection successful")
                return True
            else:
                print(f"❌ Supabase connection failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Supabase connection error: {str(e)}")
            return False
    
    async def check_health(self) -> str:
        """Check Supabase health"""
        try:
            if not self.url:
                return "not_configured"
            response = await self.client.get(f"{self.url}/rest/v1/")
            return "healthy" if response.status_code in [200, 404] else "unhealthy"
        except:
            return "unreachable"
    
    async def insert(self, table: str, data: Dict[str, Any]) -> Optional[Dict]:
        """Insert data into table"""
        try:
            response = await self.client.post(
                f"{self.url}/rest/v1/{table}",
                json=data
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error inserting into {table}: {str(e)}")
            return None
    
    async def select(
        self, 
        table: str, 
        filters: Optional[Dict[str, Any]] = None,
        limit: Optional[int] = None,
        order_by: Optional[str] = None
    ) -> List[Dict]:
        """Select data from table"""
        try:
            params = {}
            if limit:
                params["limit"] = limit
            if order_by:
                params["order"] = order_by
            
            # Build filter string
            if filters:
                for key, value in filters.items():
                    params[key] = f"eq.{value}"
            
            response = await self.client.get(
                f"{self.url}/rest/v1/{table}",
                params=params
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error selecting from {table}: {str(e)}")
            return []
    
    async def update(
        self, 
        table: str, 
        filters: Dict[str, Any],
        data: Dict[str, Any]
    ) -> Optional[Dict]:
        """Update data in table"""
        try:
            params = {key: f"eq.{value}" for key, value in filters.items()}
            response = await self.client.patch(
                f"{self.url}/rest/v1/{table}",
                json=data,
                params=params
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error updating {table}: {str(e)}")
            return None
    
    async def delete(self, table: str, filters: Dict[str, Any]) -> bool:
        """Delete data from table"""
        try:
            params = {key: f"eq.{value}" for key, value in filters.items()}
            response = await self.client.delete(
                f"{self.url}/rest/v1/{table}",
                params=params
            )
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Error deleting from {table}: {str(e)}")
            return False
    
    async def close(self):
        """Close the client"""
        await self.client.aclose()


# Global instance
supabase_client = SupabaseClient()
