from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "output"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print("DeliveryPulse reporting scaffold is ready.")
    print(f"Output folder: {OUTPUT_DIR}")
    print("Add your reporting logic here.")


if __name__ == "__main__":
    main()
