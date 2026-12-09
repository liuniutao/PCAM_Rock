# PCAM Rock Detection and Distribution Dataset

This repository contains the rock detection network, rock distribution data, panoramic image mosaics, and co-registered remote sensing images associated with the paper:

**Intelligent Rock Detection System for Chang’e-4 Panoramic Images and Multi-Source Remote Sensing Fusion Analysis**

The materials support rock detection and spatial analysis along the Yutu-2 rover traverse using Chang’e-4 Panoramic Camera (PCAM) images, together with comparisons against orbital optical and synthetic aperture radar (SAR) observations.

## Repository Contents

| File or directory | Description |
| --- | --- |
| `PCAM_Rock` | Rock detection network used to identify rocks in Chang’e-4 PCAM images. |
| `rocks_distribution` | Spatial distributions of detected rocks along the full rover traverse, together with panoramic image mosaics generated using the method described in the paper. |
| `SAR and LROC` | Co-registered SAR and Lunar Reconnaissance Orbiter Camera (LROC) optical images used for spatial comparison and analysis. |
| `rock.xlsx` | Catalog of all detected rocks retained along the full rover traverse after spatial deduplication. |

## Rock Detection Network

`PCAM_Rock` contains the rock detection network developed for Chang’e-4 panoramic images. The network is designed to detect small rocks under lunar surface conditions.

Please refer to the paper for the network architecture, dataset preparation, training procedure, and performance evaluation.

## Rock Distributions and Panoramic Mosaics

`rocks_distribution` contains the spatial distribution of detected rocks along the rover traverse and the corresponding panoramic mosaics.

The mosaics were generated using the geometric projection and image mosaicking method described in the paper. These materials provide spatial context for examining rock populations and their relationships with local terrain.

## Co-registered SAR and Optical Images

`SAR and LROC` contains co-registered SAR and LROC optical images.

These images provide a common spatial reference for comparing rover-derived rock distributions with orbital optical features and radar backscatter.

## Deduplicated Rock Catalog

`rock.xlsx` contains the full-traverse rock catalog after spatial deduplication using the method described in the paper.

Repeated detections of the same rock in overlapping images were processed through spatial matching and deduplication. The catalog therefore represents the retained detections rather than the raw sum of detections from individual images.

### Terrain Division

Observation site **P0219** (SequenceID `0219`) marks the transition used to distinguish two terrain regions along the traverse:

- Sites before P0219 belong to the relatively flat terrain near the landing site.
- Sites after P0219 belong to the region covered by the secondary ejecta blanket.

This division provides the geographical context for the regional comparisons of rock populations presented in the paper.

## Usage Notes

- Please consult the paper for definitions of the reported quantities and details of detection, geometric projection, mosaicking, and spatial deduplication.
- The catalog contains rocks detected and retained by the processing workflow. It should not be interpreted as a complete inventory of every physical rock along the traverse.
- Detection and size estimation are subject to image resolution, viewing geometry, occlusion, and effective image coverage.

## Citation

If you use the code, datasets, or image products in this repository, please cite the associated paper:

*Intelligent Rock Detection System for Chang’e-4 Panoramic Images and Multi-Source Remote Sensing Fusion Analysis.*

Full bibliographic information and a DOI will be added when available.