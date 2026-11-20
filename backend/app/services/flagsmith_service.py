import logging
import requests
from flagsmith import Flagsmith
from app.config import Config

logger = logging.getLogger(__name__)

class FlagsmithService:
    def __init__(self):
        self.api_url = Config.FLAGSMITH_API_URL
        self.environment_key = Config.FLAGSMITH_ENVIRONMENT_KEY
        self._client = None
        self._init_client()

    def _init_client(self):
        try:
            self._client = Flagsmith(
                environment_key=self.environment_key,
                api_url=self.api_url,
                request_timeout_seconds=5
            )
            logger.info(f"Flagsmith client initialized with key {self.environment_key[:6]}... at {self.api_url}")
        except Exception as e:
            logger.error(f"Failed to initialize Flagsmith client: {e}")
            self._client = None

    def get_variant_for_user(self, user_id: int) -> str:
        """
        Determines the assigned onboarding variant for a user via Flagsmith identity hashing.
        Returns: 'quick_start' (Variant A) or 'guided_start' (Variant B)
        """
        identifier = f"user_{user_id}"
        if self._client:
            try:
                identity_flags = self._client.get_identity_flags(identifier=identifier)
                variant_val = identity_flags.get_feature_value("onboarding_flow_experiment")
                if variant_val in ["quick_start", "guided_start"]:
                    return variant_val
                # If variant value returned is not one of our expected values or is None
                if variant_val:
                    return str(variant_val)
            except Exception as e:
                logger.warning(f"Error querying Flagsmith for user {user_id}: {e}. Falling back to deterministic assignment.")

        # Deterministic fallback in case Flagsmith is temporarily unreachable:
        # Ensures consistent 50/50 allocation without breaking user onboarding
        return "guided_start" if (user_id % 2 == 0) else "quick_start"

    def check_connection(self) -> dict:
        """
        Checks health of the Flagsmith server and returns status information.
        """
        try:
            resp = requests.get(f"{self.api_url.rstrip('/')}/flags/", headers={"X-Environment-Key": self.environment_key}, timeout=3)
            if resp.status_code == 200:
                flags_data = resp.json()
                return {
                    "connected": True,
                    "status": "healthy",
                    "api_url": self.api_url,
                    "environment_key_preview": f"{self.environment_key[:6]}...{self.environment_key[-4:]}",
                    "flags_count": len(flags_data),
                    "active_experiment": "onboarding_flow_experiment"
                }
            return {
                "connected": False,
                "status": f"HTTP {resp.status_code}",
                "api_url": self.api_url
            }
        except Exception as e:
            return {
                "connected": False,
                "status": "unreachable",
                "error": str(e),
                "api_url": self.api_url
            }

flagsmith_service = FlagsmithService()
