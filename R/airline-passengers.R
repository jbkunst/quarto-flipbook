library(forecast)

series <- AirPassengers
head(series)
plot(series)

fit <- forecast(
  series, h = 36, level = 90
)

tail(as.data.frame(fit), 6)
plot(fit, fcol = "gold3", flwd = 3)
