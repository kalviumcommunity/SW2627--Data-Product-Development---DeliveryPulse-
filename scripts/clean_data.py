from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    print("DeliveryPulse cleaning scaffold is ready.")
    print(f"Raw data folder: {RAW_DIR}")
    print(f"Processed data folder: {PROCESSED_DIR}")
    print("Add your cleaning logic here.")


if __name__ == "__main__":
    main()
