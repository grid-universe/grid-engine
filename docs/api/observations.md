# Observations

Observation plugins publish structured state during `FINALIZE`. Use
`observation("grid")` for symbolic grid state, `observation("image")` for image
rendering plus structured info, or configure `GridEngineEnv` with the matching
`observation_type`.

## Grid Observation

::: grid_engine.plugins.observation_grid.GridObservation

::: grid_engine.plugins.observation_grid.ObservationGridPlugin

## Structured Info

::: grid_engine.plugins.observation_info.ObservationInfo

::: grid_engine.plugins.observation_info.ObservationInfoPlugin

::: grid_engine.plugins.observation_info.InfoDict

## Image Observation

::: grid_engine.plugins.observation_image.ImageObservationConfig

::: grid_engine.plugins.observation_image.ImageRenderCache

::: grid_engine.plugins.observation_image.RenderedImage

::: grid_engine.plugins.observation_image.ObservationImagePlugin

::: grid_engine.plugins.observation_image.ImageRenderer

::: grid_engine.plugins.observation_image.render

::: grid_engine.plugins.observation_image.IMAGE_MAP_REGISTRY
