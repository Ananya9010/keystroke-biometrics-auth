import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi import HTTPException

from sqlalchemy.orm import Session
from src.app.ml.inference import get_embedding
from src.app.faiss_manager import load_existing_template
from src.app.database import Base
from src.app.database import engine
from src.app.database import SessionLocal
from src.app.feature_extraction import (extract_features)
from src.app.schemas import VerifyRequest
from src.app.faiss_manager import search_user
from src.app.models import UserTemplate

from src.app.models import User
from src.app.models import TypingSample
from src.app.template_builder import build_user_template
from src.app.faiss_manager import add_user_vector
from src.app.schemas import RegisterRequest
from src.app.schemas import LoginRequest
from src.app.schemas import TypingSampleRequest

from src.app.auth import hash_password
from src.app.auth import verify_password

from src.app.ml.inference import get_embedding
from src.app.ml.inference import compare_samples


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
Base.metadata.create_all(bind=engine)
@app.on_event("startup")
def load_templates():

    db = SessionLocal()

    templates = db.query(UserTemplate).all()

    for template in templates:

     vector = template.feature_vector

    # Convert string to list if needed
     if isinstance(vector, str):
        vector = json.loads(vector)

     print(
        "User:",
        template.user_id,
        "Length:",
        len(vector)
    )

     if len(vector) != 64:
        print(
            f"Skipping user {template.user_id}: "
            f"expected 64 dimensions, got {len(vector)}"
        )
        continue

     load_existing_template(
        template.user_id,
        vector
    )

    print(f"Loaded {len(templates)} templates into FAISS")

    db.close()

def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()
@app.get("/")
def home():

    return {
        "status": "Backend Running"
    }

@app.post("/register")
def register(user: RegisterRequest):

    db = SessionLocal()

    existing_user = db.query(User).filter(
        User.username == user.username
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username already exists"
        )

    new_user = User(
        username=user.username,
        password_hash=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User Registered",
        "user_id": new_user.id   # ✅ IMPORTANT FIX
    }

@app.post("/login")
def login(user: LoginRequest):

    db = SessionLocal()

    db_user = (
        db.query(User)
        .filter(User.username == user.username)
        .first()
    )

    if not db_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if not verify_password(
        user.password,
        db_user.password_hash
    ):


        raise HTTPException(
            status_code=401,
            detail="Invalid password"
        )

    

    return {
        "authenticated": True,
        "user_id": db_user.id
    }

@app.post("/save-sample")
def save_sample(sample: TypingSampleRequest):

    try:
        db = SessionLocal()

        new_sample = TypingSample(
            user_id=sample.user_id,
            sample_json=sample.sample_json  # expects STRING
        )

        db.add(new_sample)
        db.commit()
        db.refresh(new_sample)

        return {
            "message": "Sample Saved",
            "sample_id": new_sample.id
        }

    except Exception as e:
        import traceback
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }

@app.get("/enrollment-status/{user_id}")
def enrollment_status(user_id: int):

    db = SessionLocal()

    count = (
        db.query(TypingSample)
        .filter(
            TypingSample.user_id == user_id
        )
        .count()
    )

    return {
        "samples_collected": count
    }

@app.get("/samples/{user_id}")
def get_samples(user_id: int):

    db = SessionLocal()

    samples = (
        db.query(TypingSample)
        .filter(
            TypingSample.user_id == user_id
        )
        .all()
    )

    return samples

@app.get("/extract/{sample_id}")
def extract_sample(
    sample_id: int
):

    db = SessionLocal()

    sample = (
        db.query(TypingSample)
        .filter(
            TypingSample.id == sample_id
        )
        .first()
    )

    print("Sample ID:", sample.id)
    print("Raw data:")
    print(sample.sample_json[:200])

    data = json.loads(
        sample.sample_json
    )

    print(type(data))
    print(data[:1])

    all_vectors = []

    for one_sample in data:
        print(type(data))
        print(data[:1])

        features = extract_features(
            one_sample
        )

        if features:
            all_vectors.append(
                features
            )

    return {
        "vectors": all_vectors
    }


@app.get("/build-template/{sample_id}")
def build_template(sample_id: int):

    db = SessionLocal()

    sample = (
        db.query(TypingSample)
        .filter(
            TypingSample.id == sample_id
        )
        .first()
    )

    if not sample:
        raise HTTPException(
            status_code=404,
            detail="Sample not found"
        )

    data = json.loads(
        sample.sample_json
    )

    vectors = []

    for one_sample in data:
        embedding=get_embedding(one_sample)

        vectors.append(
            embedding.squeeze().tolist()
                    )

    template = build_user_template(
        vectors
    )

    add_user_vector(
        sample.user_id,
        template
    )

    template_record = UserTemplate(
        user_id=sample.user_id,
        feature_vector=json.dumps(
            template
        )
    )

    db.add(template_record)
    db.commit()

    return {
        "message": "Template Built Successfully",
        "template": template,
        "user_id": sample.user_id
    }




@app.post("/verify")
def verify_user(data: VerifyRequest):

    import json

    events = json.loads(
        data.sample_json
    )

    embedding = get_embedding(
        events
    )

    vector = embedding.squeeze().tolist()

    result = search_user(
        vector
    )

    if result is None:
        return {
            "verified": False,
            "message": "No matching user found"
        }

    distance = result["distance"]
    matched_user=result["user_id"]

    verified = (
        distance < 0.5 and
        result["user_id"] == data.user_id
    )

    return {
        "verified": verified,
        "claimed_user": data.user_id,
        "matched_user": result["user_id"],
        "distance": distance
    }