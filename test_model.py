"""Run a local smoke prediction with the bundled disease classifier."""

import argparse
import json

from predict_disease import predict_disease


parser = argparse.ArgumentParser(description="Check that the disease model can analyze a leaf photo.")
parser.add_argument("image_path", help="Path to a JPG, PNG, or WEBP image")
args = parser.parse_args()
print(json.dumps(predict_disease(args.image_path), indent=2))
