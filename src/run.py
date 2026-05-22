"""CLI entrypoint: python -m src.run --config config/pipeline_vendas.yaml"""
import argparse
from .pipeline import Pipeline


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    args = p.parse_args()
    result = Pipeline(args.config).run()
    print(result)


if __name__ == "__main__":
    main()
