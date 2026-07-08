#!/usr/bin/env python3
"""
ZARR Data Ingestion Tool for CDSE

This script creates a ZARR collection in the Copernicus Data Space Ecosystem (CDSE)
using Sentinel Hub API. It follows the same authentication and configuration patterns
as the BYOC data ingestion notebook.

Prerequisites:
- Sentinel Hub account with ZARR collection access
- Client ID and Client Secret for authentication
- S3 bucket containing your ZARR data
- config.json file with credentials
"""

import json
import logging
import requests
from src.auth import Configurator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_config():
    """Load credentials from config.json file."""
    try:
        with open("config.json", "r") as f:
            config = json.load(f)

        CLIENT_ID = config.get("sentinel_hub_client_id")
        CLIENT_SECRET = config.get("sentinel_hub_client_secret")
        S3_USERNAME = config.get("s3_username")
        S3_PASSWORD = config.get("s3_password")
        BUCKET_URL = config.get("bucket_url")

        return CLIENT_ID, CLIENT_SECRET, S3_USERNAME, S3_PASSWORD, BUCKET_URL

    except FileNotFoundError:
        logger.error("config.json file not found in the current directory.")
        raise
    except json.JSONDecodeError:
        logger.error("config.json is not a valid JSON file. Please check its format.")
        raise
    except Exception as e:
        logger.error(f"Error loading credentials: {str(e)}")
        raise


def create_zarr_collection(
    configurator, collection_name, bucket_name, s3_path, crs="EPSG:4326"
):
    """
    Create a ZARR collection in CDSE.

    Args:
        configurator: Configurator object with authentication details
        collection_name: Name for the new ZARR collection
        bucket_name: S3 bucket name containing the ZARR data
        s3_path: Path to the ZARR data within the bucket (e.g., "path-to-zarr.zarr/")
        crs: Coordinate Reference System (default: EPSG:4326)

    Returns:
        dict: The created collection information
    """
    # Get OAuth token
    token = configurator.get_oauth_token()

    # CDSE ZARR API endpoint
    zarr_api_url = "https://sh.dataspace.copernicus.eu/api/v1/zarr/collections"

    # Collection payload
    payload = {
        "name": collection_name,
        "s3Bucket": bucket_name,
        "path": s3_path,
        "crs": crs,
    }

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    logger.info(f"Creating ZARR collection: {collection_name}")
    logger.info(f"S3 Location: s3://{bucket_name}/{s3_path}")

    try:
        response = requests.post(zarr_api_url, json=payload, headers=headers)
        response.raise_for_status()

        collection = response.json()
        logger.info(
            f"Successfully created ZARR collection with ID: {collection.get('id')}"
        )
        logger.info(f"Collection details: {json.dumps(collection, indent=2)}")

        return collection

    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP Error: {e.response.status_code} - {e.response.text}")
        raise
    except Exception as e:
        logger.error(f"Failed to create ZARR collection: {str(e)}")
        raise


def main():
    """Main execution function."""
    # Load credentials
    CLIENT_ID, CLIENT_SECRET, S3_USERNAME, S3_PASSWORD, BUCKET_URL = load_config()

    # Create configuration
    logger.info("Initializing Sentinel Hub configuration...")
    configurator = Configurator(CLIENT_ID, CLIENT_SECRET)

    # Configure your ZARR collection parameters here
    COLLECTION_NAME = "CDS-ZARR"  # Replace with your collection name
    BUCKET_NAME = "beltran-internal-test"  # Replace with your bucket name
    S3_PATH = (
        "BYOC_training/CDS/GPCPDAY_combined.zarr/"  # Replace with path to ZARR data
    )
    CRS = (
        "https://www.opengis.net/def/crs/CRS_AUTH/1.3/84"  # Coordinate Reference System
    )

    # Create the ZARR collection
    try:
        collection = create_zarr_collection(
            configurator,
            collection_name=COLLECTION_NAME,
            bucket_name=BUCKET_NAME,
            s3_path=S3_PATH,
            crs=CRS,
        )

        logger.info("ZARR collection created successfully!")
        logger.info(f"Collection ID: {collection.get('id')}")

    except Exception as e:
        logger.error(f"Failed to create ZARR collection: {str(e)}")
        raise


if __name__ == "__main__":
    main()
