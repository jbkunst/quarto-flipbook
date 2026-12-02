capped <- xplyr::mutate(mtcars, hp = pmin(hp, 200))

original <- mtcars$hp
sum(capped$hp != original)

range(original)
range(capped$hp)
