from pydantic import BaseModel, AnyUrl
from typing import List
from pymongo import MongoClient
import os
import re


PYPROJECT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pyproject.toml')


def get_version(path=PYPROJECT_PATH):
    '''
    Returns the project version declared in pyproject.toml (the single source of truth).
    '''
    try:
        import tomllib  # Python >= 3.11
        with open(path, 'rb') as f:
            return tomllib.load(f)['project']['version']
    except ImportError:
        # Older Pythons: read the `version` key of the [project] table
        section = None
        with open(path, encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line.startswith('['):
                    section = line
                elif section == '[project]':
                    match = re.match(r'version\s*=\s*["\']([^"\']+)["\']', line)
                    if match:
                        return match.group(1)
        raise ValueError(f'No [project] version found in {path}')


def connect_db():
    '''
    This function connects to the database and returns the collection
    '''
    # Connect to the database
        # variables come from .env file
    mongoHost = os.getenv('MONGO_HOST', default='localhost')
    mongoPort = os.getenv('MONGO_PORT', default='27017')
    mongoUser = os.getenv('MONGO_USER')
    mongoPass = os.getenv('MONGO_PWD')
    mongoAuthSrc = os.getenv('MONGO_AUTH_SRC')
    mongoDb = os.getenv('MONGO_DB')
    mongoCollection = os.getenv('MONGO_COLLECTION',)

    # Connect to MongoDB
    mongoClient = MongoClient(
        host=mongoHost,
        port=int(mongoPort),
        username=mongoUser,
        password=mongoPass,
        authSource=mongoAuthSrc,
    )
    db = mongoClient[mongoDb]
    collection = db[mongoCollection]

    print(f"Connected to MongoDB at {mongoHost}:{mongoPort} as {mongoUser} on database {mongoDb} and collection {mongoCollection}")
    return collection

class License(BaseModel):
    # from SPDX model https://spdx.org/licenses/:
    reference: AnyUrl
    licenseId: str
    name: str
    isOsiApproved: bool
    isDeprecatedLicenseId: bool
    seeAlso: List[AnyUrl]
    # custom fields:
    synonyms: List[str] = []
