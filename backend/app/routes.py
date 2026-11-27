
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Query
from app.auth import get_authenticated_user
from uuid import uuid4

router = APIRouter(prefix="/api", tags=["Resources"])

BUCKET_NAME = "eduvault-resources"
MAX_FILE_SIZE = 20 * 1024 * 1024


@router.post("/resources/upload")
async def upload_resource(
    file: UploadFile = File(...),
    user: dict = Depends(get_authenticated_user)
):
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    file_content = await file.read()

    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File size must not exceed 20 MB"
        )

    if not file_content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    file_path = f"{user['id']}/{uuid4()}.pdf"

    storage = user["client"].storage.from_(BUCKET_NAME)

    # Step 1: Upload PDF to Supabase Storage
    try:
        storage.upload(
            path=file_path,
            file=file_content,
            file_options={
                "content-type": "application/pdf",
                "upsert": "false"
            }
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="PDF upload failed. Please try again."
        )

    # Step 2: Save PDF details in the resources table
    try:
        result = user["client"].table("resources").insert({
            "title": file.filename or "Untitled PDF",
            "description": None,
            "resource_type": "other",
            "file_path": file_path,
            "uploaded_by": user["id"],
            "approval_status": "pending"
        }).execute()

        if not result.data:
            raise Exception("Database record was not created")

    except Exception:
        # Remove uploaded file if database insertion fails
        try:
            storage.remove([file_path])
        except Exception:
            pass

        raise HTTPException(
            status_code=500,
            detail="PDF was uploaded, but its database record could not be saved."
        )

    return {
        "message": "PDF uploaded and resource saved successfully",
        "title": file.filename,
        "file_path": file_path,
        "approval_status": "pending"
    }
@router.get("/resources")
def get_resources(
    user: dict = Depends(get_authenticated_user)
):
    try:
        result = (
            user["client"]
            .table("resources")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        return {
            "message": "Resources fetched successfully",
            "count": len(result.data),
            "resources": result.data
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not fetch resources"
        )


@router.get("/resources/search")
def search_resources(
    q: str = Query(..., min_length=2, description="Search for notes or PDFs"),
    user: dict = Depends(get_authenticated_user)
):
    try:
        result = (
            user["client"]
            .table("resources")
            .select("*")
            .ilike("title", f"%{q}%")
            .eq("approval_status", "approved")
            .order("created_at", desc=True)
            .execute()
        )

        return {
            "message": "Search completed successfully",
            "count": len(result.data),
            "query": q,
            "resources": result.data
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Resource search failed"
        )
