library(dplyr)

starwars |>
  select(species, height, mass) |>
  filter(height > 0, mass > 0) |>
  mutate(bmi = mass / (height / 100)^2) |>
  group_by(species) |>
  summarise(n = n(), bmi = median(bmi)) |>
  filter(n >= 2) |>
  arrange(desc(bmi))
