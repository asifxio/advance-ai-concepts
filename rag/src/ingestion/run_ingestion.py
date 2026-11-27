from src.ingestion.pipeline import ingest_url


if __name__ == "__main__":

    result = ingest_url(
        url="https://fastapi.tiangolo.com/tutorial/dependencies/",
        source_name="FastAPI",
    )

    print("\n========== INGESTION RESULT ==========")

    for key, value in result.items():
        print(f"{key}: {value}")