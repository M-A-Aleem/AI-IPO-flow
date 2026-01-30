"""IPO Fetcher module - Fetches and filters IPO data from Finnhub API."""

import logging
from datetime import datetime, timezone
from typing import TypedDict

import requests

from .config import Config

logger = logging.getLogger(__name__)


class IPOData(TypedDict):
    """Type definition for IPO data from Finnhub."""
    symbol: str
    date: str
    exchange: str
    name: str
    numberOfShares: int
    priceRangeLow: float
    priceRangeHigh: float
    totalSharesValue: float


class IPOFetcher:
    """Fetches IPO calendar data from Finnhub API."""
    
    def __init__(self):
        self.api_key = Config.FINNHUB_API_KEY
        self.base_url = Config.FINNHUB_BASE_URL
        
    def fetch_ipo_calendar(self, from_date: str, to_date: str) -> list[IPOData]:
        """
        Fetch IPO calendar from Finnhub API.
        
        Args:
            from_date: Start date in YYYY-MM-DD format
            to_date: End date in YYYY-MM-DD format
            
        Returns:
            List of IPO data dictionaries
        """
        url = f"{self.base_url}/calendar/ipo"
        params = {
            'from': from_date,
            'to': to_date,
            'token': self.api_key
        }
        
        try:
            logger.info(f"Fetching IPO calendar from {from_date} to {to_date}")
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            ipos = data.get('ipoCalendar', [])
            logger.info(f"Found {len(ipos)} IPOs in the calendar")
            return ipos
            
        except requests.RequestException as e:
            logger.error(f"Error fetching IPO calendar: {e}")
            raise
    
    def fetch_todays_ipos(self) -> list[IPOData]:
        """
        Fetch IPOs scheduled for today only.
        
        Returns:
            List of IPO data for today
        """
        today = datetime.now(timezone.utc).strftime('%Y-%m-%d')
        return self.fetch_ipo_calendar(today, today)
    
    @staticmethod
    def calculate_offer_amount(ipo: IPOData) -> float:
        """
        Calculate the offer amount (IPO value) using conservative estimate.
        
        Uses priceRangeLow × numberOfShares for conservative calculation.
        Falls back to totalSharesValue if available and other fields missing.
        
        Args:
            ipo: IPO data dictionary
            
        Returns:
            Calculated offer amount in USD
        """
        num_shares = ipo.get('numberOfShares', 0) or 0
        price_low = ipo.get('priceRangeLow', 0) or 0
        
        # Calculate using shares × price
        if num_shares > 0 and price_low > 0:
            return num_shares * price_low
        
        # Fallback to totalSharesValue if provided
        total_value = ipo.get('totalSharesValue', 0) or 0
        return total_value
    
    def filter_large_ipos(
        self, 
        ipos: list[IPOData], 
        threshold: float = None
    ) -> list[tuple[IPOData, float]]:
        """
        Filter IPOs with offer amount above threshold.
        
        Args:
            ipos: List of IPO data
            threshold: Minimum offer amount in USD (defaults to config threshold)
            
        Returns:
            List of tuples (ipo_data, offer_amount) for qualifying IPOs
        """
        if threshold is None:
            threshold = Config.IPO_THRESHOLD
            
        qualifying_ipos = []
        
        for ipo in ipos:
            offer_amount = self.calculate_offer_amount(ipo)
            
            if offer_amount >= threshold:
                logger.info(
                    f"Found qualifying IPO: {ipo.get('symbol', 'N/A')} - "
                    f"${offer_amount:,.0f}"
                )
                qualifying_ipos.append((ipo, offer_amount))
            else:
                logger.debug(
                    f"IPO below threshold: {ipo.get('symbol', 'N/A')} - "
                    f"${offer_amount:,.0f}"
                )
                
        return qualifying_ipos
    
    def get_todays_large_ipos(self) -> list[tuple[IPOData, float]]:
        """
        Main method: Get today's IPOs with offer amount above threshold.
        
        Returns:
            List of tuples (ipo_data, offer_amount) for qualifying IPOs
        """
        todays_ipos = self.fetch_todays_ipos()
        return self.filter_large_ipos(todays_ipos)


if __name__ == '__main__':
    # Quick test
    logging.basicConfig(level=logging.INFO)
    fetcher = IPOFetcher()
    
    print("Testing IPO Fetcher...")
    print(f"Today's date: {datetime.now(timezone.utc).strftime('%Y-%m-%d')}")
    
    try:
        large_ipos = fetcher.get_todays_large_ipos()
        if large_ipos:
            print(f"\nFound {len(large_ipos)} qualifying IPO(s):")
            for ipo, amount in large_ipos:
                print(f"  - {ipo.get('symbol')}: ${amount:,.0f}")
        else:
            print("\nNo qualifying IPOs found for today.")
    except Exception as e:
        print(f"Error: {e}")
