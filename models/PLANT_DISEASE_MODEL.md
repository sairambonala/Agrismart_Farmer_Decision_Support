# Plant disease model

The disease detector uses `crop_disease_convnext_tiny.onnx`, an int8-quantized ONNX export of the ConvNeXt-Tiny branch (`branch_a_convnext_tiny.safetensors`) from [Artikbayevich/crop-disease-hybrid](https://huggingface.co/Artikbayevich/crop-disease-hybrid), licensed MIT. It was trained on PlantVillage and field-adapted on PlantDoc (`train/`), covering 38 crop-condition labels across 14 crops. `class_indices.json` preserves the exact label order expected by the model.

Measured locally with 3-view test-time augmentation (`CONFIDENCE_THRESHOLD = 0.50`, `view_votes >= 2`):
- **PlantDoc `test/` (234 evaluated field images)**: 75.64% raw top-1 accuracy, 92.74% top-3 accuracy, 91.88% recognized rate, 79.07% selective accuracy, 72.65% end-to-end accuracy, 74.61% Macro F1, 97.44% healthy-vs-disease accuracy.
- **Bundled PlantVillage reference examples (26 images)**: 100.0% top-1 accuracy (26/26).
- **Upstream PlantVillage test split (8,146 images)**: 99.87% (hybrid) / 75.00% single-view PlantDoc.

This is a screening aid, not a universal plant pathologist. It cannot identify crops or diseases outside the 38 labels, reliably recognize mixed infections, or confirm a diagnosis from an image alone. The app abstains when its score is below the configured threshold or test-time views disagree. A high model score is not a guarantee of correctness. Use local agricultural extension or KVK advice before treatment decisions.

The model file is bundled locally; inference does not send images to a hosted model API. Attribution and license should be retained when redistributing the model.
