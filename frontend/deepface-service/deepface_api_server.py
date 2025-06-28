from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from deepface import DeepFace
import uvicorn
import shutil
import os


app = FastAPI(
    title="DeepFace Analysis API",
    description="Detects age range, emotion, and number of persons in an image.",
    version="1.0"
)

# ✅ CORS middleware setup (Allow all origins — safe for local/dev)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ✅ Age bucketing function
def age_to_range(age):
    ranges = [
        (5, 10), (11, 15), (16, 20), (21, 25), (26, 30),
        (31, 35), (36, 40), (41, 45), (46, 50), (51, 55),
        (56, 60), (61, 200)
    ]
    for r in ranges:
        if r[0] <= age <= r[1]:
            return f"{r[0]}-{r[1]}" if r[1] != 200 else "60+"
    return "Unknown"


# ✅ API Endpoint
@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    try:
        temp_file = f"temp_{file.filename}"
        with open(temp_file, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        results = DeepFace.analyze(
            img_path=temp_file,
            actions=['age', 'emotion'],
            detector_backend='retinaface',
            enforce_detection=True
        )

        os.remove(temp_file)

        if isinstance(results, dict):
            results = [results]

        response = []
        for idx, face in enumerate(results):
            age = int(round(face.get("age", 0)))
            age_range = age_to_range(age)
            emotion = face.get("dominant_emotion")

            response.append({
                "face_id": idx + 1,
                "age_range": age_range,
                "emotion": emotion,
                "confidence": face.get("face_confidence", None)
            })

        return JSONResponse(content={
            "num_people": len(response),
            "results": response
        })

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})


if __name__ == "__main__":
    uvicorn.run("deepface_api_server:app", host="0.0.0.0", port=8000, reload=False)
