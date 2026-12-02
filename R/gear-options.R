gear_options <- mtcars |>
  xplyr::select(cyl, gear) |>
  xplyr::distinct() |>
  xplyr::group_by(cyl) |>
  xplyr::summarise(n_gears = dplyr::n()) |>
  xplyr::arrange(n_gears)
