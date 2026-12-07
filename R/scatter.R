library(highcharter)

fit <- lm(dist ~ poly(speed, 2), data = cars)
curve <- data.frame(speed = seq(4, 25, by = 0.5))
curve <- cbind(curve, predict(fit, curve, interval = "confidence"))

hchart(cars, "scatter", hcaes(speed, dist), name = "Observed stops",
       color = "#266785", animation = FALSE) |>
  hc_xAxis(title = list(text = "Speed (mph)")) |>
  hc_yAxis(title = list(text = "Stopping distance (ft)")) |>
  hc_tooltip(valueDecimals = 1, valueSuffix = " ft") |>
  hc_add_series(curve, "line", hcaes(speed, fit), name = "Fitted mean",
                color = "#B85126", animation = FALSE, zIndex = 2,
                marker = list(enabled = FALSE)) |>
  hc_add_series(curve, "arearange", hcaes(x = speed, low = lwr, high = upr),
                name = "95% confidence band", color = "#B85126",
                fillOpacity = 0.16, animation = FALSE,
                lineWidth = 0, zIndex = -1, marker = list(enabled = FALSE))
