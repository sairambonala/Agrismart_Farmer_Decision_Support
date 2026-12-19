# Disease example images

One labeled reference image is included for each of the 26 disease/pest classes supported by the detector. Each JPEG filename is a lowercase, underscore-separated crop and disease label; `manifest.csv` maps the saved name to the model class and original image.

Source: [PlantVillage Dataset](https://github.com/spMohanty/PlantVillage-Dataset), under `raw/color/<class>/`. The Hugging Face dataset card for [mohanty/PlantVillage](https://huggingface.co/datasets/mohanty/PlantVillage) declares CC BY-SA 3.0. Images were converted to JPEG and resized to a maximum 1200 px edge for this project; this adaptation is shared under the same terms.

Attribution: Mohanty, Hughes, and Salathé, PlantVillage; see [Using Deep Learning for Image-Based Plant Disease Detection](https://doi.org/10.3389/fpls.2016.01419). These are dataset examples for reference, not guaranteed diagnostic examples for local field conditions.
