from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODELS_DIR = PROJECT_ROOT / "models"


def main() -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    print("DeliveryPulse model-training scaffold is ready.")
    print(f"Models folder: {MODELS_DIR}")
    print("Add your feature engineering and training logic here.")


if __name__ == "__main__":
    main()
