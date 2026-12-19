
from pathlib import Path
import json
import sys
import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "model_bundle.joblib"


def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Existing model bundle not found")

    bundle = joblib.load(MODEL_PATH)

    model = bundle["pipeline"]
    features = bundle["features"]
    task = bundle.get("task", "classification")

    return model, features, task


def main():
    try:
        request_data = json.load(sys.stdin)

        if not isinstance(request_data, dict):
            raise ValueError("Expected a JSON object")

        model, features, task = load_model()

        action = request_data.get("_action", "predict")

        if action == "health":
            print(json.dumps({
                "status": "ok",
                "features": len(features),
                "task": task
            }))
            return

        data = {
            key: value
            for key, value in request_data.items()
            if key != "_action"
        }

        missing = [f for f in features if f not in data]
        extra = [f for f in data if f not in features]

        if missing or extra:
            print(json.dumps({
                "error": "Input schema mismatch",
                "missing": missing,
                "extra": extra
            }))
            sys.exit(2)

        frame = pd.DataFrame(
            [[data[f] for f in features]],
            columns=features
        )

        prediction = model.predict(frame)[0]

        if hasattr(prediction, "item"):
            prediction = prediction.item()

        result = {
            "prediction": prediction,
            "task": task,
            "disclaimer": "Research/teaching prototype only."
        }

        if task == "classification" and hasattr(model, "predict_proba"):
            probabilities = model.predict_proba(frame)[0]
            result["probabilities"] = probabilities.tolist()

        print(json.dumps(result))

    except (ValueError, TypeError) as exc:
        print(json.dumps({
            "error": "Invalid input",
            "detail": str(exc)
        }))
        sys.exit(2)

    except Exception:
        print(json.dumps({
            "error": "Prediction processing failed"
        }))
        sys.exit(1)


if __name__ == "__main__":
    main()
