"""Point d'entrée du pipeline ETL."""


def main() -> None:
    """Entrée principale avec gestion propre des exceptions et logging."""
    from src.etl.pipeline import run_pipeline
    from src.utils.logging import setup_logging

    logger = setup_logging("main")
    try:
        logger.info("Pipeline ETL démarré")
        output_path = run_pipeline()
        logger.info("Pipeline ETL complété avec succès: %s", output_path)
    except Exception:
        logger.exception("Le pipeline ETL a échoué")
        raise


if __name__ == "__main__":
    main()
