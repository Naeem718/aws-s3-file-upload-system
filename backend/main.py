# AWS S3 is Amazon's cloud object storage service that lets us save files in named "buckets" and access them later by URL.
# boto3 is the official Python SDK for AWS — it gives us functions to talk to S3 and other AWS services from Python.

import os  # Standard library module used here to read environment variables via os.getenv.
import boto3  # boto3 is imported so we can build an S3 client and call S3 from Python.
from dotenv import load_dotenv  # load_dotenv reads key=value pairs from a .env file into the process environment.
from fastapi import FastAPI, UploadFile, File, HTTPException  # FastAPI web framework plus the helpers we use for file uploads and HTTP errors.
from fastapi.middleware.cors import CORSMiddleware  # CORSMiddleware lets the browser frontend (a different origin) call this backend.

# Load values from backend/.env into the process environment so os.getenv can read them below.
load_dotenv()

# Read each AWS setting from the environment. os.getenv returns None if the variable is missing, which is fine here.
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")  # AWS access key id used to authenticate with AWS.
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")  # AWS secret access key paired with the access key id.
AWS_REGION = os.getenv("AWS_REGION")  # AWS region (for example "us-east-1") where the S3 bucket lives.
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")  # Name of the S3 bucket we upload files into.

# Build one boto3 S3 client at startup; we reuse it for every upload request.
# If any of the credential values above are None, boto3 falls back to its default credential resolution chain
# (environment variables, shared AWS config files, IAM role, etc.).
s3_client = boto3.client(
    "s3",  # The AWS service we want a client for — S3, the object storage service.
    aws_access_key_id=AWS_ACCESS_KEY_ID,  # Pass the loaded access key id (or None to let boto3 resolve it).
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,  # Pass the loaded secret key (or None to let boto3 resolve it).
    region_name=AWS_REGION,  # Pass the loaded region (or None to let boto3 use its default).
)

# Create the FastAPI application instance — this is the object that holds all our routes.
app = FastAPI()

# CORS (Cross-Origin Resource Sharing) is a browser security feature that blocks
# JavaScript on one origin (e.g. file:// or http://127.0.0.1:5500) from calling an API
# on a different origin (http://localhost:8000) unless the API explicitly opts in.
# We register CORSMiddleware here so the static frontend page can call /upload.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Accept requests from any origin (fine for a local learning project).
    allow_methods=["POST", "OPTIONS"],  # POST is for the upload itself; OPTIONS is the browser's preflight check.
    allow_headers=["*"],          # Allow any request headers, including the Content-Type used for multipart uploads.
)


# POST /upload — receives a single file via multipart/form-data, sends it to S3,
# and returns the public URL of the uploaded object.
@app.post("/upload")  # FastAPI decorator that registers this function as the handler for HTTP POST requests to /upload.
async def upload(file: UploadFile = File(...)):  # UploadFile + File(...) tells FastAPI to parse one required file field from the multipart body.
    """Upload a file to S3 and return its public URL."""
    # Read all bytes of the uploaded file into memory. For a beginner project
    # with a 10 MB cap this is fine; for huge files we'd stream instead.
    contents = await file.read()  # await is needed because UploadFile.read() is asynchronous.

    # Reject files larger than 10 megabytes (10 * 1024 * 1024 bytes) with HTTP 413.
    # This check is intentionally OUTSIDE the try/except below so the 413 reaches the
    # client unchanged instead of being converted into a 500.
    if len(contents) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File exceeds 10 MB limit")

    # Try to upload the bytes to S3. If anything goes wrong (network, credentials,
    # bucket missing, permissions, etc.) we convert the exception into HTTP 500.
    # Note: we do NOT pass ACL="public-read" because modern S3 buckets default
    # to "Bucket owner enforced" Object Ownership, which disables ACLs entirely.
    # Public access is granted via the bucket policy from README Step 3 instead.
    try:
        s3_client.put_object(  # boto3 call that uploads an object to S3 in a single request.
            Bucket=S3_BUCKET_NAME,      # Which bucket to put the object in.
            Key=file.filename,          # Use the original filename as the S3 object key.
            Body=contents,              # The actual file bytes we just read.
        )
    except Exception as e:
        # Print the real error to the terminal so beginners can see what AWS said.
        print(f"[/upload] S3 error: {type(e).__name__}: {e}")
        # Include the underlying error class name in the 500 response for easier debugging.
        raise HTTPException(
            status_code=500,
            detail=f"Failed to upload file to S3: {type(e).__name__}",
        )

    # Build and return the public URL of the just-uploaded object as JSON.
    # Include the region so the URL works for buckets in any AWS region.
    return {"url": f"https://{S3_BUCKET_NAME}.s3.{AWS_REGION}.amazonaws.com/{file.filename}"}
