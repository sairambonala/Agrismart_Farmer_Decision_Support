# Plant disease model

The disease detector uses `plant_disease_vit_int8.onnx`, an int8 ONNX export of a ViT-B/16 plant disease classifier by [amritrajbhagat31](https://huggingface.co/amritrajbhagat31/plant-disease-vit), licensed MIT. The model card describes training with PlantVillage and PlantDoc images and 38 crop-condition labels covering 14 crops. `class_indices.json` preserves the label order expected by the model.

The upstream model card reports 99.1% top-1 accuracy on its PlantVillage test set and 69.1% top-1 accuracy on a 236-image PlantDoc field test with test-time augmentation. These are upstream-reported results, not independently reproduced in this project. The field result is the more relevant warning for phone photographs.

This is a screening aid, not a universal plant pathologist. It cannot identify crops or diseases outside the 38 labels, reliably recognize mixed infections, or confirm a diagnosis from an image alone. The app abstains when its score is below the configured threshold or test-time views disagree. A high model score is not a guarantee of correctness. Use local agricultural extension or KVK advice before treatment decisions.

The model file is bundled locally; inference does not send images to a hosted model API. Attribution and license should be retained when redistributing the model.
