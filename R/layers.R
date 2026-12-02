library(ggplot2)

ggplot(mpg) +
  aes(displ, hwy) +
  geom_point(alpha = 0.65) +
  aes(colour = drv) +
  facet_wrap(vars(drv), nrow = 1) +
  geom_smooth(
    method = "lm", formula = y ~ x,
    se = FALSE, linewidth = 0.8
  ) +
  labs(
    x = "Engine size (L)",
    y = "Highway mpg"
  )
