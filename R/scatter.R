library(highcharter)

hchart(pressure, "scatter",
       hcaes(temperature, pressure)) |>
  hc_add_theme("carbon") |>
  hc_title(text = "Mercury vapour pressure") |>
  hc_xAxis(title = list(text = "Temperature (°C)")) |>
  hc_tooltip(pointFormat = "{point.y} mmHg")

tail(pressure, 3)
