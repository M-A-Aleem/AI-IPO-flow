"""Main entry point for IPO Monitor automation."""

import argparse
import logging
import sys
from datetime import datetime, timezone

from .config import Config
from .ipo_fetcher import IPOFetcher
from .email_sender import EmailSender

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def run_ipo_monitor(dry_run: bool = False) -> bool:
    """
    Main IPO monitoring workflow.
    
    Args:
        dry_run: If True, don't send emails, just log what would be sent
        
    Returns:
        True if successful, False otherwise
    """
    logger.info("=" * 60)
    logger.info("IPO Monitor - Starting daily check")
    logger.info(f"Current UTC time: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Threshold: ${Config.IPO_THRESHOLD:,.0f}")
    logger.info("=" * 60)
    
    # Validate configuration
    errors = Config.validate()
    if errors:
        logger.error("Configuration errors detected:")
        for error in errors:
            logger.error(f"  - {error}")
        return False
    
    try:
        # Step 1: Fetch today's IPOs
        fetcher = IPOFetcher()
        large_ipos = fetcher.get_todays_large_ipos()
        
        # Step 2: Report findings
        if not large_ipos:
            logger.info("No IPOs with offer amount > $200M found for today.")
            logger.info("No email will be sent.")
            return True
        
        logger.info(f"Found {len(large_ipos)} qualifying IPO(s):")
        for ipo, amount in large_ipos:
            logger.info(f"  - {ipo.get('symbol')}: {ipo.get('name')} - ${amount:,.0f}")
        
        # Step 3: Send email alert
        if dry_run:
            logger.info("[DRY RUN] Would send email with the above IPOs")
            return True
        
        sender = EmailSender()
        success = sender.send_ipo_alert(large_ipos)
        
        if success:
            logger.info("✅ IPO alert email sent successfully!")
        else:
            logger.error("❌ Failed to send IPO alert email")
            
        return success
        
    except Exception as e:
        logger.exception(f"Error during IPO monitoring: {e}")
        return False


def test_with_mock_data() -> bool:
    """Run a test with mock IPO data to verify the full pipeline."""
    logger.info("Running test with mock data...")
    
    # Validate configuration first
    errors = Config.validate()
    if errors:
        logger.error("Configuration errors detected:")
        for error in errors:
            logger.error(f"  - {error}")
        return False
    
    # Mock IPO data
    mock_ipos = [
        (
            {
                'symbol': 'TEST',
                'name': 'Test Corporation Inc.',
                'date': datetime.now(timezone.utc).strftime('%Y-%m-%d'),
                'exchange': 'NASDAQ',
                'numberOfShares': 15000000,
                'priceRangeLow': 18.00,
                'priceRangeHigh': 21.00,
            },
            270000000.0  # $270M offer amount
        ),
        (
            {
                'symbol': 'DEMO',
                'name': 'Demo Tech Holdings',
                'date': datetime.now(timezone.utc).strftime('%Y-%m-%d'),
                'exchange': 'NYSE',
                'numberOfShares': 12000000,
                'priceRangeLow': 22.00,
                'priceRangeHigh': 25.00,
            },
            264000000.0  # $264M offer amount
        )
    ]
    
    logger.info(f"Mock data: {len(mock_ipos)} test IPO(s)")
    for ipo, amount in mock_ipos:
        logger.info(f"  - {ipo['symbol']}: ${amount:,.0f}")
    
    sender = EmailSender()
    success = sender.send_ipo_alert(mock_ipos)
    
    if success:
        logger.info("✅ Test completed successfully! Check your email.")
    else:
        logger.error("❌ Test failed - could not send email")
        
    return success


def main():
    """Main entry point with CLI argument parsing."""
    parser = argparse.ArgumentParser(
        description='IPO Monitor - Daily IPO monitoring automation'
    )
    parser.add_argument(
        '--test',
        action='store_true',
        help='Run with mock data to test the full pipeline'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Fetch IPOs but do not send email'
    )
    parser.add_argument(
        '--test-email',
        action='store_true',
        help='Send a test email to verify email configuration'
    )
    
    args = parser.parse_args()
    
    if args.test_email:
        # Just test email configuration
        errors = Config.validate()
        if errors:
            print("Configuration errors:")
            for error in errors:
                print(f"  ❌ {error}")
            sys.exit(1)
            
        sender = EmailSender()
        if sender.send_test_email():
            print("✅ Test email sent successfully!")
            sys.exit(0)
        else:
            print("❌ Failed to send test email")
            sys.exit(1)
    
    if args.test:
        # Test with mock data
        success = test_with_mock_data()
    else:
        # Production run
        success = run_ipo_monitor(dry_run=args.dry_run)
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
